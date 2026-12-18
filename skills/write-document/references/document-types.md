---
description: Quy tắc theo từng loại tài liệu — cấu trúc bắt buộc, thứ tự block, độ dài và giọng văn. Đọc khi đã biết doc_type.
---

# Quy tắc theo loại tài liệu

Đặt `meta.doc_type` cho đúng rồi theo bộ khung tương ứng. Khung là **điểm
xuất phát**, không phải khuôn cứng; thêm/bớt mục theo bối cảnh nhưng giữ
đúng tinh thần của loại đó.

## `report` — Báo cáo

Trình bày kết quả/phân tích cho người đọc ra quyết định.

- **Thứ tự**: cover → `toc` → Tóm tắt (executive summary) → Bối cảnh/Mục tiêu →
  Phương pháp/Dữ liệu → Kết quả (nhiều `table`/`figure`) → Phân tích →
  Kết luận & Khuyến nghị → (Phụ lục).
- Mở đầu bằng **kết luận chính** (bottom line up front), chi tiết để sau.
- Mỗi số liệu quan trọng đi kèm diễn giải: con số nói *điều gì*.
- Giọng: khách quan, quá khứ cho việc đã làm, hiện tại cho kết luận.

## `proposal` — Đề xuất

Thuyết phục người đọc chấp thuận một phương án.

- **Thứ tự**: Vấn đề/Cơ hội → Giải pháp đề xuất → Lợi ích & tác động →
  Phương án thay thế (và vì sao không chọn) → Chi phí/Nguồn lực/Thời gian →
  Rủi ro & giảm thiểu → Đề nghị phê duyệt.
- Nêu rõ **bạn muốn người đọc quyết định điều gì** ngay phần đầu.
- Dùng `callout` cho đề nghị chốt; `table` cho chi phí/timeline.
- Giọng: tự tin, hướng hành động, có số liệu đỡ lưng.

## `how-to` — Hướng dẫn

Giúp người đọc hoàn thành một việc.

- **Thứ tự**: Mục tiêu (đạt được gì) → Điều kiện tiên quyết → Các bước
  (`list` **ordered**) → Kiểm chứng kết quả → Xử lý sự cố thường gặp.
- Mỗi bước là **một hành động**, bắt đầu bằng động từ mệnh lệnh ("Mở…", "Chạy…").
- Lệnh/đoạn code dùng block `code`. Cảnh báo nguy hiểm dùng `callout` `danger`.
- Giọng: ngôi thứ hai, mệnh lệnh, ngắn gọn.

## `sop` — Quy trình chuẩn (Standard Operating Procedure)

Chuẩn hóa một quy trình lặp lại, có tính tuân thủ.

- **Thứ tự**: Mục đích & Phạm vi → Vai trò & Trách nhiệm (`table`) →
  Định nghĩa/Thuật ngữ → Quy trình từng bước (`list` ordered, ai làm – làm gì) →
  Hồ sơ/Biểu mẫu → Tham chiếu → Lịch sử sửa đổi (`table`: phiên bản, ngày,
  thay đổi).
- Mỗi bước nêu rõ **người chịu trách nhiệm**. Tránh câu mơ hồ, bị động vô chủ.
- Giọng: trung lập, chính xác, không cảm tính.

## `minutes` — Biên bản

Ghi lại cuộc họp.

- **Thứ tự**: Thông tin họp (ngày, thành phần, chủ trì, thư ký) → Chương trình →
  Nội dung thảo luận theo mục → **Quyết định** → **Việc cần làm** (`table`:
  việc, người phụ trách, hạn).
- Tách bạch *thảo luận* với *quyết định* và *action item*.
- Giọng: khách quan, quá khứ, không bình luận cá nhân.

## `letter` — Thư / Công văn

Trao đổi trang trọng với một bên cụ thể.

- **Thứ tự**: Nơi nhận → Ngày → Tiêu đề/Trích yếu → Lời chào → Thân thư
  (mục đích → nội dung → đề nghị) → Lời kết → Ký tên/Chức danh.
- Một thư một mục đích. Nêu mục đích ngay đoạn đầu.
- Giọng: trang trọng, lịch sự, rõ ràng; tránh biệt ngữ nội bộ.

## `generic` — Tài liệu chung

Khi không khớp loại nào ở trên. Theo nguyên tắc chung trong `SKILL.md`:
cover → (toc) → mở đầu → thân (các heading cấp 2) → kết.
