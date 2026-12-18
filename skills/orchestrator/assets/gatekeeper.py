#!/usr/bin/env python3
"""gatekeeper.py — khởi tạo / xem / reset file ledger của các gate có trạng thái.

Orchestrator gọi `init` một lần khi bắt đầu một task, rồi truyền cùng --state cho
mỗi lần chạy worker.py. `status` để xem tiến độ ngân sách/số vòng; `reset` để xóa.

Ví dụ:
  python3 gatekeeper.py init  --state .orc/state.json --char-budget 500000 --max-subtasks 20
  python3 gatekeeper.py status --state .orc/state.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from orc.config import Config          # noqa: E402
from orc.ledger import Ledger          # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Quản lý ledger gate có trạng thái.")
    ap.add_argument("command", choices=["init", "status", "reset"])
    ap.add_argument("--state", required=True, help="đường dẫn file ledger JSON")
    # override ngưỡng khi init (nếu bỏ qua -> lấy từ env / mặc định)
    ap.add_argument("--char-budget", type=int)
    ap.add_argument("--max-attempts", type=int)
    ap.add_argument("--max-parallel", type=int)
    ap.add_argument("--max-subtasks", type=int)
    ap.add_argument("--on-limit", choices=["escalate", "abort"])
    ns = ap.parse_args(argv)

    for env_name, val in (
        ("ORC_CHAR_BUDGET", ns.char_budget), ("ORC_MAX_ATTEMPTS", ns.max_attempts),
        ("ORC_MAX_PARALLEL", ns.max_parallel), ("ORC_MAX_SUBTASKS", ns.max_subtasks),
        ("ORC_ON_LIMIT", ns.on_limit),
    ):
        if val is not None:
            os.environ[env_name] = str(val)

    cfg = Config.from_env()

    if ns.command == "init":
        led = Ledger.init(ns.state, cfg)
        print(json.dumps({"ok": True, "state": ns.state, "limits": led.lim}, ensure_ascii=False, indent=2))
    elif ns.command == "status":
        p = Path(ns.state)
        if not p.exists():
            print(json.dumps({"ok": False, "error": "chưa có state; chạy init trước"}))
            return 1
        print(json.dumps(Ledger.open(ns.state, cfg).status(), ensure_ascii=False, indent=2))
    elif ns.command == "reset":
        Path(ns.state).unlink(missing_ok=True)
        print(json.dumps({"ok": True, "reset": ns.state}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
