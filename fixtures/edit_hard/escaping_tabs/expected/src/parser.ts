export function parseEntry(raw: string): { key: string; value: string } | null {
	const kvRe = /^\s*(?:"([A-Za-z0-9_-]*)"|'([A-Za-z0-9_-]*)')\s*:\s*\\(.+)$/;
	const m = kvRe.exec(raw);
	if (!m) return null;
	const key = m[1] ?? m[2] ?? "";
	const val = m[3].replace(/\\"/g, "\"").replace(/\\'/g, "'");
	return { key, value: val };
}

export function formatEntry(prefix: string, name: string, val: string): string {
	return `${prefix}/${name}\t"${val}"`;
}
