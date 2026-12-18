"""gates.py — gate deterministic (cưỡng chế ngay trong tiến trình worker).

Gồm: G2 size-cap, G6 scope, G10 secret, G11 acceptance. Các gate có trạng thái
(G1/G1b/G3/G5/G9) nằm ở ledger.py.
"""
from __future__ import annotations

import fnmatch
import re
from dataclasses import dataclass, field

from .config import Config

_TRUNC = "\n…[đã cắt bớt bởi gate G2]…\n"

# G10 — mẫu secret hay gặp; chỉ cần phát hiện để gắn cờ + che, không cần hoàn hảo.
_SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),                         # AWS access key id
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),               # GitHub token
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),                      # OpenAI-style key
    re.compile(r"(?i)\b(api[_-]?key|secret|password|token)\b\s*[:=]\s*['\"][^'\"]{8,}['\"]"),
]


@dataclass
class CapResult:
    diff: str
    summary: str
    files: list[str]
    oversize: bool
    flags: dict = field(default_factory=dict)


def cap_bundle(diff: str, summary: str, files: list[str], cfg: Config) -> CapResult:
    """G2 — chặn result-bundle phình context của orchestrator."""
    flags: dict = {}
    oversize = len(diff) > cfg.max_diff_chars
    if oversize:
        flags["truncated_diff"] = True
        flags["diff_original_chars"] = len(diff)
        diff = diff[: cfg.max_diff_chars] + _TRUNC
    if len(summary) > cfg.max_summary_chars:
        flags["truncated_summary"] = True
        summary = summary[: cfg.max_summary_chars] + " …[cắt]"
    if len(files) > cfg.max_files:
        flags["too_many_files"] = True
        flags["files_total"] = len(files)
        files = files[: cfg.max_files]
    return CapResult(diff=diff, summary=summary, files=files, oversize=oversize, flags=flags)


def tail(text: str, lines: int) -> str:
    return "\n".join(text.splitlines()[-lines:])


def scope_violations(files: list[str], allowed: list[str], forbidden: list[str]) -> list[str]:
    """G6 — file nằm ngoài allowed_paths hoặc chạm forbidden_paths."""
    bad: list[str] = []
    for f in files:
        if any(_match(f, pat) for pat in forbidden):
            bad.append(f)
            continue
        if allowed and not any(_match(f, pat) for pat in allowed):
            bad.append(f)
    return bad


def _match(path: str, pattern: str) -> bool:
    # Hỗ trợ '**' kiểu glob đơn giản bằng fnmatch (coi '**' ~ '*').
    pat = pattern.replace("**/", "*/").replace("**", "*")
    return fnmatch.fnmatch(path, pat) or fnmatch.fnmatch(path, pattern)


def scan_and_redact_secrets(text: str) -> tuple[str, int]:
    """G10 — che secret trong diff, trả (text_đã_che, số_lần_khớp)."""
    count = 0
    for pat in _SECRET_PATTERNS:
        text, n = pat.subn("[REDACTED-SECRET]", text)
        count += n
    return text, count
