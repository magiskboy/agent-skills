"""orc — thư viện điều phối worker cho skill orchestrator.

Mỗi module một trách nhiệm:
  config   — ngưỡng gate (đọc từ env).
  contract — đọc task-contract, dựng prompt cho worker.
  worktree — git worktree cô lập, thu diff/files.
  backends — adapter OpenCode / Cursor (cùng interface).
  gates    — gate deterministic: size-cap, scope, secret, acceptance.
  ledger   — gate có trạng thái: attempts, ngân sách (ký tự), parallel, errors.
  runner   — ghép mọi thứ để chạy một subtask, in ra result-bundle.
"""

__version__ = "0.1.0"
