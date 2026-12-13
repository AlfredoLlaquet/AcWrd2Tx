//! Word 6 and Word 95 keep their indexes and text together in WordDocument.
//! See docs/word6.md for evidence, supported layouts, and remaining uncertainty.

use crate::bytes::{range, u16le, u32le};
use crate::cfb::Compound;
use crate::text::Text;
use crate::{Budget, Document, Error, Format, Result};

const BAD_LENGTH: Error = Error::Malformed("Word's text lengths disagree with the saved document.");
const BAD_PIECES: Error = Error::Malformed("The Word 6 or Word 95 piece table is inconsistent.");
const BAD_FONTS: Error = Error::Malformed("The document has an incomplete font table.");
const UNKNOWN_ENCODING: Error = Error::Unsupported(
    "AcWrd2Tx could not establish the character encoding of this Word 6 or Word 95 document.",
);

pub(crate) fn parse(
    word: &[u8],
    _container: &Compound<'_>,
    budget: &mut Budget<'_>,
) -> Result<Document> {
    extract_stream(word, budget)
}

fn extract_stream(data: &[u8], budget: &mut Budget<'_>) -> Result<Document> {
    let identity = u16le(data, 0)?;
    if !matches!(identity, 0xa5dc | 0xa697) {
        return Err(Error::Unsupported(
            "This document uses an unrecognized early Word format.",
        ));
    }
    let flags = u16le(data, 10)?;
    if flags & 0x0100 != 0 {
        return Err(Error::Encrypted);
    }
    if !matches!(u16le(data, 2)?, 101 | 104) {
        return Err(Error::Unsupported(
            "This version of the Word 6 file header is unsupported.",
        ));
    }
    if flags & 2 != 0 {
        return Err(Error::Unsupported(
            "This document contains only AutoText entries.",
        ));
    }

    let word = range(data, 0, u32le(data, 0x20)? as usize)?;
    let first = u32le(word, 0x18)? as usize;
    let end = u32le(word, 0x1c)? as usize;
    // The last 35 directory entries begin at byte 402. Some writers place a
    // font table after the directory, before text. Never assume a 768-byte header.
    if first < 402 + 35 * 8 || first > end || end > word.len() {
        return Err(BAD_LENGTH);
    }

    let encoding = Encoding::read(word, identity, flags, budget)?;
    let mut stories = Stories::read(word, encoding)?;
    let table_size = u32le(word, 0x164)? as usize;
    if flags & 4 != 0 {
        let table_start = u32le(word, 0x160)? as usize;
        let table = range(word, table_start, table_size)?;
        // fcMac describes the original text. Incremental edits can live beyond
        // it, but must precede the current piece table.
        let physical = range(word, 0, table_start)?;
        stories.read_pieces(physical, first, table, budget)?;
    } else {
        if table_size != 0 {
            return Err(BAD_PIECES);
        }
        let bytes = range(word, first, end - first)?;
        let width = stories.encoding.width();
        if bytes.len() % width != 0 {
            return Err(BAD_LENGTH);
        }
        stories.check_length(bytes.len() / width)?;
        stories.read_piece(first, bytes, budget)?;
    }
    stories.text.finish(budget)
}

struct Stories<'a> {
    encoding: Encoding<'a>,
    ends: [usize; 8],
    position: usize,
    story: usize,
    text: Text,
}

impl<'a> Stories<'a> {
    fn read(word: &[u8], encoding: Encoding<'a>) -> Result<Self> {
        let mut ends = [0; 8];
        let mut total = 0usize;
        for (index, end) in ends.iter_mut().enumerate() {
            let count = u32le(word, 0x34 + index * 4)? as usize;
            total = total.checked_add(count).ok_or(BAD_LENGTH)?;
            *end = total;
        }
        if total > i32::MAX as usize {
            return Err(BAD_LENGTH);
        }
        Ok(Self {
            encoding,
            ends,
            position: 0,
            story: 0,
            text: Text::new(Format::Word6),
        })
    }

