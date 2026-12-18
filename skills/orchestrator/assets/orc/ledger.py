"""ledger.py — gate CÓ TRẠNG THÁI, giữ trong một file JSON (ngoài prompt).

Mỗi lần chạy worker là một tiến trình mới, nên trạng thái (số vòng, ngân sách…)
phải nằm ở file để giới hạn do code cưỡng chế chứ không phải do model tự nhớ.

Gate: G1 max_attempts, G1b no-progress, G3 char_budget, G5 parallel/subtasks,
G9 backend errors liên tiếp.
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from .config import Config


@dataclass
class Decision:
    allow: bool
    gate: str | None = None
    action: str | None = None   # "escalate" | "abort" | "wait"
    detail: str = ""
    info: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {
            "allow": self.allow, "gate": self.gate, "action": self.action,
            "detail": self.detail, "info": self.info,
        }


class Ledger:
    def __init__(self, path: str | Path, state: dict):
        self.path = Path(path)
        self.s = state

    # ------- vòng đời file state -------
    @classmethod
    def open(cls, path: str | Path, cfg: Config) -> "Ledger":
        p = Path(path)
        if p.exists():
            return cls(p, json.loads(p.read_text(encoding="utf-8")))
        return cls.init(p, cfg)

    @classmethod
    def init(cls, path: str | Path, cfg: Config) -> "Ledger":
        state = {
            "limits": {
                "max_attempts": cfg.max_attempts, "no_progress": cfg.no_progress,
                "char_budget": cfg.char_budget, "warn_ratio": cfg.warn_ratio,
                "max_parallel": cfg.max_parallel, "max_subtasks": cfg.max_subtasks,
                "max_consec_errors": cfg.max_consec_errors, "on_limit": cfg.on_limit,
            },
            "char_used": 0, "subtasks_started": 0, "consec_errors": 0,
            "active": [], "attempts": {}, "last_sig": {}, "repeat": {}, "stalled": {},
        }
        led = cls(path, state)
        led.save()
        return led

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=str(self.path.parent), suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(self.s, fh, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)

    @property
    def lim(self) -> dict:
        return self.s["limits"]

    def _on_limit(self) -> str:
        return self.lim.get("on_limit", "escalate")

    # ------- GATE trước khi giao việc -------
    def before_dispatch(self, cid: str) -> Decision:
        L = self.lim
        is_new = cid not in self.s["attempts"]

        if self.s["stalled"].get(cid):
            return Decision(False, "no_progress", self._on_limit(),
                            f"subtask {cid} không tiến triển (diff/lỗi lặp lại)")
        if L["max_consec_errors"] and self.s["consec_errors"] >= L["max_consec_errors"]:
            return Decision(False, "backend_errors", self._on_limit(),
                            f"{self.s['consec_errors']} lỗi backend liên tiếp (xem routing.md §5)")
        if L["char_budget"] and self.s["char_used"] >= L["char_budget"]:
            return Decision(False, "char_budget", self._on_limit(),
                            f"đã dùng {self.s['char_used']}/{L['char_budget']} ký tự")
        if is_new and L["max_subtasks"] and self.s["subtasks_started"] >= L["max_subtasks"]:
            return Decision(False, "max_subtasks", self._on_limit(),
                            f"đã mở {self.s['subtasks_started']} subtask (trần {L['max_subtasks']})")
        if L["max_parallel"] and len(self.s["active"]) >= L["max_parallel"]:
            return Decision(False, "max_parallel", "wait",
                            f"{len(self.s['active'])} worker đang chạy (trần {L['max_parallel']})")
        attempts = self.s["attempts"].get(cid, 0)
        if L["max_attempts"] and attempts >= L["max_attempts"]:
            return Decision(False, "max_attempts", self._on_limit(),
                            f"subtask {cid} đã thử {attempts} lần (trần {L['max_attempts']})")

        # cho phép → cập nhật trạng thái
        self.s["attempts"][cid] = attempts + 1
        if is_new:
            self.s["subtasks_started"] += 1
        if cid not in self.s["active"]:
            self.s["active"].append(cid)
        self.save()
        return Decision(True, info={"attempt": self.s["attempts"][cid]})

    # ------- cập nhật sau khi có kết quả -------
    def after_result(self, cid: str, bundle: dict) -> Decision:
        L = self.lim
        if cid in self.s["active"]:
            self.s["active"].remove(cid)

        diff = bundle.get("diff") or ""
        summary = bundle.get("summary") or ""
        ttail = ((bundle.get("tests") or {}).get("output_tail")) or ""
        used = len(diff) + len(summary) + len(ttail)
        self.s["char_used"] += used

        status = bundle.get("status")
        self.s["consec_errors"] = self.s["consec_errors"] + 1 if status == "error" else 0

        # G1b — no-progress: cùng chữ ký (diff + status + exit test) lặp lại
        tec = str((bundle.get("tests") or {}).get("exit_code"))
        sig = hashlib.sha1(f"{diff}|{status}|{tec}".encode("utf-8")).hexdigest()
        if self.s["last_sig"].get(cid) == sig:
            self.s["repeat"][cid] = self.s["repeat"].get(cid, 1) + 1
        else:
            self.s["repeat"][cid] = 1
        self.s["last_sig"][cid] = sig
        stalled = self.s["repeat"][cid] >= L["no_progress"]
        self.s["stalled"][cid] = stalled

        budget = L["char_budget"]
        over = bool(budget and self.s["char_used"] >= budget)
        warn = bool(budget and self.s["char_used"] >= budget * L["warn_ratio"])
        self.save()
        return Decision(
            True, info={
                "char_used": self.s["char_used"], "char_budget": budget,
                "char_added": used, "over_budget": over, "warn_budget": warn,
                "no_progress": stalled, "consec_errors": self.s["consec_errors"],
            },
        )

    def status(self) -> dict:
        return self.s
