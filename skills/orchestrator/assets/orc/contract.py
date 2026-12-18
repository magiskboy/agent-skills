"""contract.py — đọc task-contract và dựng prompt gửi worker.

Đặc tả task-contract: references/contract.md. Prompt gồm goal, context,
allowed/forbidden paths, constraints, GUIDANCE (cách tiến hành — references/
guide.md) và acceptance.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Contract:
    raw: dict
    path: Path

    @classmethod
    def load(cls, path: str | Path) -> "Contract":
        p = Path(path)
        data = json.loads(p.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("task-contract phải là một object JSON")
        return cls(raw=data, path=p)

    # ------- trường tiện dụng -------
    @property
    def id(self) -> str:
        return str(self.raw.get("id") or "subtask")

    @property
    def read_only(self) -> bool:
        return bool(self.raw.get("read_only", False))

    @property
    def test_cmd(self) -> str:
        return str(self.raw.get("test_cmd") or "").strip()

    @property
    def risk(self) -> str:
        return str(self.raw.get("risk") or "low")

    @property
    def allowed_paths(self) -> list[str]:
        return [str(x) for x in self.raw.get("allowed_paths", [])]

    @property
    def forbidden_paths(self) -> list[str]:
        return [str(x) for x in self.raw.get("forbidden_paths", [])]

    @property
    def acceptance_cmds(self) -> list[str]:
        out = []
        for item in self.raw.get("acceptance", []):
            if isinstance(item, dict) and item.get("cmd"):
                out.append(str(item["cmd"]))
        return out

    def has_runnable_acceptance(self) -> bool:
        """G11 — có ít nhất một lệnh kiểm được (acceptance.cmd hoặc test_cmd)."""
        return bool(self.acceptance_cmds or self.test_cmd)

    # ------- dựng prompt -------
    def _guidance_block(self) -> str:
        g = self.raw.get("guidance")
        if not isinstance(g, dict):
            return ""
        lines: list[str] = ["[GUIDANCE — cách tiến hành (bám theo, trừ khi có lý do rõ)]"]

        def bullets(key: str, label: str) -> None:
            items = g.get(key)
            if isinstance(items, list) and items:
                lines.append(f"{label}:")
                lines.extend([f"  - {x}" for x in items])

        if g.get("approach"):
            lines.append(f"Approach: {g['approach']}")
        bullets("steps", "Các bước")
        bullets("hints", "Gợi ý")
        bullets("pitfalls", "Tránh")
        if g.get("examples"):
            lines.append("Ví dụ/skeleton:")
            lines.append(str(g["examples"]))
        bullets("checkpoints", "Checkpoint")
        return "\n".join(lines)

    def build_prompt(self) -> str:
        r = self.raw
        goal = r.get("goal", "")
        ctx = r.get("context_digest") or "(không có)"
        dod = r.get("definition_of_done") or "(hoàn thành goal và acceptance)"

        if self.read_only:
            return (
                "Bạn là WORKER chỉ-đọc. KHÔNG sửa bất kỳ file nào.\n"
                f"Nhiệm vụ: {goal}\n"
                f"Ngữ cảnh: {ctx}\n"
                f"Yêu cầu hoàn thành: {dod}\n"
                "Kết thúc bằng digest ngắn (đường dẫn + trích đoạn khóa + kết luận)."
            )

        def block(items: list[str]) -> str:
            return "\n".join(f"- {x}" for x in items) if items else "(không có)"

        guidance = self._guidance_block()
        acc = "\n".join(
            f"- {i.get('cmd')}  (phải {i.get('must', 'pass')})"
            for i in r.get("acceptance", []) if isinstance(i, dict) and i.get("cmd")
        ) or "(không có lệnh cụ thể — bám definition of done)"

        return "\n".join(
            [
                "Bạn là WORKER. Hoàn thành đúng subtask sau trong repo hiện tại.",
                "", "[GOAL]", goal,
                "", "[CONTEXT]", ctx,
                "", "[ALLOWED PATHS] chỉ được sửa file khớp các mẫu:",
                block(self.allowed_paths) if self.allowed_paths else "(không giới hạn — nhưng hãy tối thiểu)",
                "", "[FORBIDDEN PATHS] tuyệt đối KHÔNG sửa:", block(self.forbidden_paths),
                "", "[CONSTRAINTS]", block([str(x) for x in r.get("constraints", [])]),
            ]
            + ([guidance, ""] if guidance else [""])
            + [
                "[ACCEPTANCE] code phải làm các lệnh sau PASS:", acc,
                "", "[DEFINITION OF DONE]", dod,
                "",
                "QUY TẮC:",
                "- Chỉ sửa trong allowed paths; không đụng forbidden paths.",
                "- Tự chạy các lệnh acceptance và tự sửa đến khi pass.",
                "- KHÔNG commit, KHÔNG push, KHÔNG đổi branch (môi trường đã cô lập sẵn).",
                "- Kết thúc bằng một tóm tắt ngắn: đã thay đổi gì và vì sao.",
            ]
        )
