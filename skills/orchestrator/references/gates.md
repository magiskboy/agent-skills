# gates.md — các "gate" cứng đảm bảo an toàn

Gate là giới hạn **cưỡng chế bằng code**, không phải chỉ thị trong prompt. Có hai
nơi cưỡng chế:

- **Deterministic** — áp dụng ngay trong `assets/worker.py` mỗi lần chạy worker
  (G2, G4, G6, G10, G11). Luôn bật.
- **Có trạng thái** — giữ trong một file ledger JSON qua `assets/gatekeeper.py`
  + cờ `--state` của `worker.py` (G1, G1b, G3, G5, G9). Chỉ bật khi dùng `--state`.

Mọi ngưỡng chỉnh qua biến môi trường `ORC_*` (không sửa code).

## Bảng gate

| Gate | Mặc định (env) | Nơi cưỡng chế | Khi vượt |
|---|---|---|---|
| **G1 · max_attempts/subtask** | 3 (`ORC_MAX_ATTEMPTS`) | ledger | theo `ORC_ON_LIMIT` |
| **G1b · no-progress** | 2 vòng diff/lỗi giống hệt (`ORC_NO_PROGRESS`) | ledger | theo `ORC_ON_LIMIT` |
| **G2 · diff cap** | 200 000 ký tự (`ORC_MAX_DIFF_CHARS`) | worker.py | cắt + `status=oversize` → re-scope |
| **G2 · summary cap** | 4 000 ký tự (`ORC_MAX_SUMMARY_CHARS`) | worker.py | cắt + cờ |
| **G2 · tail cap** | 60 dòng (`ORC_MAX_TAIL_LINES`) | worker.py | cắt |
| **G2 · files cap** | 50 file (`ORC_MAX_FILES`) | worker.py | cắt danh sách + cờ |
| **G3 · char budget** (cả task) | 0 = vô hạn (`ORC_CHAR_BUDGET`) | ledger | cảnh báo ở `ORC_WARN_RATIO` (0.8), chặn ở 100% theo `ORC_ON_LIMIT` |
| **G4 · timeout/worker** | 600 s (`ORC_TIMEOUT`) | worker.py | `status=timeout` → B6 |
| **G5a · max_parallel** | 4 (`ORC_MAX_PARALLEL`) | ledger | `action=wait` (xếp hàng) |
| **G5b · max_subtasks/task** | 20 (`ORC_MAX_SUBTASKS`) | ledger | theo `ORC_ON_LIMIT` |
| **G5c · no recursive spawn** | depth 1 (bất biến) | thiết kế | worker không spawn worker |
| **G6 · scope** | — | worker.py | `status=scope_violation` (auto-reject) |
| **G9 · backend errors liên tiếp** | 2 (`ORC_MAX_CONSEC_ERRORS`) | ledger | theo `ORC_ON_LIMIT` |
| **G10 · secret** | — | worker.py | che trong diff + cờ `secrets_redacted` |
| **G11 · acceptance phải chạy được** | — | worker.py | `status=rejected` (không dispatch) |

> `ORC_CHAR_BUDGET` tính theo **số ký tự** của result-bundle quay về orchestrator
> (diff + summary + output_tail). Đây là ước lượng đơn giản thay cho đếm token;
> ~4 ký tự ≈ 1 token nếu cần quy đổi thô.

## `ORC_ON_LIMIT` — chạm gard có trạng thái thì làm gì

- `escalate` (mặc định): dừng và **báo con người** — khuyến nghị, vì có thể cần
  đổi cách tiếp cận. `worker.py` trả `status=gate_blocked`, `flags.action=escalate`.
- `abort`: bỏ subtask, orchestrator đi tiếp phần khác / tổng kết.

Gate `max_parallel` luôn trả `action=wait` (xếp hàng), không escalate/abort.

## Dùng gate có trạng thái

```bash
# 1) đầu task: khởi tạo ledger (một lần)
python3 assets/gatekeeper.py init --state .orc/state.json \
    --char-budget 500000 --max-subtasks 20 --max-parallel 4 --on-limit escalate

# 2) mỗi lần giao việc: truyền --state; worker.py tự kiểm gate trước/sau khi chạy
python3 assets/worker.py --backend opencode --contract c.json --cwd "$PWD" \
    --model anthropic/claude-haiku-5-5 --state .orc/state.json

#    nếu bị chặn, bundle có: {"status":"gate_blocked","gate":"max_attempts","flags":{"action":"escalate"}}

# 3) xem tiến độ ngân sách/số vòng bất cứ lúc nào
python3 assets/gatekeeper.py status --state .orc/state.json
```

## Trạng thái result-bundle do gate sinh ra

| status | gate | orchestrator làm gì |
|---|---|---|
| `gate_blocked` | G1/G1b/G3/G5/G9 | theo `flags.action`: escalate (hỏi người) / wait (xếp hàng) / abort |
| `rejected` | G11 | định nghĩa lại acceptance cho chạy được rồi giao lại |
| `scope_violation` | G6 | auto-reject; thu hẹp/làm rõ `allowed_paths`, giao lại |
| `oversize` | G2 | chẻ nhỏ subtask (re-scope) |
| `timeout` | G4 | tăng timeout hoặc chẻ nhỏ |
| `error` | G9 đếm | sửa cấu hình backend (routing.md §5); 2 lần liên tiếp → dừng |

## Nguyên tắc (theo cộng đồng)

- **Hard limit, không phải prompt.** Giới hạn do code giữ; model có thể quên,
  code thì không (LangGraph `recursion_limit`, CrewAI `max_iter`).
- **Phòng thủ nhiều lớp.** Đếm vòng (G1) + phát hiện lặp (G1b) + timeout (G4) +
  ngân sách (G3): mỗi lớp bắt một kiểu thất bại khác nhau.
- **Cảnh báo trước khi chạm trần** (G3 ở 80%) vì ngân sách phản ứng trễ.
- **Escalate cho người** khi hết vòng, thay vì lặp vô hạn.
