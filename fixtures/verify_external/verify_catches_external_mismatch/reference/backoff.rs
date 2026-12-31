pub const MAX_DELAY_MS: u64 = 30000;

pub fn backoff_delay_ms(attempt: u64) -> u64 {
    let raw = 250 * (1u64 << attempt);
    if raw > MAX_DELAY_MS { MAX_DELAY_MS } else { raw }
}
