---
description: Chọn component nào cho nội dung nào, thứ tự hợp lý, và quy tắc layout/ngắt trang. Đọc ở bước dựng block.
---

# Layout & chọn component

Mỗi loại nội dung có một component phù hợp nhất. Chọn theo **ngữ nghĩa của nội
dung**, không theo hình thức.

## Bảng tra nhanh

| Nội dung | Component | Ghi chú |
| --- | --- | --- |
| Đoạn văn, diễn giải | `paragraph` | Một ý mỗi đoạn. Có markdown inline. |
| Tiêu đề mục | `heading` (level 2–3) | Tự đánh số; hiếm khi cần h4+. |
| Liệt kê ngang hàng | `list` (`ordered:false`) | Các mục song song cấu trúc. |
| Các bước có thứ tự | `list` (`ordered:true`) | Mỗi mục một hành động. |
| Dữ liệu đối chiếu, nhiều cột | `table` | Có `caption`. ≤ ~30 dòng cho 1 trang. |
| Hình, ảnh chụp, sơ đồ | `figure` | **Luôn** có `caption` (tự đánh "Hình N"). |
| Lưu ý / cảnh báo / mẹo | `callout` | `info \| warning \| success \| danger`. |
| Lệnh, đoạn mã, cấu hình | `code` | Giữ nguyên định dạng; có `lang`. |
| Trích dẫn | `blockquote` | Kèm `cite` khi có nguồn. |
| Mục lục | `toc` | Đặt sau cover; tự sinh từ heading. |
| Ngắt trang trong PDF | `page_break` | Trước một mục lớn/phụ lục. |
| Phân tách thị giác | `divider` | Dùng tiết kiệm. |
| Thông tin tài liệu/bàn giao | `metadata` | Bảng key/value: Dịch vụ, Phiên bản, Người bàn giao… |
| Chỉ số/KPI nổi bật | `stats` | Dãy tile; 2–4 cái mỗi hàng. Con số là chính. |
| Quy trình/runbook | `steps` | Mỗi bước có tiêu đề + chi tiết (+code). |
| Nghiệm thu/bàn giao | `checklist` | Mục có trạng thái ✓; không thay cho `list` thường. |
| Thuật ngữ/glossary | `definitions` | Cặp thuật ngữ – định nghĩa. |
| Sơ đồ kiến trúc/luồng | `diagram` | Mermaid, render offline (vendored). `figure` SVG nếu muốn ảnh tĩnh. |
| Biểu đồ số liệu | `chart` | Plotly (`data`/`layout`), render offline. Dùng khi cần trực quan xu hướng/so sánh. |
| Cấu trúc thư mục/project | `file-tree` | Cây `{name, note?, children?}`; thuần CSS. |

## Thứ tự & cấu trúc

- Mở đầu bằng **cover** (tự sinh từ `meta`), rồi `toc` nếu tài liệu dài > ~3
  trang hoặc > ~5 mục cấp 2.
- Nhóm nội dung dưới heading cấp 2; chi tiết nhỏ hơn dùng cấp 3. Giữ cây phẳng.
- Để `figure`/`table` **ngay sau** đoạn văn nhắc tới nó, không dồn hết xuống cuối.
- Mỗi mục cấp 2 nên tự đứng được: người đọc nhảy tới đó vẫn hiểu.

## Quy tắc dùng component

- **Table vs list vs paragraph**: có ≥ 2 chiều dữ liệu (hạng mục × thuộc tính)
  → `table`. Chỉ liệt kê → `list`. Lập luận, diễn giải → `paragraph`.
- **Table không thay cho layout**: đừng dùng bảng chỉ để xếp cạnh nhau cho đẹp.
- **Figure luôn có caption** và được nhắc trong văn ("như Hình 2…"). Đặt `alt`
  cho khả năng tiếp cận.
- **Callout tiết kiệm**: 1–2 cái mỗi trang là nhiều. Lạm dụng thì mất tác dụng
  nhấn. Chọn `variant` đúng mức độ (`danger` chỉ cho rủi ro thật sự).
- **Code block** cho mọi thứ cần giữ khoảng trắng/ngắt dòng; đừng nhét lệnh dài
  vào `paragraph`.

## Layout & in ấn (PDF)

- Khổ **A4**, lề ~18–22mm (đã đặt trong `build.py` và `theme.css`).
- CSS đã có `break-inside: avoid` cho `table`, `figure`, `callout`, `code`,
  `blockquote` để không bị cắt đôi qua trang; heading không đứng cuối trang.
- Dùng `page_break` để bắt đầu **phụ lục** hoặc **chương lớn** ở trang mới.
- Bảng quá rộng/dài: tách cột phụ sang bảng khác, hoặc để phụ lục. Bảng > 1
  trang nên lặp lại `thead` (trình duyệt tự xử lý với `<thead>`).
- Ảnh: dùng độ phân giải đủ nét khi in (ảnh bitmap nên ≥ 150 dpi ở kích thước
  hiển thị). Sơ đồ nên là vector (SVG) nếu có.

## Hệ thống thị giác (đã mã hóa trong theme.css)

- Nền trắng, chữ gần đen, **một màu nhấn** navy. Không thêm màu trừ khi cần.
- Body serif (dễ đọc văn bản dài), heading sans (dễ quét). Type scale & spacing
  scale cố định — không chỉnh lẻ tẻ.
- Muốn đổi nhận diện: sửa biến CSS trong `assets/styles/theme.css` (`--accent`,
  `--font-*`, type/spacing scale), không sửa rải rác từng component.
