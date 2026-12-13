//! Small WordDocument and table stream pairs built from known characters.
//! No specimen from a third party or office application is needed for these tests.
use super::*;

fn short(data: &mut [u8], offset: usize, n: u16) {
    data[offset..offset + 2].copy_from_slice(&n.to_le_bytes());
}

fn long(data: &mut [u8], offset: usize, n: u32) {
    data[offset..offset + 4].copy_from_slice(&n.to_le_bytes());
}

fn positions(values: &[u32]) -> Vec<u8> {
    values.iter().flat_map(|v| v.to_le_bytes()).collect()
}

fn header(lengths: [u32; 7]) -> Vec<u8> {
    let mut word = vec![0; 4096];
    short(&mut word, 0, 0xa5ec);
    short(&mut word, 2, 0xc1);
    short(&mut word, 10, 0x1200);
    short(&mut word, 32, 14);
    short(&mut word, 62, 22);
    long(&mut word, 64, 4096);
    short(&mut word, 152, 93);
    for (offset, length) in [76, 80, 84, 92, 96, 100, 104].into_iter().zip(lengths) {
        long(&mut word, offset, length);
    }
    word
}

fn record(word: &mut [u8], table: &mut Vec<u8>, index: usize, bytes: &[u8]) {
    long(word, 154 + 8 * index, table.len() as u32);
    long(word, 158 + 8 * index, bytes.len() as u32);
    table.extend_from_slice(bytes);
}

fn pieces(ends: &[u32], offsets: &[u32]) -> Vec<u8> {
    assert_eq!(ends.len(), offsets.len());
    let mut clx = vec![2];
    clx.extend((4 + 12 * ends.len() as u32).to_le_bytes());
    clx.extend(0u32.to_le_bytes());
    clx.extend(positions(ends));
    for offset in offsets {
        clx.extend([0, 0]);
        clx.extend(offset.to_le_bytes());
        clx.extend([0, 0]);
    }
    clx
}

fn read(word: &[u8], table: &[u8]) -> Result<Document> {
    Header::read(word)?.extract(table, &mut Budget::default())
}

#[test]
fn incremental_save_ignores_stale_text_and_reassembles_disjoint_runs() {
    let mut word = header([8, 0, 0, 0, 0, 0, 0]);
    short(&mut word, 10, 0x1004);
    assert_eq!(Header::read(&word).unwrap().table_name, "0Table");
    word[2048..2052].copy_from_slice(b"old!");
    word[2060..2064].copy_from_slice(b"now ");
    short(&mut word, 2056, '好' as u16);
    short(&mut word, 2058, 0xd83c);
    short(&mut word, 2052, 0xdf0e);
    word[2070] = 13;
    let mut clx = vec![1, 3, 0, 0x35, 8, 2, 1, 0, 0];
    clx.extend(pieces(
        &[4, 6, 7, 8],
        &[0x4000_1018, 2056, 2052, 0x4000_102c],
    ));
    let mut table = vec![2; 27];
    record(&mut word, &mut table, 33, &clx);
    let doc = read(&word, &table).unwrap();
    assert_eq!(doc.text, "now 好🌎\n");
    assert!(doc.warnings.is_empty());
}

#[test]
fn a_field_crosses_the_boundary_between_pieces() {
    let mut word = header([10, 0, 0, 0, 0, 0, 0]);
    word[2048..2053].copy_from_slice(b"\x13PAGE");
    word[2100..2105].copy_from_slice(b"\x1417\x15\r");
    let mut table = Vec::new();
    record(
        &mut word,
        &mut table,
        33,
        &pieces(&[5, 10], &[0x4000_1000, 0x4000_1068]),
    );
    assert_eq!(read(&word, &table).unwrap().text, "17\n");
}

