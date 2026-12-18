#!/usr/bin/env python3
"""worker.py — chạy MỘT subtask qua worker giá rẻ, in result-bundle JSON.

Backend-agnostic: --backend opencode | cursor (cùng output). Gate deterministic
luôn áp dụng; gate có trạng thái (G1/G3/G5/G9) chỉ áp dụng khi truyền --state.

Ví dụ:
  python3 worker.py --backend opencode --contract c.json --cwd "$PWD" \
      --model anthropic/claude-haiku-5-5 --state .orc/state.json

Output & ngưỡng gate: references/contract.md, references/gates.md.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from orc.runner import run_worker  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Chạy một subtask qua worker giá rẻ.")
    ap.add_argument("--backend", required=True, choices=["opencode", "cursor"])
    ap.add_argument("--contract", required=True, help="đường dẫn task-contract JSON")
    ap.add_argument("--cwd", required=True, help="repo git gốc")
    ap.add_argument("--model", default="", help="id model worker (vd anthropic/claude-haiku-5-5)")
    ap.add_argument("--worktree", default="", help="tên gợi ý cho branch/worktree")
    ap.add_argument("--state", default="", help="file ledger để bật gate có trạng thái")
    ap.add_argument("--cleanup", action="store_true", help="xóa worktree sau khi xong")
    ns = ap.parse_args(argv)
    bundle = run_worker(ns)
    # mã thoát !=0 cho các trạng thái không ok để script gọi dễ nhận biết
    return 0 if bundle.get("status") == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
