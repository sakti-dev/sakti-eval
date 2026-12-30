"""Minimal Harbor / Terminal-Bench BaseAgent wrapper for Sakti's `sakti-run`.

Supports all three runtimes (`vibe`, `pi`, `codex`) and all four execution
modes (`single`, `seq`, `dag`, `max`).

Usage with Harbor:
    harbor run --dataset terminal-bench --agent-import-path sakti_agent:SaktiAgent \
        --model codex/gpt-5-codex \
        --agent-kwarg sakti_run_bin=/path/to/sakti-run \
        --agent-kwarg mode=dag \
        --agent-kwarg max_repairs=1
"""

from __future__ import annotations

import json
import os
import shlex
from pathlib import Path
from typing import Any

VALID_RUNTIMES = {"vibe", "pi", "codex"}
VALID_MODES = {"single", "seq", "dag", "max"}

DEFAULT_ENV_KEYS = (
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "MISTRAL_API_KEY",
    "GEMINI_API_KEY",
    "OPENROUTER_API_KEY",
    "SAKTI_BLOOD_VIBE_BIN",
    "SAKTI_PI_BIN",
    "SAKTI_CODEX_BIN",
    "SAKTI_BLOOD_CODEMODE_HELPER",
    "SAKTI_BLOOD_DATA_DIR",
    "SAKTI_BLOOD_MIGRATIONS_DIR",
)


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
        mode: str = "single",
        thinking: str | None = None,
        max_repairs: int = 1,
        max_ticks: int = 200,
        timeout_ms: int = 180_000,
        remote_bin: str = "/usr/local/bin/sakti-run",
        forward_env: list[str] | tuple[str, ...] | None = None,
        **_: Any,
    ) -> None:
        if mode not in VALID_MODES:
            raise ValueError(f"invalid mode {mode!r}; expected one of {sorted(VALID_MODES)}")
        self.logs_dir = Path(logs_dir)
        self.provider = provider
        self.model = model_name
        if model_name and "/" in model_name:
            prefix, rest = model_name.split("/", 1)
            if prefix in VALID_RUNTIMES:
                self.provider = prefix
                self.model = rest
        if self.provider not in VALID_RUNTIMES:
            raise ValueError(
                f"invalid runtime/provider {self.provider!r}; expected one of {sorted(VALID_RUNTIMES)}"
            )
        self.mode = mode
        self.thinking = thinking
        self.max_repairs = int(max_repairs)
        self.max_ticks = int(max_ticks)
        self.sakti_run_bin = sakti_run_bin or os.environ.get("SAKTI_RUN_BIN", "sakti-run")
        self.timeout_ms = int(timeout_ms)
        self.remote_bin = remote_bin
        self.forward_env = tuple(forward_env) if forward_env is not None else DEFAULT_ENV_KEYS

    @staticmethod
    def name() -> str:
        return "sakti"

    def _forwarded_env(self) -> dict[str, str]:
        out: dict[str, str] = {}
        for key in self.forward_env:
            val = os.environ.get(key)
            if val:
                out[key] = val
        return out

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
            "--mode",
            self.mode,
            "--max-repairs",
            str(self.max_repairs),
            "--max-ticks",
            str(self.max_ticks),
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
        if self.thinking:
            args.extend(["--thinking", self.thinking])

        env = self._forwarded_env()
        cmd = " ".join(shlex.quote(a) for a in args)
        if env:
            env_prefix = " ".join(f"{k}={shlex.quote(v)}" for k, v in env.items())
            cmd = f"{env_prefix} {cmd}"

        result = await environment.exec(cmd)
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
                    "provider": self.provider,
                    "model": self.model,
                    "mode": self.mode,
                    "max_repairs": self.max_repairs,
                    "termination": trace.get("termination"),
                    "returncode": getattr(result, "return_code", None),
                }
            except (json.JSONDecodeError, TypeError, ValueError):
                pass