#[test]
fn seven_parts_share_one_piece_without_leaking_comments_or_spare_text() {
    let mut word = header([2, 3, 9, 2, 3, 4, 3]);
    let raw = b"M\rF\r\rS\rH\r\rP\r\r\rC\rE\r\rXB\rJY\rK\r";
    word[2048..2048 + raw.len()].copy_from_slice(raw);
    let mut table = Vec::new();
    record(&mut word, &mut table, 33, &pieces(&[27], &[0x4000_1000]));
    let note_map = positions(&[0, 2, 3]);
    record(&mut word, &mut table, 3, &note_map);
    record(&mut word, &mut table, 47, &note_map);
    let header_map = positions(&[0, 2, 2, 2, 2, 2, 2, 5, 5, 8, 8, 8, 8, 11]);
    record(&mut word, &mut table, 11, &header_map);
    let mut boxes = positions(&[0, 1, 3, 27]);
    boxes.extend([0; 66]);
    short(&mut boxes, 16 + 8, 1);
    record(&mut word, &mut table, 56, &boxes);
    let mut header_boxes = positions(&[0, 2, 27]);
    header_boxes.extend([0; 44]);
    record(&mut word, &mut table, 58, &header_boxes);
    let doc = read(&word, &table).unwrap();
    assert_eq!(doc.text, "M\nF\nH\nP\nE\nB\nY\n");
    assert!(doc.warnings.is_empty());
    let mut invalid = table;
    let header_offset = u32le(&word, 154 + 8 * 11).unwrap() as usize;
    long(&mut invalid, header_offset + 4, 9);
    assert!(matches!(read(&word, &invalid), Err(Error::Malformed(_))));
}

#[test]
fn missing_note_index_recovers_only_the_declared_story_with_a_warning() {
    let mut word = header([2, 2, 0, 0, 0, 0, 0]);
    word[2048..2053].copy_from_slice(b"M\rF\r\r");
    let mut table = Vec::new();
    record(&mut word, &mut table, 33, &pieces(&[5], &[0x4000_1000]));
    let doc = read(&word, &table).unwrap();
    assert_eq!(doc.text, "M\nF\n");
    assert_eq!(doc.warnings.len(), 1);
}

#[test]
fn version_overrides_and_compatible_extensions() {
    let mut word = header([1, 0, 0, 0, 0, 0, 0]);
    word[2048] = 13;
    assert_eq!(Header::read(&word).unwrap().table_name, "1Table");
    let mut table = Vec::new();
    record(&mut word, &mut table, 33, &pieces(&[1], &[0x4000_1000]));
    for base in [0xc0, 0xc1, 0xc2] {
        short(&mut word, 2, base);
        assert_eq!(read(&word, &table).unwrap().text, "\n");
    }
    for (version, count, extra, unusual) in [
        (0xd9, 108, 2, false),
        (0x101, 136, 2, false),
        (0x10c, 164, 2, false),
        (0x112, 183, 5, false),
        (0x10c, 163, 2, true),
        (0x10c, 183, 7, true),
    ] {
        short(&mut word, 152, count);
        let extension = 154 + 8 * usize::from(count);
        short(&mut word, extension, extra);
        short(&mut word, extension + 2, version);
        let doc = read(&word, &table).unwrap();
        assert_eq!(doc.text, "\n");
        assert_eq!(!doc.warnings.is_empty(), unusual);
    }
    short(&mut word, 154 + 8 * 183 + 2, 0x200);
    assert!(matches!(read(&word, &table), Err(Error::Unsupported(_))));
}

#[test]
fn encryption_takes_precedence_over_the_protected_header() {
    let mut word = header([0; 7]);
    for flags in [0x100, 0x8100] {
        short(&mut word, 10, flags);
        assert_eq!(read(&word[..68], &[]), Err(Error::Encrypted));
    }
}

#[test]
fn reject_torn_tables_out_of_order_positions_and_padding_offsets() {
    let mut word = header([3, 0, 0, 0, 0, 0, 0]);
    long(&mut word, 64, 2051);
    let valid = pieces(&[3], &[0x4000_1000]);
    for n in 0..valid.len() {
        let mut table = Vec::new();
        record(&mut word, &mut table, 33, &valid[..n]);
        assert!(matches!(read(&word, &table), Err(Error::Malformed(_))));
    }
    for invalid in [
        vec![1, 255, 255],
        vec![1, 1, 0, 2],
        pieces(&[2, 2, 3], &[2048; 3]),
        pieces(&[2, 1, 3], &[2048; 3]),
        pieces(&[2], &[0x4000_1000]),
        pieces(&[3], &[0x4000_1001]),
        pieces(&[3], &[0x4000_1002]),
        pieces(&[3], &[2048]),
        pieces(&[3], &[32]),
    ] {
        let mut table = Vec::new();
        record(&mut word, &mut table, 33, &invalid);
        assert!(matches!(read(&word, &table), Err(Error::Malformed(_))));
    }
    long(&mut word, 76, u32::MAX);
    assert_eq!(read(&word, &[]), Err(BAD_LENGTH));
}