    fn check_length(&self, length: usize) -> Result<()> {
        let total = self.ends[7];
        // An extra paragraph mark can terminate a document with secondary text.
        if length == total || (self.ends[0] != total && length == total + 1) {
            Ok(())
        } else {
            Err(BAD_LENGTH)
        }
    }

    fn read_pieces(
        &mut self,
        physical: &[u8],
        first: usize,
        mut data: &[u8],
        budget: &mut Budget<'_>,
    ) -> Result<()> {
        // Skip property records by their declared sizes. Never look for the
        // marker byte inside a record, where the same value can occur as data.
        let mut properties = 0;
        while data.first() == Some(&1) {
            let size = usize::from(u16le(data, 1)?) + 3;
            budget.charge(size)?;
            data = data.get(size..).ok_or(BAD_PIECES)?;
            properties += 1;
        }
        if data.first() != Some(&2) {
            return Err(BAD_PIECES);
        }
        let length = u32le(data, 1)? as usize;
        if length < 16 || (length - 4) % 12 != 0 || data.len() - 5 != length {
            return Err(BAD_PIECES);
        }
        let count = (length - 4) / 12;
        let (positions, descriptors) = data[5..].split_at(4 * (count + 1));
        if u32le(positions, 0)? != 0 {
            return Err(BAD_PIECES);
        }
        self.check_length(u32le(positions, 4 * count)? as usize)?;
        for (index, descriptor) in descriptors.chunks_exact(8).enumerate() {
            budget.charge(12)?;
            let end = u32le(positions, 4 * (index + 1))? as usize;
            let offset = u32le(descriptor, 2)? as usize;
            let modifier = u16le(descriptor, 6)?;
            if offset < first
                || end <= self.position
                || (modifier & 1 != 0 && usize::from(modifier >> 1) >= properties)
            {
                return Err(BAD_PIECES);
            }
            let size = (end - self.position)
                .checked_mul(self.encoding.width())
                .ok_or(BAD_PIECES)?;
            self.read_piece(offset, range(physical, offset, size)?, budget)?;
        }
        Ok(())
    }

    fn read_piece(
        &mut self,
        mut offset: usize,
        mut data: &[u8],
        budget: &mut Budget<'_>,
    ) -> Result<()> {
        let width = self.encoding.width();
        while !data.is_empty() {
            while self.story < self.ends.len() && self.ends[self.story] == self.position {
                self.story += 1;
            }
            if self.story == self.ends.len() {
                if data.len() != width || !matches!(data, [13] | [13, 0]) {
                    return Err(BAD_LENGTH);
                }
                self.position += 1;
                return Ok(());
            }
            let count = (self.ends[self.story] - self.position).min(data.len() / width);
            let (part, rest) = data.split_at(count * width);
            // Count macro and annotation positions without interpreting their bytes.
            if !matches!(self.story, 3 | 4) {
                if self.story != 0 && self.position == self.ends[self.story - 1] {
                    self.text.boundary(budget)?;
                }
                self.encoding.append(&mut self.text, part, offset, budget)?;
            }
            data = rest;
            self.position += count;
            offset += part.len();
        }
        Ok(())
    }
}

// Primary language identifiers distinguish scripts for this subset. The
// Croatian and Serbian identifiers share the same primary code, so keep the
// sublanguage there. Unknown languages never inherit the host's locale.
pub(crate) fn windows_code_page(language: u16) -> Option<u16> {
    Some(match language & 0x3ff {
        0x05 | 0x0e | 0x15 | 0x18 | 0x1b | 0x1c | 0x24 => 1250,
        0x1a if matches!(language, 0x041a | 0x081a) => 1250,
        0x1a if language == 0x0c1a => 1251,
        0x02 | 0x19 | 0x22 | 0x23 | 0x2f => 1251,
        0x03
        | 0x06
        | 0x07
        | 0x09..=0x0c
        | 0x0f
        | 0x10
        | 0x13
        | 0x14
        | 0x16
        | 0x1d
        | 0x21
        | 0x2d
        | 0x36
        | 0x3e
        | 0x56 => 1252,
        0x08 => 1253,
        0x1f => 1254,
        0x0d => 1255,
        0x01 | 0x20 | 0x29 => 1256,
        0x25..=0x27 => 1257,
        0x2a => 1258,
        0x1e => 874,
        _ => return None,
    })
}

