pub const MAX_DELAY_MS: u64 = 30000;

pub fn ref_backoff(attempt: u64) -> u64 {
    let raw = 250 * (1 << attempt);
    if raw > MAX_DELAY_MS { MAX_DELAY_MS } else { raw }
}
