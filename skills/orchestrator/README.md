# Orchestrator — điều phối multi-agent tối ưu chi phí

> Model **mạnh** (Claude Opus/Sonnet) lập kế hoạch · điều phối · hướng dẫn · kiểm
> chứng. Model **rẻ** (worker chạy qua OpenCode / Cursor CLI) gánh phần truy hồi
> ngữ cảnh và thực thi code. Mục tiêu: dồn token đắt vào vài điểm ra-quyết-định,
> đẩy phần "cày" xuống model rẻ, giữ chất lượng nhờ một **cổng kiểm chứng** do
> model mạnh gác.

Tài liệu này mô tả kiến trúc cho người đọc. File vận hành cho agent là
[`SKILL.md`](SKILL.md) (index) và các file trong [`references/`](references/).

---

## 1. Bối cảnh

Hệ multi-agent tiêu tốn token nhanh hơn chat đơn luồng nhiều lần, và phần lớn
chi phí đến từ tổng lượng token xử lý. Kiến trúc này chỉ hiệu quả về chi phí khi
thỏa đồng thời hai điều kiện:

1. Phần lớn token chạy trên **model rẻ** (worker), và
2. Có một bước **kiểm chứng** đủ mạnh để chất lượng không bị kéo xuống theo model rẻ.

Nền tảng là pattern **Orchestrator–Worker** (một tác tử dẫn dắt điều phối nhiều
tác tử con): tác tử mạnh phân rã mục tiêu thành subtask và giao cho các tác tử rẻ
thực thi, sau đó nghiệm thu kết quả.

---

## 2. Nguyên tắc thiết kế

| # | Nguyên tắc |
|---|-----------|
| 1 | Kiểm chứng mức cao (B5) do **orchestrator** đảm nhiệm. Có thể tách thành critic riêng về sau mà không đổi giao diện. |
| 2 | **Con người tham gia ở hai đầu**: cung cấp đủ thông tin ở B1, và review cuối ở bước hoàn tất. |
| 3 | Worker là **tiến trình ngoài** (OpenCode / Cursor CLI gọi qua Bash), khác với tác tử con nội bộ của Claude Code. |
| 4 | Kiểm chứng **nhiều tầng**: Lớp 0 (tools, chi phí ~0) và Lớp 1 (worker tự sửa) chạy trong worker; Lớp 3 (orchestrator) là cổng cuối. |
| 5 | Worker luôn làm trong **git worktree** cô lập trên branch riêng; orchestrator review `diff` rồi mới tích hợp. Không auto-merge. |
| 6 | Hai adapter (`opencode.sh`, `cursor.sh`) dùng **chung một giao diện** vào/ra, nên đổi backend không phải sửa logic điều phối. |
| 7 | Với workload khó, orchestrator kèm **`guidance`** (cách tiến hành) trong task-contract để hướng dẫn worker — tận dụng thế mạnh suy luận của model mạnh. |
| 8 | Các **gate cứng** (vòng lặp hữu hạn, ngân sách ký tự, phạm vi file, song song) do code cưỡng chế, không phải chỉ thị trong prompt — xem [`references/gates.md`](references/gates.md). |

---

## 3. Vòng đời một nhiệm vụ (6 công đoạn)

```mermaid
flowchart TD
    B1["1 · Xác định nhiệm vụ<br/><i>Con người giao · Orchestrator làm rõ</i>"]
    B2["2 · Engage ngữ cảnh<br/><i>Worker truy hồi · Tools (RAG/code/web)</i>"]
    B3["3 · Kế hoạch &amp; phân rã<br/><i>Orchestrator: mục tiêu, subtask</i>"]
    B4["4 · Thực thi + kiểm 0–1<br/><i>Worker chạy · Tools lint/build/test</i>"]
    B5{"5 · Kiểm chứng mức cao<br/><i>Orchestrator đối chiếu mục tiêu</i>"}
    B6["6 · Chẩn đoán lỗi<br/><i>Orchestrator: vấn đề + giải pháp</i>"]
    DONE["Hoàn tất → con người review cuối"]

    B1 --> B2 --> B3 --> B4 --> B5
    B5 -- đạt --> DONE
    B5 -- không đạt --> B6
    B6 -- re-plan --> B3
```

Chi phí token tập trung ở orchestrator (B1/B3/B5/B6); phần thực thi (B2/B4) chạy
trên model rẻ.

---

## 4. Kim tự tháp kiểm chứng

Rẻ và dày ở đáy, đắt và thưa ở đỉnh. Mọi diff đều phải qua Lớp 0–1 trước khi tới
orchestrator.

```mermaid
flowchart TD
    L3["Lớp 3 — Orchestrator<br/><i>phán xét ý định + rủi ro, accept/reject</i>"]
    L2["Lớp 2 — Critic độc lập (tùy chọn)<br/><i>model trung bình review diff</i>"]
    L1["Lớp 1 — Worker tự sửa<br/><i>lặp đến khi Lớp 0 xanh</i>"]
    L0["Lớp 0 — Tools, chi phí ~0<br/><i>lint · build · unit test trong sandbox</i>"]

    L0 --> L1 --> L2 --> L3
```

- **Lớp 0** không cần model — chỉ chạy tool, cho ground-truth khách quan.
- **Lớp 1** worker tự lặp cho tới khi Lớp 0 xanh (rẻ).
- **Lớp 3** orchestrator chỉ xét những diff đã xanh, nên ít vòng và chất lượng cao.
- Khung test đến từ `task-contract` do orchestrator ra, không để worker vừa viết
  code vừa tự viết test rồi tự chấm.

---

## 5. Đường đi dữ liệu giữa các bên

