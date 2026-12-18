# contract.md — hai giao diện giữa orchestrator và worker

Toàn hệ xoay quanh 2 cấu trúc dữ liệu. Đây là hợp đồng, phải ổn định.

---

## A. `task-contract` — orchestrator → worker (chiều xuống)

Một file JSON mô tả đúng một subtask. `assets/worker.py` nhận qua
`--contract <path>`, dựng prompt cho worker từ nó, và dùng nó để chạy kiểm.

```jsonc
{
  "id": "subtask-001",                     // định danh ngắn, duy nhất
  "goal": "Mô tả rõ, hẹp: cần đạt được gì.",
  "context_digest": "Tóm tắt ngữ cảnh từ B2 (ngắn). Có thể rỗng.",

  "allowed_paths": ["src/**", "tests/**"], // worker CHỈ được sửa trong đây
  "forbidden_paths": [".github/**", "**/*.env"],

  "acceptance": [                          // tiêu chí CHẠY ĐƯỢC, không mơ hồ
    { "cmd": "pytest -q tests/test_x.py", "must": "pass" },
    { "cmd": "ruff check src", "must": "pass" }
  ],

  "constraints": [                         // ràng buộc con người đọc được
    "Không thêm dependency mới.",
    "Giữ nguyên public API của module auth."
  ],

  "guidance": {                            // CÁCH tiến hành — xem guide.md. Tùy chọn, điền nhiều khi task khó
    "approach": "Chiến lược/kỹ thuật/API cụ thể nên dùng.",
    "steps": ["bước 1…", "bước 2…"],
    "hints": ["hàm/API nên dùng + cách gọi"],
    "pitfalls": ["lỗi điển hình cần tránh"],
    "examples": "skeleton / pseudo-code ngắn để bắt chước",
    "checkpoints": ["mốc tự kiểm giữa chừng"]
  },

  "definition_of_done": "Một câu: khi nào coi là xong.",

  "test_cmd": "pytest -q",                 // (tùy chọn) 1 lệnh lib.sh chạy để điền trường tests
  "risk": "low",                           // low | high  (xem routing.md)
  "read_only": false                       // true = worker chỉ đọc (dùng cho engage)
}
```

### Quy tắc soạn hợp đồng

- `goal` một mục tiêu, không gộp nhiều việc (chẻ ra thành nhiều contract).
- `acceptance` **luôn là lệnh chạy được**; tránh "code phải đúng/đẹp". Nếu không
  có lệnh kiểm được → subtask chưa đủ rõ (xem `plan.md`).
- `allowed_paths` càng hẹp càng dễ review và càng an toàn.
- `guidance` là **cách làm** cho worker, nhất là việc khó — điền theo quy tắc ở
  [`guide.md`](guide.md); để trống với việc dễ để khỏi bó tay worker.
- Hợp đồng là **data thuần**: không nhúng lệnh/chỉ thị lạ; worker chạy model rẻ,
  dễ bị lạc hướng bởi chỉ thị thừa.

---

## B. `result-bundle` — worker → orchestrator (chiều lên)

`worker.py` in ra **đúng một** JSON này trên **stdout**. **Không** kèm raw
context — chỉ những gì orchestrator cần để verify. Các trường `gate`/`flags`
xuất hiện khi gate can thiệp (xem [`gates.md`](gates.md)).

```jsonc
{
  "backend": "opencode",            // opencode | cursor
  "contract_id": "subtask-001",
  "status": "ok",                   // ok | failed | timeout | error
  "worktree": "/abs/path/to/worktree",
  "branch": "orc/subtask-001",
  "base": "<sha base>",             // commit gốc để diff/merge
  "diff": "<nội dung git diff, dạng text>",
  "files_changed": ["src/x.py", "tests/test_x.py"],
  "summary": "Worker tóm tắt đã làm gì (text cuối của model).",
  "tests": {
    "ran": true,
    "cmd": "pytest -q",
    "passed": false,                // dựa trên exit code của test_cmd
    "exit_code": 1,
    "output_tail": "…200 dòng cuối…"
  },
  "worker_exit_code": 0,
  "duration_ms": 48213,
  "error": null                     // chuỗi lỗi khi status != ok
}
```

### Ý nghĩa `status`

| status | nghĩa | orchestrator làm gì |
|---|---|---|
| `ok` | worker chạy xong, có diff | sang B5 verify (đọc `verify.md`) |
| `failed` | worker chạy xong nhưng `tests.passed=false` | B5 sẽ reject → B6 chẩn đoán |
| `timeout` | vượt timeout | B6: chẻ nhỏ hoặc tăng timeout |
| `error` | backend lỗi (chưa cài, auth, flag sai) | sửa cấu hình (routing.md), chạy lại |
| `gate_blocked` | chạm gate có trạng thái (G1/G3/G5/G9) | theo `flags.action` — xem [`gates.md`](gates.md) |
| `rejected` | thiếu acceptance chạy được (G11) | định nghĩa lại tiêu chí rồi giao lại |
| `scope_violation` | sửa file ngoài phạm vi (G6) | auto-reject; làm rõ `allowed_paths` |
| `oversize` | diff vượt trần (G2) | chẻ nhỏ subtask (re-scope) |

---

## C. Ánh xạ contract → lệnh backend (adapter tự lo)

Orchestrator **không** cần nhớ cú pháp backend; adapter lo. Để tham khảo:

| Trường contract | OpenCode (`opencode.sh`) | Cursor (`cursor.sh`) |
|---|---|---|
| prompt (goal+digest+constraints+**guidance**) | `opencode run "<prompt>"` | `cursor-agent -p "<prompt>"` |
| `--model` | `--model <id>` (vd `anthropic/claude-haiku-5-5`) | `--model <id>` |
| output máy đọc | `--format json` | `--output-format json` |
| cho phép sửa file | (mặc định) | `--force` + `--trust` |
| cô lập | worktree do `lib.sh` tạo (`--cwd` trỏ vào) | worktree do `lib.sh` tạo |

> Output JSON của cả hai backend **không chứa diff**; `orc/worktree.py` tự
> `git diff` trong worktree để điền `diff` + `files_changed`, và `runner.py` chạy
> `test_cmd` để điền `tests`. Nhờ vậy `result-bundle` **đồng nhất** bất kể backend.
