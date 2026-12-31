export function validateTenant(tenantId: string): boolean {
	if (!tenantId || tenantId.trim().length === 0) {
		return false;
	}
	return tenantId.startsWith("org_");
}

export function handleOrdersRequest(tenantId: string): { status: number; tag: string } {
	if (!validateTenant(tenantId)) {
		return { status: 409, tag: 'ORD' };
	}
	return { status: 200, tag: 'OK' };
}
