//! Single-document filter. Only recovered text goes to standard output.
#![forbid(unsafe_code)]
use acwrd2tx::{extract_with, Limits};
use std::ffi::OsString;
use std::fs::File;
use std::io::{self, Read, Write};
use std::process::ExitCode;

const HELP: &str = "AcWrd2Tx — extract UTF-8 text from a legacy Microsoft Word document.

Usage: acwrd2tx [--max-input BYTES] [--max-output BYTES] [--] FILE
       acwrd2tx --version
       acwrd2tx --help

Use - to read standard input. Use -- before a filename beginning with a dash.
The default limits are 64 MiB of input and 32 MiB of output. Options may
lower these limits. Redirect standard output to a different file to save text.
The original document is opened only for reading.

Exit codes: 0 success, 1 text with warnings, 2 usage or input/output error,
3 unrecognized or unsupported format, 4 damaged data, 5 encrypted,
6 resource limit, 7 canceled, 8 internal error.";

type Failure = (u8, String);

fn parse_limit(value: Option<OsString>, maximum: usize) -> Result<usize, Failure> {
    value
        .and_then(|s| s.to_str()?.parse().ok())
        .filter(|&n| n <= maximum)
        .ok_or_else(|| (2, format!("Specify a byte count between 0 and {maximum}.")))
}

fn read_document(mut reader: impl Read, maximum: usize) -> Result<Vec<u8>, Failure> {
    let mut data = Vec::new();
    let mut block = [0; 32768];
    loop {
        let capacity = block.len().min(maximum + 1 - data.len());
        let count = match reader.read(&mut block[..capacity]) {
            Ok(0) => break,
            Ok(n) => n,
            Err(e) if e.kind() == io::ErrorKind::Interrupted => continue,
            Err(e) => return Err((2, format!("Could not read the document. {e}"))),
        };
        if data.len() + count > maximum {
            return Err((
                6,
                format!("The document exceeds the input limit of {maximum} bytes."),
            ));
        }
        data.try_reserve(count).map_err(|_| {
            (
                6,
                "There is not enough memory to read this document.".into(),
            )
        })?;
        data.extend_from_slice(&block[..count]);
    }
    Ok(data)
}

fn run() -> Result<u8, Failure> {
    let mut limits = Limits::default();
    let mut args = std::env::args_os().skip(1);
    let mut literal = false;
    let path = loop {
        let arg = args.next().ok_or_else(|| (2, HELP.into()))?;
        match arg.to_str() {
            Some("--help" | "-h") if !literal => {
                println!("{HELP}");
                return Ok(0);
            }
            Some("--version") if !literal => {
                println!("acwrd2tx {}", env!("CARGO_PKG_VERSION"));
                return Ok(0);
            }
            Some("--") if !literal => literal = true,
            Some("--max-input") if !literal => {
                limits.input_bytes = parse_limit(args.next(), limits.input_bytes)?
            }
            Some("--max-output") if !literal => {
                limits.output_bytes = parse_limit(args.next(), limits.output_bytes)?
            }
            Some(s) if !literal && s.starts_with('-') && s != "-" => {
                return Err((
                    2,
                    format!("Unknown option {s}. Use --help for the list of options."),
                ))
            }
            _ => break arg,
        }
    };
    if args.next().is_some() {
        return Err((2, "Specify one document at a time.".into()));
    }
    let data = if path == "-" && !literal {
        read_document(io::stdin().lock(), limits.input_bytes)?
    } else {
        let file = File::open(&path)
            .map_err(|e| (2, format!("Could not open {}. {e}", path.to_string_lossy())))?;
        read_document(file, limits.input_bytes)?
    };
    let document =
        extract_with(&data, limits, &|| false).map_err(|e| (e.status() as u8, e.to_string()))?;
    let mut stdout = io::stdout().lock();
    stdout
        .write_all(document.text.as_bytes())
        .and_then(|_| stdout.flush())
        .map_err(|e| (2, format!("Could not write the extracted text. {e}")))?;
    for warning in &document.warnings {
        let _ = writeln!(io::stderr(), "acwrd2tx: {warning}");
    }
    Ok(u8::from(!document.warnings.is_empty()))
}

fn main() -> ExitCode {
    match run() {
        Ok(code) => code.into(),
        Err((code, message)) => {
            let _ = writeln!(io::stderr(), "acwrd2tx: {message}");
            code.into()
        }
    }
}
