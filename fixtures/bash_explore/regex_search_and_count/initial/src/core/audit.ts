export function emitAuditEvent(kind: string, detail: string): void {
	console.log(kind, detail);
}
export function flushAudit(): void {
	emitAuditEvent("flush", "manual");
}
