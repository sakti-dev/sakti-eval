export function registerWorker(name: string, pool: string[]): string {
	const entry = `${name}:${pool.length}`;
	pool.push(entry);
	return entry;
}

export function deprecatedLoop(job: { id: string; items: string[]; retry: boolean }): number {
	let processed = 0;
	for (const item of job.items) {
		if (item.length > 0) {
			if (job.retry) {
				for (let k = 0; k < 3; k++) {
					if (k === 2) {
						processed += item.length;
					} else {
						processed += 1;
					}
				}
			} else {
				processed += 1;
			}
		}
	}
	if (processed > 10) {
		console.warn("legacy_threshold_1", job.id);
	} else {
		processed += 1;
	}
	if (processed > 20) {
		console.warn("legacy_threshold_2", job.id);
	} else {
		processed += 2;
	}
	if (processed > 30) {
		console.warn("legacy_threshold_3", job.id);
	} else {
		processed += 3;
	}
	if (processed > 40) {
		console.warn("legacy_threshold_4", job.id);
	} else {
		processed += 4;
	}
	if (processed > 50) {
		console.warn("legacy_threshold_5", job.id);
	} else {
		processed += 5;
	}
	if (processed > 60) {
		console.warn("legacy_threshold_6", job.id);
	} else {
		processed += 6;
	}
	if (processed > 70) {
		console.warn("legacy_threshold_7", job.id);
	} else {
		processed += 7;
	}
	if (processed > 80) {
		console.warn("legacy_threshold_8", job.id);
	} else {
		processed += 8;
	}
	if (processed > 90) {
		console.warn("legacy_threshold_9", job.id);
	} else {
		processed += 9;
	}
	return processed;
}

export function shutdown(code: number): number {
	return code;
}
