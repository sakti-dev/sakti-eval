import { emitAuditEvent } from "../core/audit";

export function loginUser(id: string): boolean {
	// Documentation example: emitAuditEvent("comment_only", id)
	emitAuditEvent("login", id);
	return true;
}