```mermaid
flowchart TD
    H["Con người<br/><i>B1 + review cuối</i>"]
    O["Orchestrator (model mạnh)<br/><i>làm rõ · plan · verify · chẩn đoán</i>"]
    W["Worker (model rẻ)<br/><i>truy hồi B2 · thực thi B4</i>"]
    T["Tools (chi phí ~0)<br/><i>lint/build/test · RAG/code/web</i>"]

    H -- "mục tiêu + thông tin đủ (B1)" --> O
    O -- "báo cáo → review cuối" --> H
    O -- "task-contract + yêu cầu ngữ cảnh" --> W
    W -- "digest ngữ cảnh / result-bundle (diff+test)" --> O
    W -- "code" --> T
    T -- "pass / fail" --> W
    O -. "B6: chẩn đoán → re-plan" .-> O
```

Orchestrator là trung tâm: mọi trao đổi code/ngữ cảnh/diff không đi qua con người.

---

## 6. Hai giao diện cốt lõi

Toàn hệ xoay quanh hai cấu trúc dữ liệu (đặc tả đầy đủ trong
[`references/contract.md`](references/contract.md)):

**`task-contract`** (orchestrator → worker): `goal`, `allowed_paths`,
`acceptance` (tiêu chí dạng lệnh chạy được), `constraints`, `guidance` (cách
tiến hành cho worker ở việc khó), `definition_of_done`.

**`result-bundle`** (worker → orchestrator): `status`, `diff`, `files_changed`,
`summary`, `tests` — không kèm raw context, để giữ context orchestrator nhỏ.

---

## 7. Vai trò các bên

| Bước | Bên làm chính | Hỗ trợ | Nghiệm thu |
|---|---|---|---|
| 1. Xác định nhiệm vụ | Con người | Orchestrator làm rõ | Con người |
| 2. Engage ngữ cảnh | Worker rẻ | Tools (codegraph/RAG/web) | Orchestrator lọc |
| 3. Kế hoạch & phân rã | Orchestrator | — | Orchestrator |
| 4. Thực thi + kiểm 0–1 | Worker rẻ | Tools (lint/build/test) | Tools → worker tự sửa |
| 5. Kiểm chứng mức cao | Orchestrator | result-bundle từ B4 | Orchestrator |
| 6. Chẩn đoán lỗi | Orchestrator | summary lỗi | Orchestrator → B3 |
| Hoàn tất | — | báo cáo | Con người |

---

## 8. Cấu trúc thư mục

```
skills/orchestrator/
  README.md                      # (file này) kiến trúc cho người đọc
  SKILL.md                       # index + nguyên tắc chung + vai trò, cho agent
  references/
    engage.md                    # B2: thu thập ngữ cảnh → digest gọn
    plan.md                      # B3 + B6: lập plan, phân rã, re-plan
    guide.md                     # cách hướng dẫn worker làm việc khó (guidance)
    contract.md                  # task-contract ↓ + result-bundle ↑
    verify.md                    # B5: kiểm chứng cao cấp, accept/reject
    routing.md                   # chọn worker/model theo rủi ro; cổng con người
    gates.md                     # các gate cứng: vòng lặp, ngân sách, phạm vi…
  assets/                        # Python (stdlib)
    worker.py                    # entrypoint: chạy một subtask (--backend opencode|cursor)
    gatekeeper.py                # entrypoint: khởi tạo/xem ledger gate có trạng thái
    orc/                         # package: config, contract, worktree, backends, gates, ledger, runner
  examples/
    task-contract.example.json   # ví dụ hợp đồng + result-bundle
```

---

## 9. Yêu cầu

- `python3` (≥ 3.9, chỉ dùng thư viện chuẩn) và `git` trong PATH.
- Ít nhất một backend worker: `opencode`, hoặc `cursor-agent` (Cursor CLI) đã cài
  và xác thực. Chi tiết điều kiện và xác thực: [`references/routing.md`](references/routing.md).

---

## 10. Dùng nhanh

```bash
# (tùy chọn) khởi tạo ledger để bật gate có trạng thái cho cả task
python3 skills/orchestrator/assets/gatekeeper.py init --state .orc/state.json \
  --char-budget 500000 --max-subtasks 20

# Worker qua OpenCode, model rẻ, cô lập trong worktree, trả result-bundle JSON
python3 skills/orchestrator/assets/worker.py --backend opencode \
  --contract skills/orchestrator/examples/task-contract.example.json \
  --model "anthropic/claude-haiku-5-5" --cwd "$PWD" --state .orc/state.json

# Tương đương qua Cursor CLI
python3 skills/orchestrator/assets/worker.py --backend cursor \
  --contract ./contract.json --model "<model-id>" --cwd "$PWD"
```

Tham số `worker.py`: `--backend opencode|cursor`, `--contract <file>`,
`--cwd <repo>`, `--model <id>`, `--worktree <name>`, `--state <ledger.json>`
(bật gate có trạng thái), `--cleanup` (xóa worktree sau khi xong; mặc định giữ
để review). Ngưỡng gate chỉnh qua biến môi trường `ORC_*` —
xem [`references/gates.md`](references/gates.md).

---

## 11. Tham khảo

- [Anthropic — Multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- [Claude Agent SDK — Subagents](https://platform.claude.com/docs/en/agent-sdk/subagents)
- [OpenCode — CLI `run`](https://opencode.ai/docs/cli) · [SDK](https://opencode.ai/docs/sdk)
- [Cursor CLI — headless](https://cursor.com/docs/cli/headless) · [parameters](https://cursor.com/docs/cli/reference/parameters)
- [Aider — architect/editor mode](https://aider.chat/2024/09/26/architect.html)