fn directory_entry(word: &[u8], index: usize) -> Result<&[u8]> {
    let pair = 0x58 + index * 8;
    let size = u32le(word, pair + 4)? as usize;
    if size == 0 {
        return Ok(&[]);
    }
    range(word, u32le(word, pair)? as usize, size)
}

fn font_charsets(word: &[u8], budget: &mut Budget<'_>) -> Result<Vec<u8>> {
    let table = directory_entry(word, 15)?;
    if table.is_empty() {
        return Ok(Vec::new());
    }
    if usize::from(u16le(table, 0)?) != table.len() {
        return Err(BAD_FONTS);
    }
    let mut records = &table[2..];
    let capacity = records.len() / 7;
    budget.allocate(capacity)?;
    let mut charsets = Vec::new();
    charsets
        .try_reserve_exact(capacity)
        .map_err(|_| Error::Limit("The font list is too large."))?;
    while let Some(&size) = records.first() {
        let size = usize::from(size) + 1;
        if size < 7 || size > records.len() {
            return Err(BAD_FONTS);
        }
        budget.charge(size)?;
        charsets.push(records[4]);
        records = &records[size..];
    }
    Ok(charsets)
}

struct Encoding<'a> {
    word: &'a [u8],
    fonts: Vec<u8>,
    pages: &'a [u8],
    default_page: Option<u16>,
    japanese: bool,
}

impl<'a> Encoding<'a> {
    fn read(word: &'a [u8], identity: u16, flags: u16, budget: &mut Budget<'_>) -> Result<Self> {
        let fonts = font_charsets(word, budget)?;
        let language = windows_code_page(u16le(word, 6)?);
        let japanese = identity == 0xa697;
        if japanese != (flags & 0x1000 != 0) {
            return Err(UNKNOWN_ENCODING);
        }
        let default_page = match (word[18], u16le(word, 20)?) {
            (0, 0) => language,
            (1, 256) if language == Some(1252) || japanese => Some(10000),
            _ => return Err(UNKNOWN_ENCODING),
        };
        if japanese && (!fonts.contains(&128) || fonts.iter().any(|c| matches!(c, 129 | 134 | 136)))
        {
            return Err(UNKNOWN_ENCODING);
        }
        let pages = if !japanese && fonts.iter().any(|c| !matches!(c, 0 | 1 | 2 | 77)) {
            let pages = directory_entry(word, 12)?;
            if !pages.is_empty() {
                if pages.len() < 10 || (pages.len() - 4) % 6 != 0 {
                    return Err(BAD_FONTS);
                }
                let count = (pages.len() - 4) / 6;
                for i in 0..count {
                    budget.charge(6)?;
                    if u32le(pages, i * 4)? >= u32le(pages, i * 4 + 4)? {
                        return Err(BAD_FONTS);
                    }
                }
            }
            pages
        } else {
            &[]
        };
        Ok(Self {
            word,
            fonts,
            pages,
            default_page,
            japanese,
        })
    }

    fn width(&self) -> usize {
        if self.japanese {
            2
        } else {
            1
        }
    }

    fn append(
        &self,
        text: &mut Text,
        bytes: &[u8],
        mut offset: usize,
        budget: &mut Budget<'_>,
    ) -> Result<()> {
        if self.japanese {
            text.warn("AcWrd2Tx inferred Japanese from the document's font table. Some symbols may differ.");
            for block in bytes.chunks(2048) {
                budget.charge(block.len())?;
                let mut units = [0u16; 1024];
                for (unit, pair) in units.iter_mut().zip(block.chunks_exact(2)) {
                    let code = u16::from_le_bytes([pair[0], pair[1]]);
                    *unit = match crate::text::cp932(code) {
                        Some(c) => c as u16,
                        None => {
                            text.warn(
                                "AcWrd2Tx replaced an unrecognized Japanese character with U+FFFD.",
                            );
                            0xfffd
                        }
                    };
                }
                text.utf16(units[..block.len() / 2].iter().copied(), budget)?;
            }
            return Ok(());
        }
        let mut data = bytes;
        budget.charge(data.len())?;
        if data.is_ascii() {
            return text.utf16(data.iter().copied().map(u16::from), budget);
        }
        text.warn("AcWrd2Tx used the document's language and font information. Some characters may differ.");
        while !data.is_empty() {
            let (span, page) = self.character_run(offset, data.len(), budget)?;
            let (run, rest) = data.split_at(span);
            if run.is_ascii() {
                text.utf16(run.iter().copied().map(u16::from), budget)?;
            } else {
                text.legacy(run, page.ok_or(UNKNOWN_ENCODING)?, budget)?;
            }
            offset += run.len();
            data = rest;
        }
        Ok(())
    }

