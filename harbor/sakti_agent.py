"""Hybrid Harbor / Terminal-Bench adapter keeping `sakti-run` and web-login
provider sessions (`codex`, `pi`, `vibe`) on the host.

How it works:
1. Snapshots the container workspace into a host temp directory.
2. Starts a localhost-only HTTP bridge (`127.0.0.1:0`, random per-run bearer
   token) that forwards `POST /exec` into Harbor's `environment.exec()`.
3. Runs `sakti-run` locally on the host (zero credentials or provider CLIs
   copied into the container) with `--mode single|seq|dag|max`.
4. Syncs the final workspace files (excluding `.git`) back into the container
   so Terminal-Bench's verifier grades the real container state.

Usage with Harbor:
    harbor run --dataset terminal-bench@2.0 \
        --agent-import-path sakti_agent:SaktiAgent \
        --model codex/gpt-5-codex \
        --agent-kwarg sakti_run_bin=/path/to/sakti-run \
        --agent-kwarg mode=dag \
        --agent-kwarg max_repairs=1
"""

from __future__ import annotations

import asyncio
import json
import os
import secrets
import shlex
import subprocess
import tarfile
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

VALID_RUNTIMES = {"vibe", "pi", "codex"}
VALID_MODES = {"single", "seq", "dag", "max"}


class _RemoteExecBridge:
    """Localhost HTTP bridge routing `sakti-run` bash calls into Harbor."""

    def __init__(self, environment: Any, loop: asyncio.AbstractEventLoop, workdir: str) -> None:
        self._env = environment
        self._loop = loop
        self._workdir = workdir
        self.token = secrets.token_urlsafe(32)
        bridge = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:
                return

            def do_POST(self) -> None:
                if self.path != "/exec":
                    self.send_response(404)
                    self.end_headers()
                    return
                auth = self.headers.get("Authorization", "")
                if auth != f"Bearer {bridge.token}":
                    self.send_response(401)
                    self.end_headers()
                    return
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length > 0 else b"{}"
                try:
                    payload = json.loads(raw.decode("utf-8"))
                    command = str(payload["command"])
                    cwd = payload.get("cwd") or bridge._workdir
                    timeout_ms = payload.get("timeout_ms")
                except (KeyError, ValueError, TypeError, json.JSONDecodeError):
                    self._send_json(400, {"error": "invalid_request"})
                    return

                wrapped = f"cd {shlex.quote(str(cwd))} && {command}"
                timeout_sec = (int(timeout_ms) / 1000.0) if timeout_ms else None
                try:
                    coro = bridge._env.exec(wrapped, timeout_sec=timeout_sec)
                except TypeError:
                    coro = bridge._env.exec(wrapped)
                fut = asyncio.run_coroutine_threadsafe(coro, bridge._loop)
                try:
                    res = fut.result(timeout=(timeout_sec + 5.0) if timeout_sec else None)
                    stdout = getattr(res, "stdout", "") or ""
                    stderr = getattr(res, "stderr", "") or ""
                    output = stdout if not stderr else (f"{stdout}\n{stderr}" if stdout else stderr)
                    self._send_json(
                        200,
                        {
                            "exit_code": getattr(res, "return_code", 0),
                            "timed_out": False,
                            "output": output,
                        },
                    )
                except TimeoutError:
                    self._send_json(
                        200,
                        {"exit_code": None, "timed_out": True, "output": "command timed out"},
                    )
                except Exception as exc:
                    self._send_json(
                        500,
                        {"exit_code": 1, "timed_out": False, "output": str(exc)},
                    )

            def _send_json(self, status: int, data: dict[str, Any]) -> None:
                body = json.dumps(data).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        port = self._server.server_address[1]
        self.url = f"http://127.0.0.1:{port}/exec"
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    def start(self) -> None:
        self._thread.start()

    def close(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=2.0)


