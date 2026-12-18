---
description: Quy tắc dùng từ, giọng văn, câu và thuật ngữ cho nội dung tài liệu. Đọc ở bước rà câu chữ.
---

# Cách dùng từ & giọng văn

Mục tiêu: tài liệu **rõ ràng, nhất quán, dễ quét**. Dưới đây mỗi quy tắc kèm
ví dụ ❌ (không nên) / ✅ (nên).

## Câu & đoạn

- **Ngắn và chủ động.** Ưu tiên câu chủ động, một mệnh đề chính.
  - ❌ "Việc triển khai đã được thực hiện bởi nhóm vận hành."
  - ✅ "Nhóm vận hành đã triển khai."
- **Một ý một đoạn.** Mỗi `paragraph` một ý trọn vẹn. Dài quá 4–5 câu thì tách.
- **Bỏ chữ thừa.** Cắt "việc", "nhằm mục đích", "có thể nói rằng", "một cách".
  - ❌ "Nhằm mục đích cải thiện hiệu năng một cách đáng kể…"
  - ✅ "Để cải thiện hiệu năng…"
- **Đặt thông tin quan trọng lên đầu** câu và đầu đoạn.

## Từ ngữ

- **Nhất quán thuật ngữ.** Chọn một từ cho một khái niệm và dùng xuyên suốt
  (đừng lúc "người dùng", lúc "khách hàng", lúc "user" cho cùng một đối tượng).
- **Giữ thuật ngữ kỹ thuật phổ biến bằng tiếng Anh** khi tiếng Việt gượng:
  *deploy, commit, pull request, cache, event loop*. Đừng dịch nửa vời.
- **Giải thích từ viết tắt ở lần đầu**: "Thỏa thuận mức dịch vụ (SLA)", sau đó
  dùng "SLA".
- **Tránh biệt ngữ nội bộ** trong tài liệu gửi ra ngoài.

## Con số, ngày, đơn vị

- Viết **đơn vị kèm số**: "120 tỷ đồng", "12%", "3,5 giây". Nhất quán định dạng
  số (dấu phân cách, số chữ số thập phân) trong cả tài liệu.
- Ngày theo một định dạng cố định (khuyến nghị `YYYY-MM-DD` hoặc "18/12/2026").
- Số liệu luôn **đi kèm diễn giải**: con số đó nói lên điều gì.

## Tiêu đề (heading)

- **Cùng một dạng ngữ pháp** cho các heading cùng cấp: hoặc toàn danh từ
  ("Phương pháp", "Kết quả"), hoặc toàn mệnh lệnh ("Cài đặt", "Cấu hình") —
  không trộn.
- Ngắn, nói đúng nội dung mục. Không đánh số thủ công trong `text` (skill tự
  đánh số).
- Tránh heading rỗng nghĩa ("Giới thiệu chung chung", "Một số vấn đề").

## Danh sách (list)

- Dùng `list` khi các mục **ngang hàng**; dùng `ordered` khi **có thứ tự/bước**.
- Các mục song song về cấu trúc: cùng bắt đầu bằng động từ, hoặc cùng là cụm
  danh từ.
  - ❌ ["Cài đặt uv", "virtual environment", "bạn nên pin version"]
  - ✅ ["Cài đặt uv", "Tạo virtual environment", "Pin version dependency"]
- Danh sách lồng sâu khó đọc — cân nhắc tách heading con.

## Giọng văn theo tài liệu

- Báo cáo/biên bản: **khách quan**, không "tôi nghĩ".
- Hướng dẫn: **ngôi thứ hai, mệnh lệnh** ("Mở terminal và chạy…").
- Đề xuất/thư: **lịch sự, hướng hành động**, nêu rõ đề nghị.
- Thống nhất thì (quá khứ cho việc đã làm, hiện tại cho sự thật/kết luận).

## Trình bày nhấn mạnh

- `**đậm**` cho **thuật ngữ then chốt** hoặc kết luận — dùng tiết kiệm.
- `*nghiêng*` cho tên riêng tài liệu, nhấn nhẹ.
- Cảnh báo/lưu ý → `callout`, **đừng** in đậm/đỏ cả đoạn.
