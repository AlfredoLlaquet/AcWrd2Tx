//! Exercise the public Rust API without depending on Python or an office suite.
#![forbid(unsafe_code)]

use acwrd2tx::{extract, extract_with, Error, Format, Limits};
use std::cell::Cell;
use std::sync::mpsc::sync_channel;
use std::time::Duration;

// Use a small, uncompressed Word 2.x for Windows layout here. Compound files have
// separate coverage in check_cli.py, including the read-only file checks.
fn windows_document(body: &[u8]) -> Vec<u8> {
    let mut document = vec![0; 384];
    document[..4].copy_from_slice(&[0xdb, 0xa5, 45, 0]);
    document[6..8].copy_from_slice(&0x0409u16.to_le_bytes());
    document[24..28].copy_from_slice(&384u32.to_le_bytes());
    document.extend_from_slice(body);
    document.extend_from_slice(b"\r\n");
    let end = (document.len() as u32).to_le_bytes();
    document[28..32].copy_from_slice(&end);
    document[32..36].copy_from_slice(&end);
    document[52..56].copy_from_slice(&((body.len() + 2) as u32).to_le_bytes());
    document
}

#[test]
fn limits_apply_independently_and_errors_discard_all_output() {
    let input = windows_document(b"R\xe9sum\xe9");
    let expected = "Résumé\n";
    let exact = Limits {
        input_bytes: input.len(),
        output_bytes: expected.len(),
        ..Limits::default()
    };
    assert_eq!(
        extract_with(&input, exact, &|| false).unwrap().text,
        expected
    );
    for limits in [
        Limits {
            input_bytes: input.len() - 1,
            ..exact
        },
        Limits {
            output_bytes: expected.len() - 1,
            ..exact
        },
        Limits {
            allocation_bytes: 1,
            ..exact
        },
        Limits { work: 1, ..exact },
    ] {
        assert!(matches!(
            extract_with(&input, limits, &|| false),
            Err(Error::Limit(_))
        ));
    }
    assert_eq!(extract(&input).unwrap().text, expected);
}

#[test]
fn field_depth_accepts_64_levels_and_stops_at_65() {
    for depth in [64, 65] {
        let mut body = vec![0x13; depth];
        body.extend([0x14, b'X', 0x15].repeat(depth));
        let result = extract(&windows_document(&body));
        if depth == 64 {
            assert_eq!(result.unwrap().text, "X\n");
        } else {
            assert!(matches!(result, Err(Error::Limit(_))));
        }
    }
}

#[test]
fn cancellation_before_and_during_extraction_returns_no_partial_text() {
    let input = windows_document(&[b'x'; 16384]);
    for stop_after in [1, 3] {
        let polls = Cell::new(0);
        let result = extract_with(&input, Limits::default(), &|| {
            polls.set(polls.get() + 1);
            polls.get() == stop_after
        });
        assert_eq!(result, Err(Error::Cancelled));
        assert_eq!(polls.get(), stop_after);
    }
}

#[test]
fn another_reader_can_complete_while_one_is_paused() {
    let input = windows_document(&[b'y'; 8192]);
    let (paused, awaiting_pause) = sync_channel(0);
    let (resume, awaiting_resume) = sync_channel(0);
    let timeout = Duration::from_secs(5);
    std::thread::scope(|scope| {
        let first = scope.spawn(|| {
            let polls = Cell::new(0);
            let wait = move || {
                polls.set(polls.get() + 1);
                if polls.get() == 2 {
                    paused.send(()).unwrap();
                    awaiting_resume.recv_timeout(timeout).unwrap();
                }
                false
            };
            extract_with(&input, Limits::default(), &wait)
        });
        awaiting_pause.recv_timeout(timeout).unwrap();
        let second = extract(&input).unwrap();
        assert_eq!(second.text, format!("{}\n", "y".repeat(8192)));
        resume.send(()).unwrap();
        assert_eq!(first.join().unwrap().unwrap(), second);
    });
}

// A fixed sequence keeps failures reproducible on all supported platforms.
struct Sequence(u32);
impl Sequence {
    fn next(&mut self) -> usize {
        self.0 = self.0.wrapping_mul(1_664_525).wrapping_add(1_013_904_223);
        (self.0 >> 8) as usize
    }
}

#[test]
fn generated_inputs_return_the_same_result_twice() {
    // Corresponding encoded and decoded symbols, recorded independently.
    const ALPHABET: &[(u8, char)] = &[
        (b'A', 'A'),
        (b'z', 'z'),
        (b' ', ' '),
        (b'7', '7'),
        (0xe9, 'é'),
        (0xf1, 'ñ'),
        (0x93, '“'),
        (0x94, '”'),
        (b'\t', '\t'),
        (0x0b, '\n'),
        (0x07, '\t'),
        (0xa0, '\u{a0}'),
    ];
    let mut sequence = Sequence(0x71a4_0123);
    for case in 0..4096 {
        let length = sequence.next() % 256;
        let mut body = Vec::new();
        let mut expected = String::new();
        for _ in 0..length {
            let (byte, value) = ALPHABET[sequence.next() % ALPHABET.len()];
            body.push(byte);
            expected.push(value);
        }
        expected.push('\n');
        let input = windows_document(&body);
        let parsed = extract(&input).unwrap();
        assert_eq!(parsed.format, Format::Windows);
        assert_eq!(parsed.text, expected, "complete document {case}");
        assert!(!parsed.warnings.is_empty());
        assert_eq!(extract(&input), Ok(parsed));

        // Keep the identifying header, but cut off at least the last byte.
        let cutoff = 4 + sequence.next() % (input.len() - 4);
        let partial = &input[..cutoff];
        let result = extract(partial);
        assert!(
            matches!(result, Err(Error::Malformed(_))),
            "truncated document {case}"
        );
        assert_eq!(extract(partial), result);

        // Independent random byte strings start with an unrecognized signature.
        let mut other = vec![0xff];
        other.extend((0..length).map(|_| sequence.next() as u8));
        assert_eq!(extract(&other), Err(Error::Unknown));
        assert_eq!(extract(&other), Err(Error::Unknown));
    }
}
