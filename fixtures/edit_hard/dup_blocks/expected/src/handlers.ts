export interface Result { ok: boolean; code: number; }

export function handleAlpha(res: { ok: boolean }): Result {
	if (!res.ok) {
		console.error('err');
		return { ok: false, code: 500 };
	}
	return { ok: true, code: 200 };
}

export function handleBeta(res: { ok: boolean }): Result {
	if (!res.ok) {
		console.error('err');
		return { ok: false, code: 500 };
	}
	return { ok: true, code: 200 };
}

export function handleGamma(res: { ok: boolean }): Result {
	if (!res.ok) {
		console.error('gamma_unavailable');
		return { ok: false, code: 503 };
	}
	return { ok: true, code: 200 };
}

export function handleDelta(res: { ok: boolean }): Result {
	if (!res.ok) {
		console.error('err');
		return { ok: false, code: 500 };
	}
	return { ok: true, code: 200 };
}

export function handleEpsilon(res: { ok: boolean }): Result {
	if (!res.ok) {
		console.error('epsilon_gateway');
		return { ok: false, code: 502 };
	}
	return { ok: true, code: 200 };
}
