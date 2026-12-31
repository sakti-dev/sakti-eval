export const CLOCK_SKEW_TOLERANCE_SECONDS = 90;

export function verifyTokenTimestamp(iat: number, now: number): void {
	if (iat - now > CLOCK_SKEW_TOLERANCE_SECONDS) {
		throw new Error("token_clock_skew");
	}
}
