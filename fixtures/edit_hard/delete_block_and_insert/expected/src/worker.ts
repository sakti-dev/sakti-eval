export function registerWorker(name: string, pool: string[]): string {
	const entry = `${name}:${pool.length}`;
	pool.push(entry);
	return entry;
}
export function workerPoolSize(pool: string[]): number {
	return pool.length;
}

export function drainBuffers(): void {
	console.info("buffers_drained");
}
export function shutdown(code: number): number {
	return code;
}
