import { emitAuditEvent } from "../src/core/audit";

export function testAudit(): void {
	emitAuditEvent("test_case", "ignored");
}
