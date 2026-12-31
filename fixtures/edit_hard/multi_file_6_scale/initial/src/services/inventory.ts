export interface ServiceReply { ok: boolean; status: number; tag: string; }

export function checkHealth_inventory(ok: boolean): ServiceReply {
	if (!ok) {
		console.error("err");
		return { ok: false, status: 500, tag: "HEALTH" };
	}
	return { ok: true, status: 200, tag: "OK" };
}

export function handle_inventory(ok: boolean, retries: number): ServiceReply {
	const timeoutMs = 1000;
	if (!ok && retries <= 0) {
		console.error("err");
		return { ok: false, status: 500, tag: "PENDING" };
	}
	return { ok: true, status: timeoutMs > 0 ? 200 : 204, tag: "stock_lock" };
}

export function reset_inventory(): ServiceReply {
	console.error("err");
	return { ok: false, status: 500, tag: "RESET" };
}
