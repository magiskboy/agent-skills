"""backends.py — adapter chạy worker qua OpenCode hoặc Cursor CLI.

Cùng một interface (Backend.run / Backend.summary) để orchestrator đổi backend
không phải sửa gì. Output JSON của hai CLI KHÔNG chứa diff — diff do worktree.py
tự thu, nên result-bundle đồng nhất bất kể backend.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from dataclasses import dataclass


@dataclass
class RunResult:
    raw: str          # stdout thô của backend
    returncode: int
    timed_out: bool
    stderr_tail: str


class Backend:
    name = "base"
    def available(self) -> bool: ...
    def run(self, prompt: str, model: str, cwd: str, timeout: int) -> RunResult: ...
    def summary(self, raw: str) -> str: ...

    @staticmethod
    def _exec(cmd: list[str], cwd: str, timeout: int) -> RunResult:
        try:
            p = subprocess.run(
                cmd, cwd=cwd, capture_output=True, text=True,
                timeout=(timeout if timeout and timeout > 0 else None),
            )
            tail = "\n".join(p.stderr.splitlines()[-20:])
            return RunResult(raw=p.stdout, returncode=p.returncode, timed_out=False, stderr_tail=tail)
        except subprocess.TimeoutExpired as e:
            out = e.stdout or ""
            if isinstance(out, bytes):
                out = out.decode("utf-8", "replace")
            return RunResult(raw=out, returncode=124, timed_out=True, stderr_tail=f"timeout sau {timeout}s")


class OpenCodeBackend(Backend):
    name = "opencode"

    def available(self) -> bool:
        return shutil.which("opencode") is not None

    def run(self, prompt: str, model: str, cwd: str, timeout: int) -> RunResult:
        cmd = ["opencode", "run", "--format", "json"]
        if model:
            cmd += ["--model", model]
        cmd.append(prompt)
        return self._exec(cmd, cwd, timeout)

    def summary(self, raw: str) -> str:
        # --format json là NDJSON sự kiện; lấy best-effort đoạn text cuối.
        last = ""
        for line in raw.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except ValueError:
                continue
            for key in ("text", "content", "message"):
                val = obj.get(key) if isinstance(obj, dict) else None
                if isinstance(val, str) and val.strip():
                    last = val
        return last


class CursorBackend(Backend):
    name = "cursor"

    def __init__(self) -> None:
        self.bin = os.environ.get("CURSOR_CLI_BIN", "cursor-agent")

    def available(self) -> bool:
        return shutil.which(self.bin) is not None

    def run(self, prompt: str, model: str, cwd: str, timeout: int) -> RunResult:
        cmd = [self.bin, "-p", "--output-format", "json", "--force", "--trust", "--workspace", cwd]
        if model:
            cmd += ["--model", model]
        cmd.append(prompt)
        return self._exec(cmd, cwd, timeout)

    def summary(self, raw: str) -> str:
        try:
            obj = json.loads(raw)
            return str(obj.get("result", "")) if isinstance(obj, dict) else ""
        except ValueError:
            return ""


def get_backend(name: str) -> Backend:
    name = (name or "").strip().lower()
    if name == "opencode":
        return OpenCodeBackend()
    if name == "cursor":
        return CursorBackend()
    raise ValueError(f"backend không hỗ trợ: {name!r} (dùng 'opencode' hoặc 'cursor')")
