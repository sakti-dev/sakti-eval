"""Minimal Harbor / Terminal-Bench BaseAgent wrapper for Sakti's `sakti-run`.

Usage with Harbor:
    harbor run --dataset terminal-bench --agent-import-path sakti_agent:SaktiAgent \
        --model vibe/devstral-2 --agent-kwarg sakti_run_bin=/path/to/sakti-run
"""

from __future__ import annotations

import json
import os
import shlex
from pathlib import Path
from typing import Any


class SaktiAgent:
    """Thin adapter mirroring Harbor's BaseAgent (`setup` + `run`) contract.

    Deliberately avoids importing `harbor` at module load so syntax checks and
    dry-run inspection work even outside a Harbor virtualenv.
    """

    def __init__(
        self,
        logs_dir: Path,
        model_name: str | None = None,
        sakti_run_bin: str | None = None,
        provider: str = "vibe",
        timeout_ms: int = 180_000,
        remote_bin: str = "/usr/local/bin/sakti-run",
        **_: Any,
    ) -> None:
        self.logs_dir = Path(logs_dir)
        self.provider = provider
        self.model = model_name
        if model_name and "/" in model_name:
            prefix, rest = model_name.split("/", 1)
            if prefix in {"vibe", "pi", "codex"}:
                self.provider = prefix
                self.model = rest
        self.sakti_run_bin = sakti_run_bin or os.environ.get("SAKTI_RUN_BIN", "sakti-run")
        self.timeout_ms = timeout_ms
        self.remote_bin = remote_bin

    @staticmethod
    def name() -> str:
        return "sakti"

    async def setup(self, environment: Any) -> None:
        local_bin = Path(self.sakti_run_bin)
        if not local_bin.is_file():
            raise FileNotFoundError(f"sakti-run binary not found: {local_bin}")
        await environment.upload_file(str(local_bin), self.remote_bin)
        await environment.exec(f"chmod +x {shlex.quote(self.remote_bin)}")

    async def run(self, instruction: str, environment: Any, context: Any) -> None:
        prompt_path = "/tmp/sakti-instruction.md"
        trace_path = "/tmp/sakti-trace.json"
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        local_prompt = self.logs_dir / "instruction.md"
        local_prompt.write_text(instruction, encoding="utf-8")
        await environment.upload_file(str(local_prompt), prompt_path)

        args = [
            self.remote_bin,
            "--provider",
            self.provider,
            "--timeout-ms",
            str(self.timeout_ms),
            "--cwd",
            ".",
            "--prompt-file",
            prompt_path,
            "--trace-out",
            trace_path,
        ]
        if self.model:
            args.extend(["--model", self.model])

        result = await environment.exec(" ".join(shlex.quote(a) for a in args))
        local_trace = self.logs_dir / "trace.json"
        try:
            await environment.download_file(trace_path, str(local_trace))
        except Exception:
            local_trace.write_text("", encoding="utf-8")

        if local_trace.is_file() and local_trace.stat().st_size > 0:
            try:
                trace = json.loads(local_trace.read_text(encoding="utf-8"))
                context.n_input_tokens = int(trace.get("input_tokens", 0))
                context.n_output_tokens = int(trace.get("output_tokens", 0))
                context.n_cache_tokens = int(trace.get("cached_tokens", 0))
                context.cost_usd = float(trace.get("cost_usd", 0.0))
                context.metadata = {
                    "termination": trace.get("termination"),
                    "returncode": getattr(result, "return_code", None),
                }
            except (json.JSONDecodeError, TypeError, ValueError):
                pass
