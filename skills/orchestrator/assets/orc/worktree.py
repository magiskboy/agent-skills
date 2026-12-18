"""worktree.py — git worktree cô lập cho một lần chạy worker.

Worker luôn làm trong worktree + branch riêng cắt từ HEAD của repo. Sau khi chạy,
ta thu diff so với base, danh sách file, rồi commit để branch giữ thay đổi cho
orchestrator merge sau. Không bao giờ push/merge/đổi branch của repo gốc.
"""
from __future__ import annotations

import os
import random
import re
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path


def _git(cwd: str | Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True, text=True,
    )


def is_git_repo(cwd: str | Path) -> bool:
    return _git(cwd, "rev-parse", "--git-dir").returncode == 0


@dataclass
class Worktree:
    repo: str
    path: str
    branch: str
    base: str

    @classmethod
    def create(cls, repo: str, name_hint: str) -> "Worktree":
        base = _git(repo, "rev-parse", "HEAD").stdout.strip()
        safe = re.sub(r"[^A-Za-z0-9_.-]", "-", name_hint) or "subtask"
        branch = f"orc/{safe}-{int(time.time())}-{os.getpid()}"
        root = os.environ.get("ORC_WORKTREE_ROOT") or os.environ.get("TMPDIR") or "/tmp"
        path = str(Path(root) / f"orc-wt-{safe}-{os.getpid()}-{random.randint(1000, 9999)}")
        r = _git(repo, "worktree", "add", "-q", "-b", branch, path, base)
        if r.returncode != 0:
            raise RuntimeError(f"không tạo được worktree: {r.stderr.strip()}")
        return cls(repo=repo, path=path, branch=branch, base=base)

    def stage(self) -> None:
        _git(self.path, "add", "-A")

    def diff(self) -> str:
        return _git(self.path, "diff", "--cached", self.base).stdout

    def files_changed(self) -> list[str]:
        out = _git(self.path, "diff", "--cached", "--name-only", self.base).stdout
        return [l for l in out.splitlines() if l.strip()]

    def commit(self, message: str) -> None:
        _git(
            self.path,
            "-c", "user.name=orchestrator", "-c", "user.email=orc@local",
            "commit", "-q", "-m", message,
        )

    def remove(self) -> None:
        _git(self.repo, "worktree", "remove", "--force", self.path)