def _tar_exclude_git(tarinfo: tarfile.TarInfo) -> tarfile.TarInfo | None:
    parts = Path(tarinfo.name).parts
    if ".git" in parts:
        return None
    return tarinfo


class SaktiAgent:
    """Host-side hybrid adapter mirroring Harbor's BaseAgent contract."""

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
        container_workdir: str | None = None,
        forward_env: list[str] | tuple[str, ...] = (),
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
        self.container_workdir = container_workdir
        # Web-login / OAuth stays on the host by default; env forwarding is strictly opt-in.
        self.forward_env = tuple(forward_env)

    @staticmethod
    def name() -> str:
        return "sakti"

    async def setup(self, environment: Any) -> None:
        # Hybrid mode keeps sakti-run and provider CLIs/logins strictly on the host.
        if not Path(self.sakti_run_bin).is_file():
            raise FileNotFoundError(f"sakti-run binary not found: {self.sakti_run_bin}")

    async def _detect_workdir(self, environment: Any) -> str:
        if self.container_workdir:
            return self.container_workdir
        res = await environment.exec("pwd")
        pwd = (getattr(res, "stdout", "") or "").strip()
        return pwd or "/workspace"

    async def _pull_workspace(self, environment: Any, workdir: str, dest: Path) -> None:
        remote_tar = "/tmp/sakti-in.tar"
        local_tar = dest.parent / "sakti-in.tar"
        await environment.exec(
            f"tar --exclude=.git -C {shlex.quote(workdir)} -cf {shlex.quote(remote_tar)} ."
        )
        await environment.download_file(remote_tar, str(local_tar))
        dest.mkdir(parents=True, exist_ok=True)
        with tarfile.open(local_tar, "r:") as tf:
            tf.extractall(dest)
        local_tar.unlink(missing_ok=True)

    async def _push_workspace(self, environment: Any, src: Path, workdir: str) -> None:
        local_tar = src.parent / "sakti-out.tar"
        remote_tar = "/tmp/sakti-out.tar"
        with tarfile.open(local_tar, "w:") as tf:
            tf.add(src, arcname=".", filter=_tar_exclude_git)
        await environment.upload_file(str(local_tar), remote_tar)
        await environment.exec(f"tar -xf {shlex.quote(remote_tar)} -C {shlex.quote(workdir)}")
        local_tar.unlink(missing_ok=True)

    async def run(self, instruction: str, environment: Any, context: Any) -> None:
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        local_prompt = self.logs_dir / "instruction.md"
        local_trace = self.logs_dir / "trace.json"
        local_prompt.write_text(instruction, encoding="utf-8")

        workdir = await self._detect_workdir(environment)
        loop = asyncio.get_running_loop()
        bridge = _RemoteExecBridge(environment, loop, workdir)
        bridge.start()

        try:
            with tempfile.TemporaryDirectory(prefix="sakti-harbor-") as tmp:
                host_ws = Path(tmp) / "workspace"
                await self._pull_workspace(environment, workdir, host_ws)

                args = [
                    self.sakti_run_bin,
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
                    str(host_ws),
                    "--prompt-file",
                    str(local_prompt),
                    "--trace-out",
                    str(local_trace),
                    "--remote-exec-url",
                    bridge.url,
                    "--remote-exec-token",
                    bridge.token,
                ]
                if self.model:
                    args.extend(["--model", self.model])
                if self.thinking:
                    args.extend(["--thinking", self.thinking])

                proc_env = dict(os.environ)
                for key in self.forward_env:
                    if key in os.environ:
                        proc_env[key] = os.environ[key]

                def _run_local() -> subprocess.CompletedProcess[str]:
                    return subprocess.run(
                        args,
                        env=proc_env,
                        text=True,
                        capture_output=True,
                        check=False,
                    )

                result = await asyncio.to_thread(_run_local)
                await self._push_workspace(environment, host_ws, workdir)
        finally:
            bridge.close()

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
                    "returncode": result.returncode,
                }
            except (json.JSONDecodeError, TypeError, ValueError):
                pass
