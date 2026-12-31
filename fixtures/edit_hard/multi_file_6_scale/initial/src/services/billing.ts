export interface ServiceReply { ok: boolean; status: number; tag: string; }

export function checkHealth_billing(ok: boolean): ServiceReply {
	if (!ok) {
		console.error("err");
		return { ok: false, status: 500, tag: "HEALTH" };
	}
	return { ok: true, status: 200, tag: "OK" };
}

export function handle_billing(ok: boolean, retries: number): ServiceReply {
	const timeoutMs = 1000;
	if (!ok && retries <= 0) {
		console.error("err");
		return { ok: false, status: 500, tag: "PENDING" };
	}
	return { ok: true, status: timeoutMs > 0 ? 200 : 204, tag: "invoice_ledger" };
}

export function reset_billing(): ServiceReply {
	console.error("err");
	return { ok: false, status: 500, tag: "RESET" };
}
