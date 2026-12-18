---
name: write-document
description: >-
  Dựng tài liệu văn bản chuẩn hóa từ nội dung có cấu trúc (JSON): báo cáo, đề
  xuất, hướng dẫn, SOP, biên bản, thư/công văn. Người dùng cung cấp nội dung
  dạng block JSON, skill merge với thư viện component HTML (heading, paragraph,
  list, table, figure, callout, code, blockquote, mục lục, metadata, stats,
  steps, checklist, definitions, sơ đồ Mermaid, biểu đồ Plotly, cây thư mục)
  đã style sẵn rồi render ra HTML và PDF (Playwright), chạy offline. Dùng khi cần một tài liệu bố cục nhất
  quán, lặp lại được, xuất PDF tự động. Nếu cần report nhiều biểu đồ/bảng tương
  tác hoặc slide thì dùng skill report-builder. Vietnamese triggers: "viết tài
  liệu", "soạn tài liệu", "tạo tài liệu", "xuất PDF", "làm SOP", "viết đề xuất",
  "biên bản", "công văn".
license: MIT
metadata:
  author: Nguyen Khac Thanh - <ask@nkthanh.dev>
  version: "0.1.0"
---

# Write Document

Dựng tài liệu văn bản **nhất quán và lặp lại được** từ nội dung dạng block
JSON. Người dùng (hoặc bạn) điền nội dung theo hợp đồng dữ liệu; một script
merge nội dung với các component đã style sẵn rồi xuất **HTML** và **PDF**.

> **Luôn trả lời người dùng bằng tiếng Việt.** Giữ thuật ngữ kỹ thuật phổ biến
> bằng tiếng Anh (*block*, *template*, *render*, *callout*).

File này là **index**. Chỉ đọc reference cần cho bước hiện tại
(progressive disclosure), đừng nạp hết.

## Khi nào dùng skill này (và khi nào không)

- **Dùng** khi cần tài liệu văn bản bố cục cố định, chữ là chính, cần xuất PDF
  tự động, hoặc sinh hàng loạt từ cùng một khuôn: báo cáo, đề xuất, hướng dẫn,
  SOP, biên bản, thư.
- **Không dùng** khi cần report giàu biểu đồ/bảng tương tác, slide, bản đồ, 3D —
  dùng skill `report-builder`.

## Luồng làm việc

```
1. Xác định loại tài liệu        → references/document-types.md
2. Soạn nội dung thành block JSON → theo "Hợp đồng dữ liệu" bên dưới
3. Chọn & sắp xếp component        → references/layout-and-components.md
4. Rà câu chữ                      → references/writing-style.md
5. Build                           → python assets/build.py content.json -o out/
6. Kiểm tra out/document.html và out/document.pdf
```

## Nguyên tắc chung khi viết tài liệu

1. **Cấu trúc trước, câu chữ sau.** Lập dàn ý (các heading) rồi mới điền nội
   dung. Người đọc quét tiêu đề trước khi đọc chi tiết.
2. **Một ý một đoạn.** Mỗi `paragraph` nói một ý. Đoạn dài quá 4–5 câu thì tách.
3. **Dùng component đúng ngữ nghĩa**, đừng dùng cho đẹp:
   - Dữ liệu so sánh/đối chiếu → `table`, không phải đoạn văn liệt kê.
   - Liệt kê các mục ngang hàng → `list`.
   - Hình/sơ đồ → `figure` và **luôn có caption** (được tự đánh số "Hình N").
   - Lưu ý/cảnh báo → `callout`, không in đậm cả đoạn.
4. **Nhất quán.** Cùng một khái niệm dùng cùng một từ; cùng một cấp mục dùng
   cùng kiểu heading. Tiêu đề cùng dạng (danh từ hoặc mệnh lệnh, chọn một).
5. **Bố cục phẳng.** Hiếm khi cần quá 3 cấp heading (h1 → h2 → h3).
6. **Nền sáng, một màu nhấn.** Mặc định đã là nền trắng, chữ gần đen, nhấn navy
   — thân thiện in ấn. Đừng tô màu loạn.
7. **Đặt `doc_type` trong `meta`** để áp đúng quy tắc của loại tài liệu đó.

## Hợp đồng dữ liệu (content.json)

