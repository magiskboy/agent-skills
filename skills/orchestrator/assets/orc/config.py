"""config.py — ngưỡng của các gate, đọc từ biến môi trường.

Mọi giới hạn đều cưỡng chế bằng code (không phải chỉ thị trong prompt). Chỉnh
qua env ORC_* mà không sửa code. Xem references/gates.md để biết ý nghĩa.
"""
from __future__ import annotations

import os
from dataclasses import dataclass


def _int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, "").strip() or default)
    except ValueError:
        return default


@dataclass(frozen=True)
class Config:
    # --- vòng lặp & kết thúc ---
    max_attempts: int = 3          # G1  số lần do-verify tối đa cho một subtask
    no_progress: int = 2           # G1b số vòng diff/lỗi giống hệt liên tiếp thì dừng
    # --- context & chi phí (tính theo KÝ TỰ, ước lượng) ---
    max_diff_chars: int = 200_000  # G2  diff vượt ngưỡng -> status "oversize" + cắt
    max_summary_chars: int = 4_000 # G2  cắt summary
    max_tail_lines: int = 60       # G2  cắt output_tail của test
    max_files: int = 50            # G2  số file thay đổi tối đa trong một subtask
    char_budget: int = 0           # G3  tổng ký tự result-bundle cho cả task (0 = vô hạn)
    warn_ratio: float = 0.8        # G3  cảnh báo khi dùng tới 80% ngân sách
    timeout: int = 600             # G4  giây cho một lần chạy worker
    # --- fan-out & đồng thời ---
    max_parallel: int = 4          # G5a worker chạy song song tối đa
    max_subtasks: int = 20         # G5b số subtask tối đa cho cả task
    # --- lỗi backend ---
    max_consec_errors: int = 2     # G9  số lần status=error liên tiếp trước khi dừng
    # --- hành vi khi chạm gard có trạng thái ---
    on_limit: str = "escalate"     # "escalate" (báo người) | "abort" (bỏ subtask)

    @classmethod
    def from_env(cls) -> "Config":
        on = os.environ.get("ORC_ON_LIMIT", "escalate").strip().lower()
        if on not in ("escalate", "abort"):
            on = "escalate"
        try:
            warn = float(os.environ.get("ORC_WARN_RATIO", "").strip() or 0.8)
        except ValueError:
            warn = 0.8
        return cls(
            max_attempts=_int("ORC_MAX_ATTEMPTS", 3),
            no_progress=_int("ORC_NO_PROGRESS", 2),
            max_diff_chars=_int("ORC_MAX_DIFF_CHARS", 200_000),
            max_summary_chars=_int("ORC_MAX_SUMMARY_CHARS", 4_000),
            max_tail_lines=_int("ORC_MAX_TAIL_LINES", 60),
            max_files=_int("ORC_MAX_FILES", 50),
            char_budget=_int("ORC_CHAR_BUDGET", 0),
            warn_ratio=warn,
            timeout=_int("ORC_TIMEOUT", 600),
            max_parallel=_int("ORC_MAX_PARALLEL", 4),
            max_subtasks=_int("ORC_MAX_SUBTASKS", 20),
            max_consec_errors=_int("ORC_MAX_CONSEC_ERRORS", 2),
            on_limit=on,
        )
