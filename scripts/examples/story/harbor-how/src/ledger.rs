//! Ledger writes.

/// Rows written in one transaction.
pub const BATCH: usize = 1;

/// How many transactions it takes to write `rows` rows.
pub fn transactions(rows: usize) -> usize {
    rows.div_ceil(BATCH)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_row_is_written() {
        assert!(transactions(1000) * BATCH >= 1000);
    }
}
