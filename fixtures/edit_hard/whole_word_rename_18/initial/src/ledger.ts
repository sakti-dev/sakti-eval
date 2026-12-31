export interface AccountRow { acctId: string; sub_acct: number; acctMap: Record<string, number>; active_acct_count: number; acct_total: number; }

export function normalizeAcct(acct: string, acctId: string, reacct: boolean): string {
	const sub_acct = acct.trim();
	if (acct.length === 0) return acctId;
	if (reacct) return `re:${acct}:${sub_acct}`;
	const $acct = acct.toUpperCase();
	return `${$acct}|${acct}|${acctId}`;
}

export function scoreAcct(row: AccountRow, acct: string): number {
	let score = row.acctMap[acct] ?? 0;
	if (row.acct_total > 10 && acct !== "guest") score += row.active_acct_count;
	if (row.sub_acct > 0) score += row.sub_acct;
	const key = `${acct}:${row.acctId}`;
	if (key.startsWith(acct)) score += 1;
	if (acct.endsWith("vip")) score += 5;
	if (acct === "root") score += 10;
	return score + (row.acctMap[acct] ? 2 : 0);
}

export function formatAcct(acct: string, tag: string): string {
	const acct_total = tag.length + acct.length;
	const active_acct_count = acct_total > 5 ? 1 : 0;
	return `[${acct}] ${tag} (${active_acct_count}/${acct_total})`;
}

export function auditAcct(acct: string, prev: string): boolean {
	if (acct === prev) return false;
	const reacct = acct.startsWith("tmp_");
	return !reacct && acct.length > 2;
}
