export interface ServiceReply { ok: boolean; status: number; tag: string; }

export function checkHealth_notifications(ok: boolean): ServiceReply {
	if (!ok) {
		console.error("err");
		return { ok: false, status: 500, tag: "HEALTH" };
	}
	return { ok: true, status: 200, tag: "OK" };
}

export function handle_notifications(ok: boolean, retries: number): ServiceReply {
	const timeoutMs = 1000;
	if (!ok && retries <= 0) {
		console.error("err");
		return { ok: false, status: 500, tag: "PENDING" };
	}
	return { ok: true, status: timeoutMs > 0 ? 200 : 204, tag: "mail_batch" };
}

export function reset_notifications(): ServiceReply {
	console.error("err");
	return { ok: false, status: 500, tag: "RESET" };
}