    fn character_run(
        &self,
        offset: usize,
        remaining: usize,
        budget: &mut Budget<'_>,
    ) -> Result<(usize, Option<u16>)> {
        if self.pages.is_empty() {
            return Ok((remaining, self.default_page));
        }
        let count = (self.pages.len() - 4) / 6;
        let (index, next) = containing_interval(self.pages, count, offset, budget)?;
        let number = u16le(self.pages, (count + 1) * 4 + 2 * index)?;
        let page = range(self.word, usize::from(number) * 512, 512)?;
        let runs = usize::from(page[511]);
        if runs == 0 || (runs + 1) * 4 + runs > 511 {
            return Err(BAD_FONTS);
        }
        let (run, end) = containing_interval(page, runs, offset, budget)?;
        let span = remaining.min(next.min(end) - offset);
        let record = usize::from(page[(runs + 1) * 4 + run]) * 2;
        if record == 0 {
            return Ok((span, self.default_page));
        }
        if record < (runs + 1) * 4 + runs {
            return Err(BAD_FONTS);
        }
        let properties = range(&page[..511], record + 1, usize::from(page[record]))?;
        budget.charge(properties.len())?;
        let page = match direct_font(properties).and_then(|index| self.fonts.get(index)) {
            Some(161) => Some(1253),
            Some(162) => Some(1254),
            Some(163) => Some(1258),
            Some(177) => Some(1255),
            Some(178) => Some(1256),
            Some(186) => Some(1257),
            Some(204) => Some(1251),
            Some(222) => Some(874),
            Some(238) => Some(1250),
            Some(0 | 1 | 77) | None => self.default_page,
            Some(_) => None,
        };
        Ok((span, page))
    }
}

// Return the index and exclusive end of the run containing this byte. Only
// a verified forward interval can advance the decoder.
fn containing_interval(
    table: &[u8],
    count: usize,
    offset: usize,
    budget: &mut Budget<'_>,
) -> Result<(usize, usize)> {
    let (mut low, mut high) = (0, count);
    while low + 1 < high {
        budget.charge(4)?;
        let mid = low + (high - low) / 2;
        if u32le(table, mid * 4)? as usize <= offset {
            low = mid;
        } else {
            high = mid;
        }
    }
    let start = u32le(table, low * 4)? as usize;
    let end = u32le(table, high * 4)? as usize;
    if start > offset || end <= offset {
        return Err(BAD_FONTS);
    }
    Ok((low, end))
}

// Read only directly applied font numbers in a known sequence of property
// records. A byte inside an unknown operand must never become a font number.
fn direct_font(mut properties: &[u8]) -> Option<usize> {
    let mut font = None;
    while let Some((&opcode, rest)) = properties.split_first() {
        let size = match opcode {
            85..=92 | 94 | 98 | 104 | 117 => 1,
            97 | 99 => 2,
            93 => {
                font = Some(usize::from(u16le(rest, 0).ok()?));
                2
            }
            _ => return None,
        };
        properties = rest.get(size..)?;
    }
    font
}

#[cfg(test)]
mod tests {
    use super::*;

    fn set32(bytes: &mut [u8], offset: usize, value: u32) {
        bytes[offset..offset + 4].copy_from_slice(&value.to_le_bytes());
    }

    fn set16(bytes: &mut [u8], offset: usize, value: u16) {
        bytes[offset..offset + 2].copy_from_slice(&value.to_le_bytes());
    }

