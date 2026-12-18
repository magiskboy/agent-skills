# engage.md — B2: thu thập & nén ngữ cảnh

Mục tiêu của B2: trước khi lập kế hoạch, gom đủ ngữ cảnh để `task-contract` chính
xác — nhưng **không** để ngữ cảnh thô tràn vào context của orchestrator.

## Nguyên tắc

1. **Xác định *cần gì* trước khi đi tìm.** Liệt kê câu hỏi cụ thể cần trả lời
   (ví dụ: "hàm `parseToken` nằm ở đâu, ai gọi nó, test nào phủ nó?"), đừng "đọc
   cả repo".
2. **Delegate việc cào cho worker rẻ / tools.** Truy hồi là việc rẻ, lặp lại —
   giao xuống. Orchestrator chỉ *đặt câu hỏi* và *lọc kết quả*.
3. **Trả về digest, không trả raw.** Kết quả engage phải là bản tóm tắt gọn
   (đường dẫn + trích đoạn + kết luận), đủ để plan. Raw file/log nằm lại ở worker.
4. **Một digest ≈ vài trăm token.** Nếu digest phình to, chia nhỏ câu hỏi hoặc
   loại bớt — context lớn = chi phí lớn ở mọi bước sau.

## Nguồn ngữ cảnh (tools, $0 hoặc rẻ)

| Loại | Dùng cho | Ví dụ công cụ |
|---|---|---|
| Mã nguồn | symbol, caller/callee, impact | codegraph, grep/ripgrep, `git log` |
| Tài liệu nội bộ | quy ước, ADR, README | đọc file, RAG nội bộ |
| Web / docs ngoài | API/lib bên thứ ba | web search, Context7 |
| Runtime | lỗi thực tế, log | test output, log hệ thống |

## Giao việc engage cho worker

Dùng chính adapter worker nhưng với `task-contract` kiểu *read-only* (không sửa
code), ví dụ `allowed_paths: []` và `acceptance` rỗng — worker chỉ đọc và trả
`summary` là digest. Hoặc orchestrator tự chạy tools nhẹ (grep/codegraph) nếu rẻ
hơn là spawn worker.

```jsonc
{
  "id": "engage-auth",
  "goal": "Tóm tắt luồng xác thực: entrypoint, nơi verify token, test liên quan.",
  "allowed_paths": [],            // read-only: worker không được sửa file
  "acceptance": [],               // không có tiêu chí chạy; đánh giá bằng digest
  "definition_of_done": "Digest < 300 từ: đường dẫn + trích đoạn khóa + kết luận."
}
```

## Checklist trước khi rời B2

- [ ] Mọi câu hỏi cần cho plan đã có câu trả lời (hoặc đánh dấu "chưa chắc").
- [ ] Digest đủ gọn, đã loại trùng lặp và phần không liên quan.
- [ ] Đã ghi nhận các **ẩn số / rủi ro** để plan tính tới.
- [ ] Nếu thiếu thông tin chỉ con người mới có → quay lại B1 hỏi người dùng.
