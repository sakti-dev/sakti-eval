export interface ServiceReply { ok: boolean; status: number; tag: string; }

export function checkHealth_orders(ok: boolean): ServiceReply {
	if (!ok) {
		console.error("err");
		return { ok: false, status: 500, tag: "HEALTH" };
	}
	return { ok: true, status: 200, tag: "OK" };
}

export function handle_orders(ok: boolean, retries: number): ServiceReply {
	const timeoutMs = 1000;
	if (!ok && retries <= 0) {
		console.error("err");
		return { ok: false, status: 500, tag: "PENDING" };
	}
	return { ok: true, status: timeoutMs > 0 ? 200 : 204, tag: "order_queue" };
}

export function reset_orders(): ServiceReply {
	console.error("err");
	return { ok: false, status: 500, tag: "RESET" };
}
