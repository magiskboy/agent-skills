"""runner.py — chạy một subtask: ghép contract + gate + worktree + backend.

Luồng: G11 (acceptance) → G1/G3/G5/G9 (ledger, nếu có --state) → worktree →
backend (G4 timeout) → thu diff → G6 scope → G10 secret → chạy test → ráp
result-bundle → G2 cap → cập nhật ledger. In ra một JSON result-bundle.
"""
from __future__ import annotations

import subprocess
import time

from . import gates
from .backends import Backend, get_backend
from .config import Config
from .contract import Contract
from .ledger import Ledger
from .worktree import Worktree, is_git_repo


def _emit(bundle: dict) -> dict:
    import json
    print(json.dumps(bundle, ensure_ascii=False))
    return bundle


def _base_bundle(backend: str, cid: str, **kw) -> dict:
    b = {
        "backend": backend, "contract_id": cid, "status": "ok",
        "worktree": None, "branch": None, "base": None,
        "diff": "", "files_changed": [], "summary": "",
        "tests": {"ran": False, "cmd": None, "passed": None, "exit_code": None, "output_tail": None},
        "worker_exit_code": None, "duration_ms": 0, "gate": None, "flags": {}, "error": None,
    }
    b.update(kw)
    return b


def run_worker(ns) -> dict:
    cfg = Config.from_env()
    backend: Backend = get_backend(ns.backend)
    contract = Contract.load(ns.contract)
    cid = contract.id

    if not backend.available():
        return _emit(_base_bundle(backend.name, cid, status="error",
                                  error=f"backend '{backend.name}' chưa sẵn sàng (routing.md §5)"))

    # G11 — phải có tiêu chí kiểm được
    if not contract.read_only and not contract.has_runnable_acceptance():
        return _emit(_base_bundle(backend.name, cid, status="rejected", gate="acceptance",
                                  error="task-contract thiếu acceptance/test_cmd chạy được (gate G11)"))

    if not is_git_repo(ns.cwd):
        return _emit(_base_bundle(backend.name, cid, status="error",
                                  error=f"--cwd không phải git repo: {ns.cwd}"))

    # G1/G3/G5/G9 — gate có trạng thái (nếu dùng --state)
    ledger = Ledger.open(ns.state, cfg) if ns.state else None
    if ledger:
        dec = ledger.before_dispatch(cid)
        if not dec.allow:
            return _emit(_base_bundle(backend.name, cid, status="gate_blocked",
                                      gate=dec.gate, error=dec.detail,
                                      flags={"action": dec.action, **dec.info}))

    wt = Worktree.create(ns.cwd, ns.worktree or cid)
    t0 = time.time()
    rr = backend.run(contract.build_prompt(), ns.model or "", wt.path, cfg.timeout)
    duration_ms = int((time.time() - t0) * 1000)

    wt.stage()
    diff = wt.diff()
    files = wt.files_changed()

    # G10 — che secret trong diff
    diff, n_secret = gates.scan_and_redact_secrets(diff)

    # G6 — phạm vi file (chỉ với subtask có sửa)
    offending: list[str] = []
    if not contract.read_only:
        offending = gates.scope_violations(files, contract.allowed_paths, contract.forbidden_paths)

    # chạy test_cmd để điền trường tests
    tests = {"ran": False, "cmd": None, "passed": None, "exit_code": None, "output_tail": None}
    if contract.test_cmd and not contract.read_only:
        tp = subprocess.run(["bash", "-lc", contract.test_cmd], cwd=wt.path,
                            capture_output=True, text=True)
        tests = {
            "ran": True, "cmd": contract.test_cmd,
            "passed": tp.returncode == 0, "exit_code": tp.returncode,
            "output_tail": gates.tail(tp.stdout + tp.stderr, cfg.max_tail_lines),
        }

    # commit để branch giữ thay đổi (orchestrator merge sau)
    if not contract.read_only and files:
        wt.commit(f"orc({cid}): worker {backend.name}")

    summary = backend.summary(rr.raw) or "(không trích được tóm tắt; xem diff)"

    # G2 — cắt cho khỏi phình context
    cap = gates.cap_bundle(diff, summary, files, cfg)
    flags = dict(cap.flags)
    if n_secret:
        flags["secrets_redacted"] = n_secret

    # xác định status (ưu tiên lỗi cứng)
    if rr.timed_out:
        status, error = "timeout", f"vượt timeout {cfg.timeout}s"
    elif rr.returncode != 0:
        status, error = "error", f"backend thoát mã {rr.returncode}: {rr.stderr_tail}"
    elif offending:
        status, error = "scope_violation", "file ngoài phạm vi: " + ", ".join(offending[:10])
    elif cap.oversize:
        status, error = "oversize", f"diff {cap.flags.get('diff_original_chars')} ký tự > trần {cfg.max_diff_chars} — hãy re-scope"
    elif tests["ran"] and not tests["passed"]:
        status, error = "failed", None
    else:
        status, error = "ok", None

    bundle = _base_bundle(
        backend.name, cid, status=status, worktree=wt.path, branch=wt.branch, base=wt.base,
        diff=cap.diff, files_changed=cap.files, summary=cap.summary, tests=tests,
        worker_exit_code=rr.returncode, duration_ms=duration_ms, flags=flags, error=error,
    )

    if ledger:
        info = ledger.after_result(cid, bundle).info
        bundle["flags"].update({k: info[k] for k in ("over_budget", "warn_budget", "no_progress") if k in info})
        bundle["budget"] = {"char_used": info.get("char_used"), "char_budget": info.get("char_budget")}

    if ns.cleanup:
        wt.remove()

    return _emit(bundle)