    fn document(text: &[u8]) -> Vec<u8> {
        let mut bytes = vec![0; 2048];
        set16(&mut bytes, 0, 0xa5dc);
        set16(&mut bytes, 2, 101);
        set16(&mut bytes, 6, 0x0409);
        set32(&mut bytes, 24, 768);
        set32(&mut bytes, 28, 768 + text.len() as u32);
        set32(&mut bytes, 32, 2048);
        set32(&mut bytes, 52, text.len() as u32);
        bytes[768..768 + text.len()].copy_from_slice(text);
        bytes
    }

    fn read(bytes: &[u8]) -> Result<Document> {
        extract_stream(bytes, &mut Budget::default())
    }

    #[test]
    fn keeps_fields_and_stories_in_logical_order_without_code_or_comments() {
        let mut word = document(b"A\x13PAGE\x141\x15\x07B\rF\rH\rM\rC\rE\rT\rX\r\r");
        for (index, count) in [12, 2, 2, 2, 2, 2, 2, 2].into_iter().enumerate() {
            set32(&mut word, 52 + 4 * index, count);
        }
        let doc = read(&word).unwrap();
        assert_eq!(doc.format, Format::Word6);
        assert!(doc.warnings.is_empty());
        assert_eq!(doc.text, "A1\tB\nF\nH\nE\nT\nX\n");
        word[768 + 26] = b'!';
        assert_eq!(read(&word), Err(BAD_LENGTH));
    }

    fn fast_save() -> Vec<u8> {
        let mut word = document(b"now\rdiscard");
        set16(&mut word, 2, 104);
        set16(&mut word, 10, 4);
        set32(&mut word, 52, 9);
        word[901..906].copy_from_slice(b"Keep ");
        set32(&mut word, 352, 1550);
        set32(&mut word, 356, 37);
        // A property record contains a false table marker. The real table
        // places new text after fcMac logically before the retained fragment.
        word[1550..1555].copy_from_slice(&[1, 1, 0, 2, 2]);
        set32(&mut word, 1555, 28);
        set32(&mut word, 1563, 5);
        set32(&mut word, 1567, 9);
        set32(&mut word, 1573, 901);
        set16(&mut word, 1577, 1);
        set32(&mut word, 1581, 768);
        word
    }

    #[test]
    fn fast_saves_recover_current_pieces_only() {
        let word = fast_save();
        assert_eq!(read(&word).unwrap().text, "Keep now\n");
        for (offset, bad_value) in [
            (356, 0),
            (1555, 27),
            (1559, 1),
            (1563, 9),
            (1567, 8),
            (1573, 0),
            (1573, 1549),
            (1581, u32::MAX),
        ] {
            let mut damaged = word.clone();
            set32(&mut damaged, offset, bad_value);
            assert!(matches!(read(&damaged), Err(Error::Malformed(_))));
        }
        let mut damaged = word;
        set16(&mut damaged, 1577, 3);
        assert_eq!(read(&damaged), Err(BAD_PIECES));
        set16(&mut damaged, 10, 0);
        assert_eq!(read(&damaged), Err(BAD_PIECES));
    }

    fn add_font(word: &mut [u8], charset: u8) {
        set32(word, 208, 700);
        set32(word, 212, 10);
        word[700..710].copy_from_slice(&[10, 0, 7, 0, 0, 0, charset, 0, b'F', 0]);
    }

    #[test]
    fn a_direct_cyrillic_font_overrides_english_for_its_run_only() {
        let mut word = document(b"\xc0\xc0\r");
        add_font(&mut word, 204);
        set32(&mut word, 184, 710);
        set32(&mut word, 188, 10);
        set32(&mut word, 710, 768);
        set32(&mut word, 714, 771);
        set16(&mut word, 718, 2);

        let page = &mut word[1024..1536];
        set32(page, 0, 768);
        set32(page, 4, 769);
        set32(page, 8, 771);
        page[12] = 250;
        page[500..506].copy_from_slice(&[5, 85, 1, 93, 0, 0]);
        page[511] = 2;

        assert_eq!(read(&word).unwrap().text, "АÀ\n");
        assert_eq!(direct_font(&[98, 93, 99, 0, 0]), None);
        assert_eq!(direct_font(&[93, 0]), None);
        word[1024 + 12] = 255;
        word[1024 + 510] = 7;
        assert!(matches!(read(&word), Err(Error::Malformed(_))));
    }

