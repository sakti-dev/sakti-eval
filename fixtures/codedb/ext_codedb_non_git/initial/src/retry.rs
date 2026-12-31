pub fn etaComputeRetryMs(attempt: u64) -> u64 {
    750 * (attempt + 1)
}
