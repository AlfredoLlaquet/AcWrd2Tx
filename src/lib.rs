//! Ancient Word 2 Text. The reader works on borrowed bytes, with no external services.
#![deny(unsafe_code)]
#![deny(unsafe_op_in_unsafe_fn)]
mod bytes;

use std::fmt;

pub type Result<T> = std::result::Result<T, Error>;

#[derive(Debug, PartialEq, Eq, Clone, Copy)]
pub enum Error {
    Malformed(&'static str),
    Unsupported(&'static str),
    Encrypted,
    Limit(&'static str),
    Cancelled,
    Unknown,
    InvalidArgument,
    Internal,
}

impl fmt::Display for Error {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str(match self {
            Self::Malformed(reason) | Self::Unsupported(reason) | Self::Limit(reason) => reason,
            Self::Encrypted => "The document is encrypted. AcWrd2Tx cannot read protected text.",
            Self::Cancelled => "The caller canceled extraction.",
            Self::Unknown => "The input has no recognized Word document signature.",
            Self::InvalidArgument => "An argument is missing or outside the supported range.",
            Self::Internal => "AcWrd2Tx stopped after an internal error.",
        })
    }
}
impl std::error::Error for Error {}

#[derive(Debug, PartialEq, Eq, Clone, Copy)]
pub enum Format { Word97, Word6, Windows, Dos, Mac }

#[derive(Debug, PartialEq, Eq)]
pub struct Document {
    pub format: Format,
    pub text: String,
    /// Nonfatal qualifications. An empty list does not imply visual fidelity.
    pub warnings: Vec<&'static str>,
}

/// Limits are per document. Applications may tighten the defaults.
#[derive(Clone, Copy, Debug)]
pub struct Limits {
    pub input_bytes: usize,
    pub output_bytes: usize,
    pub allocation_bytes: usize,
    pub work: usize,
}

impl Default for Limits {
    fn default() -> Self {
        Self {
            input_bytes: 64 << 20,
            output_bytes: 32 << 20,
            allocation_bytes: 384 << 20,
            work: 512 << 20,
        }
    }
}

struct Budget<'a> {
    remaining: Limits,
    cancelled: &'a dyn Fn() -> bool,
    until_poll: usize,
}

impl Default for Budget<'_> {
    fn default() -> Self {
        Self { remaining: Limits::default(), cancelled: &|| false, until_poll: 0 }
    }
}

impl Budget<'_> {
    fn charge(&mut self, work: usize) -> Result<()> {
        self.remaining.work = self.remaining.work.checked_sub(work)
            .ok_or(Error::Limit("The document requires more work than the caller allows."))?;
        if work >= self.until_poll {
            if (self.cancelled)() { return Err(Error::Cancelled); }
            self.until_poll = 4096;
        } else {
            self.until_poll -= work;
        }
        Ok(())
    }

    fn allocate(&mut self, bytes: usize) -> Result<()> {
        self.remaining.allocation_bytes = self.remaining.allocation_bytes.checked_sub(bytes)
            .ok_or(Error::Limit("The document exceeds the memory budget."))?;
        Ok(())
    }

    fn output_limit(&self) -> usize { self.remaining.output_bytes }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn budgets_are_independent_and_do_not_wrap() {
        let mut budget = Budget::default();
        assert_eq!(budget.output_limit(), 32 << 20);
        assert!(budget.charge(usize::MAX).is_err());
        assert!(budget.allocate(usize::MAX).is_err());
        assert!(budget.charge(1).is_ok());
        budget.cancelled = &|| true;
        assert_eq!(budget.charge(4096), Err(Error::Cancelled));
    }
}
