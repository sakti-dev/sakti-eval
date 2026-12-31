export const BACKOFF_BASE_MS = 250;
export const BACKOFF_MULTIPLIER = 3.5;

export function computeBackoffMs(attempt: number): number {
	return Math.round(BACKOFF_BASE_MS * Math.pow(BACKOFF_MULTIPLIER, attempt));
}