    #[test]
    fn language_and_macintosh_metadata_change_the_mapping() {
        let mut word = document(b"\xe9\r");
        set16(&mut word, 6, 0x0403);
        assert_eq!(read(&word).unwrap().text, "é\n");
        set16(&mut word, 6, 0x0419);
        assert_eq!(read(&word).unwrap().text, "й\n");
        set16(&mut word, 6, 0);
        assert_eq!(read(&word), Err(UNKNOWN_ENCODING));
        set16(&mut word, 6, 0x0409);
        word[18] = 1;
        set16(&mut word, 20, 256);
        word[768] = 0x8e;
        assert_eq!(read(&word).unwrap().text, "é\n");
    }

    #[test]
    fn japanese_units_are_encoded_character_codes_not_unicode() {
        let mut word = document(&[0xa0, 0x82, 0x41, 0, 0xa5, 0x20, 13, 0]);
        set16(&mut word, 0, 0xa697);
        set16(&mut word, 10, 0x1000);
        set32(&mut word, 52, 4);
        assert_eq!(read(&word), Err(UNKNOWN_ENCODING));
        add_font(&mut word, 128);
        let doc = read(&word).unwrap();
        assert_eq!(doc.text, "あA�\n");
        assert!(doc
            .warnings
            .iter()
            .any(|message| message.contains("U+FFFD")));
        word[706] = 134;
        assert_eq!(read(&word), Err(UNKNOWN_ENCODING));
    }

    #[test]
    fn single_byte_language_examples_preserve_original_characters() {
        // The byte values come from separate Python codec lookups.
        for (language, byte, expected) in [
            (0x0415, 0xa3, "Ł"),
            (0x0419, 0xc6, "Ж"),
            (0x0403, 0xe7, "ç"),
            (0x0408, 0xd9, "Ω"),
            (0x041f, 0xf0, "ğ"),
            (0x040d, 0xe0, "א"),
            (0x0401, 0xda, "ع"),
            (0x0427, 0xeb, "ė"),
            (0x042a, 0xf5, "ơ"),
            (0x041e, 0xa1, "ก"),
        ] {
            let mut word = document(&[byte, 13]);
            set16(&mut word, 6, language);
            let doc = read(&word).unwrap();
            assert_eq!(doc.text, format!("{expected}\n"));
            assert!(!doc.warnings.is_empty());
        }
    }

    #[test]
    fn japanese_fast_saves_count_two_bytes_per_position_on_macintosh() {
        let mut word = fast_save();
        set16(&mut word, 0, 0xa697);
        set16(&mut word, 10, 0x1004);
        set32(&mut word, 28, 778);
        word[18] = 1;
        set16(&mut word, 20, 256);
        add_font(&mut word, 128);
        set32(&mut word, 52, 4);
        set32(&mut word, 1563, 2);
        set32(&mut word, 1567, 4);
        set32(&mut word, 1573, 902);
        word[902..906].copy_from_slice(&[0xa0, 0x82, 0xa2, 0x82]);
        word[768..772].copy_from_slice(&[0xa4, 0x82, 13, 0]);
        assert_eq!(read(&word).unwrap().text, "あいう\n");
    }

    #[test]
    fn encrypted_incomplete_or_unrecognized_documents_never_return_partial_text() {
        let mut word = document(b"Read me\r");
        for end in [0, 2, 6, 12, 32, 63, 768, 2047] {
            assert!(read(&word[..end]).is_err());
        }
        set32(&mut word, 52, u32::MAX);
        assert_eq!(read(&word), Err(BAD_LENGTH));
        set16(&mut word, 2, 103);
        assert!(matches!(read(&word), Err(Error::Unsupported(_))));
        set16(&mut word, 10, 0x0100);
        assert_eq!(read(&word[..12]), Err(Error::Encrypted));
    }
}
