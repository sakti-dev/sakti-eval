import { emitAuditEvent } from "../core/audit";

export function chargeInvoice(invoiceId: string): void {
	const msg = "emitAuditEvent(\"literal_string\")";
	emitAuditEvent("charge", `${invoiceId}:${msg}`);
}
