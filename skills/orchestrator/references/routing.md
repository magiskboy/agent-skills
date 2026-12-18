# routing.md — chọn worker/model theo rủi ro & cổng con người

## 1. Chọn backend worker

| Backend | Khi nào ưu tiên | Ghi chú |
|---|---|---|
| **OpenCode** (`opencode.sh`) | mặc định; cần đa nhà cung cấp, nhiều session, điều phối lập trình được | `opencode run --format json`; provider-agnostic |
| **Cursor CLI** (`cursor.sh`) | đã quen hệ sinh thái Cursor, hoặc OpenCode không có | `cursor-agent -p --output-format json --force`; admin team có thể TẮT headless |

Cả hai cùng giao diện adapter → đổi qua lại không sửa logic. Có thể chạy backend
khác nhau cho các subtask khác nhau trong cùng một kế hoạch.

## 2. Chọn model theo loại việc (đẩy xuống rẻ nhất *đủ dùng*)

Nguyên tắc: **worker luôn là model rẻ**; model mạnh chỉ dành cho orchestrator.
Chọn tier rẻ nhất mà vẫn qua được acceptance; nâng tier chỉ khi B6 cho thấy model
quá yếu.

| Loại subtask | Tier worker gợi ý |
|---|---|
| Truy hồi/đọc (engage, grep, tóm tắt) | rẻ nhất (vd `anthropic/claude-haiku-5-5`, model flash/mini, hoặc local) |
| Sửa cơ học rõ ràng (rename, boilerplate, theo mẫu) | rẻ |
| Logic vừa, có test rõ | trung bình |
| Logic khó/nhập nhằng | trung bình-cao **nhưng** cân nhắc: nếu phải dùng model mạnh làm worker thì có thể orchestrator tự làm rẻ hơn |

> Định dạng model: OpenCode `provider/model#variant` (vd
> `anthropic/claude-haiku-5-5`); Cursor theo `--list-models`. Đặt id cụ thể qua
> `--model` khi gọi adapter.

## 3. Rủi ro → độ nghiêm ngặt & cổng con người

Gán `risk` cho mỗi `task-contract`.

| Mức | Ví dụ | Verify (B5) | Con người |
|---|---|---|---|
| **low** | sửa nội bộ, refactor có test phủ, thêm test, docs | orchestrator tự chốt | báo cáo ở hoàn tất |
| **high** | bảo mật/xác thực, tiền/thanh toán, migration dữ liệu, đổi public API, xóa dữ liệu, hạ tầng/CI | ngưỡng cao, đọc diff kỹ, có thể thêm acceptance | **BẮT BUỘC** con người review trước khi coi là xong |

Quyết định đã chốt của dự án: **con người chỉ gác cổng ở B1 (nạp thông tin) và
bước hoàn tất (review cuối)** — không chen vào B3/B5. Với high-risk, "review
cuối" là bắt buộc, không bỏ qua.

## 4. Scale số worker theo độ phức tạp

| Độ phức tạp | Số worker | Tool-calls/worker (gợi ý) |
|---|---|---|
| Tìm/sửa đơn giản | 1 | ít |
| So sánh/đối chiếu, vài nhánh song song | 2–4 | vừa |
| Nhiệm vụ lớn, nhiều phần độc lập | >5 (thận trọng) | theo nhu cầu |

Over-scale = đốt token vô ích. Khi nghi ngờ, ít worker hơn.

## 5. Điều kiện & xác thực backend (đọc khi gặp `status: error`)

- **OpenCode:** cần `opencode` trong PATH và cấu hình provider/API key cho model
  worker. Kiểm: `opencode run --model <id> --format json "ping"`.
- **Cursor:** cần `cursor-agent` trong PATH; xác thực bằng `CURSOR_API_KEY` (env)
  hoặc `--api-key`. Headless có thể bị **admin team tắt** → khi đó dùng OpenCode.
- **Chung:** cần `python3` và `git`. Worker làm trong git worktree nên `--cwd`
  phải là một git repo hợp lệ.

## 6. An toàn (bất biến)

- Worker **không** chạm ngoài `allowed_paths`; luôn trong **worktree/branch riêng**.
- **Không auto-merge, không push** — orchestrator review `diff` rồi merge thủ công.
- Không đưa secret vào prompt/contract; `worker.py` che secret trong diff (gate
  G10) — xem [`gates.md`](gates.md).
- Thao tác khó đảo (xóa, migration, đổi hạ tầng) → high-risk → cổng con người.