```json
{
  "meta": {
    "title": "Tiêu đề tài liệu",
    "subtitle": "Phụ đề (tùy chọn)",
    "author": "Tác giả",
    "date": "2026-12-18",
    "doc_type": "report",
    "lang": "vi"
  },
  "blocks": [
    { "type": "toc", "title": "Mục lục", "max_level": 3 },
    { "type": "heading", "level": 2, "text": "Tổng quan" },
    { "type": "paragraph", "text": "Doanh thu tăng **12%** so với quý trước." },
    { "type": "list", "ordered": false, "items": ["Mục A", "Mục B"] },
    { "type": "table", "columns": ["Hạng mục", "Giá trị"],
      "rows": [["Doanh thu", "120 tỷ"], ["Chi phí", "80 tỷ"]],
      "caption": "Kết quả tài chính Q4" },
    { "type": "figure", "src": "chart.png", "caption": "Doanh thu theo tháng" },
    { "type": "callout", "variant": "warning", "title": "Lưu ý",
      "text": "Số liệu chưa kiểm toán." },
    { "type": "page_break" }
  ]
}
```

- Block cơ bản: `heading, paragraph, list, table, figure` (alias `image`),
  `callout` (`info|warning|success|danger`), `code` (có `filename`, `lang`),
  `blockquote`, `divider`, `page_break`, `toc`.
- Block kỹ thuật (báo cáo/đề xuất/bàn giao):
  - `metadata` — bảng key/value: `fields: [{label, value}]`. Dùng cho header
    tài liệu/bàn giao (Dịch vụ, Phiên bản, Người bàn giao…).
  - `stats` — dãy KPI: `items: [{value, label, note?}]`.
  - `steps` — quy trình: `items: [{title, text?, code?, lang?}]`.
  - `checklist` — nghiệm thu: `items: [{text, checked?}]`.
  - `definitions` — thuật ngữ: `items: [{term, desc}]`.
  - `diagram` — sơ đồ Mermaid: `{code, caption?}` (flowchart, sequence, state,
    ER…). Render **offline** nhờ Mermaid vendored (`assets/vendor/mermaid.min.js`).
  - `chart` — biểu đồ **Plotly**: `{data, layout?, caption?}`, trong đó `data`
    là mảng trace kiểu Plotly (`{type:"bar", x:[...], y:[...]}`…) và `layout`
    tùy chọn (ghi đè mặc định). Render **offline** nhờ Plotly vendored
    (`assets/vendor/plotly.min.js`); màu mặc định đồng bộ accent navy.
  - `file-tree` (alias `tree`) — cây thư mục: `{root?, items}`, mỗi node
    `{name, note?, children?}` (có `children` → thư mục). Thuần CSS, offline.
- Trong các trường text được dùng **markdown inline**: `**đậm**`, `*nghiêng*`,
  `` `code` ``, `[chữ](https://url)`.
- `toc` tự sinh mục lục từ các heading (đến `max_level`); heading được tự đánh
  số qua CSS. `figure` tự đánh số "Hình N".
- Ảnh (`figure.src`) nên là đường dẫn tương đối tới file cạnh `content.json`,
  hoặc URL/`data:` URI để PDF nhúng được.
- Schema đầy đủ: [assets/schema.json](assets/schema.json) — `build.py` tự
  validate nếu có `jsonschema`.

## Build

```bash
# HTML + PDF (mặc định)
python assets/build.py content.json -o out/
# chỉ HTML
python assets/build.py content.json -o out/ --html
# nhúng Mermaid/Plotly vào HTML để ra 1 file self-contained
python assets/build.py content.json -o out/ --inline-assets
```

- Chỉ cần `jinja2` để ra HTML. PDF cần Playwright: `build.py` thử
  `python-playwright` → `node assets/render_pdf.js` (Node Playwright) → nếu
  không có trình duyệt thì vẫn ra HTML và in hướng dẫn "In → Lưu PDF".
- Có thể chỉ Chromium qua biến môi trường `PW_CHROMIUM_PATH` (cho Node).
- `diagram`/`chart` dùng thư viện trong `assets/vendor/` (Mermaid, Plotly) →
  render **offline**, không cần mạng. Mặc định `build.py` copy file `.js` kèm
  thư mục output; `--inline-assets` nhúng thẳng vào HTML (1 file, nặng hơn).

## Kiểm tra trước khi bàn giao

- [ ] `document.html` mở được, bố cục đúng, mục lục trỏ đúng neo.
- [ ] `document.pdf` ngắt trang hợp lý (bảng/figure/callout không bị cắt đôi).
- [ ] Heading đánh số liên tục; figure có caption; thuật ngữ nhất quán.
- [ ] Đúng quy tắc của `doc_type` (xem references/document-types.md).

## Ví dụ chạy được

- [examples/sample-report/](examples/sample-report/) — báo cáo: toc, table,
  figure, callout, list, blockquote.
- [examples/handover/](examples/handover/) — tài liệu bàn giao kỹ thuật:
  metadata, stats, chart (Plotly), diagram (Mermaid), file-tree, steps,
  code+filename, definitions, checklist.

Mỗi thư mục có `content.json` kèm `document.html` và `document.pdf` đã render.
