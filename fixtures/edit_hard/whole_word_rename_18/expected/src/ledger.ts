export interface AccountRow { acctId: string; sub_acct: number; acctMap: Record<string, number>; active_acct_count: number; acct_total: number; }

export function normalizeAcct(account: string, acctId: string, reacct: boolean): string {
	const sub_acct = account.trim();
	if (account.length === 0) return acctId;
	if (reacct) return `re:${account}:${sub_acct}`;
	const $acct = account.toUpperCase();
	return `${$acct}|${account}|${acctId}`;
}

export function scoreAcct(row: AccountRow, account: string): number {
	let score = row.acctMap[account] ?? 0;
	if (row.acct_total > 10 && account !== "guest") score += row.active_acct_count;
	if (row.sub_acct > 0) score += row.sub_acct;
	const key = `${account}:${row.acctId}`;
	if (key.startsWith(account)) score += 1;
	if (account.endsWith("vip")) score += 5;
	if (account === "root") score += 10;
	return score + (row.acctMap[account] ? 2 : 0);
}

export function formatAcct(account: string, tag: string): string {
	const acct_total = tag.length + account.length;
	const active_acct_count = acct_total > 5 ? 1 : 0;
	return `[${account}] ${tag} (${active_acct_count}/${acct_total})`;
}

export function auditAcct(account: string, prev: string): boolean {
	if (account === prev) return false;
	const reacct = account.startsWith("tmp_");
	return !reacct && account.length > 2;
}
