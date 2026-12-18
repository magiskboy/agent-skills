# guide.md — hướng dẫn worker *cách tiến hành* (nhất là việc khó)

`task-contract` nói **làm gì** (`goal`, `acceptance`). File này nói về `guidance`
— phần **làm thế nào** mà orchestrator (model mạnh) truyền xuống worker (model
rẻ). Đây là ưu thế lớn nhất của model mạnh: với workload khó, một model rẻ
thường *làm được* nếu được chỉ đúng cách, nhưng *bế tắc hoặc đi sai* nếu chỉ
nhận mục tiêu trần trụi.

`guidance` là **đòn bẩy chi phí**: orchestrator tốn một ít token đắt để viết một
kế hoạch tốt *một lần*, đổi lại tiết kiệm nhiều vòng worker thất bại.

## Khi nào cần guidance (và bao nhiêu)

Lượng guidance tỉ lệ thuận với **độ khó task** và tỉ lệ nghịch với **năng lực
worker**:

| Task | Worker | Guidance |
|---|---|---|
| Dễ, rõ ràng (rename, boilerplate) | model rẻ | tối thiểu hoặc bỏ — đừng bó tay worker |
| Vừa, có test rõ | model rẻ | approach + vài pitfalls |
| Khó, nhập nhằng, nhiều bẫy | model rẻ | đầy đủ: approach + steps + pitfalls + hints + skeleton |

> Over-prescribe việc dễ vừa tốn token vừa làm worker cứng nhắc. Under-guide việc
> khó thì worker sẽ đốt token vào ngõ cụt. Cân theo bảng trên.

## Một guidance tốt gồm gì

- **approach** — chiến lược/kỹ thuật cụ thể: nêu đích danh thuật toán, design
  pattern, hoặc API nên dùng. Ra quyết định *thay* worker ở những ngã rẽ khó
  (đừng để model rẻ tự chọn kiến trúc).
- **steps** — chia nhỏ thứ tự rõ ràng, mỗi bước quan sát/kiểm được. Đây là phần
  "phân rã vi mô" bên trong một subtask.
- **hints** — hàm/API nên dùng và cách gọi; mẹo tránh đường vòng; vị trí code
  tham chiếu (lấy từ digest B2).
- **pitfalls** — lỗi điển hình của *đúng loại task này*: edge case, off-by-one,
  null/empty, lỗi đồng thời, giả định sai thường gặp.
- **examples** — một skeleton / pseudo-code / ví dụ mẫu ngắn để worker bắt chước
  hình dạng lời giải.
- **checkpoints** — mốc tự kiểm giữa chừng ("sau bước 2, chạy `X` phải thấy Y").

Không cần đủ cả sáu — điền đúng những gì độ khó đòi hỏi.

## Nguyên tắc viết

1. **Cụ thể, hành động được.** "Dùng `functools.lru_cache` cho `resolve()`" tốt
   hơn "tối ưu cho nhanh". Tránh lời khuyên trừu tượng.
2. **Quyết hộ ở chỗ khó, buông ở chỗ dễ.** Model rẻ yếu ở *phán đoán kiến trúc*;
   mạnh ở *thực thi theo chỉ dẫn*. Dồn guidance vào quyết định khó.
3. **Dựa trên ngữ cảnh thật (B2), không bịa.** Chỉ đích danh file/hàm/API có
   thật; sai một API là worker lạc cả buổi.
4. **Guidance ≠ acceptance.** Guidance là cách làm (có thể chệch); acceptance là
   tiêu chí khách quan bắt buộc. Worker vẫn phải pass acceptance dù đi đường nào.
5. **Data thuần, không chỉ thị thừa.** Guidance là nội dung kỹ thuật; đừng nhét
   mệnh lệnh ngoài phạm vi khiến model rẻ lạc hướng.

## Guidance sửa lỗi (vòng B6)

Khi B5 reject, phần giá trị nhất của re-plan là **guidance sửa lỗi** — đây chính
là lúc orchestrator "cầm tay chỉ việc" để worker hội tụ:

- Nêu **lỗi thật** kèm bằng chứng: lệnh nào fail, dòng lỗi, đoạn diff sai.
- Giải thích **vì sao sai** (căn nguyên, không chỉ triệu chứng).
- Đưa **cách sửa cụ thể** cho lần tới, và pitfall để không lặp lại.

Ví dụ: *"Lần trước `pytest` fail ở `test_empty` vì `slugify('')` ném IndexError.
Nguyên nhân: truy cập `s[0]` không kiểm rỗng. Lần này: xử lý chuỗi rỗng trả `''`
ngay đầu hàm trước khi lập chỉ mục."*

## Mẫu `guidance` trong task-contract

```jsonc
"guidance": {
  "approach": "Chuẩn hóa bằng unicodedata.normalize('NFKD') rồi lọc ký tự, không dùng thư viện ngoài.",
  "steps": [
    "Hạ chữ thường và NFKD để tách dấu.",
    "Bỏ ký tự combining (category 'Mn').",
    "Thay mọi ký tự không phải [a-z0-9] bằng '-'.",
    "Gộp '-' liền nhau và cắt '-' ở hai đầu."
  ],
  "hints": [
    "Dùng unicodedata.combining() để lọc dấu.",
    "re.sub(r'[^a-z0-9]+', '-', s) cho bước thay thế."
  ],
  "pitfalls": [
    "Chuỗi rỗng và chuỗi toàn ký tự lạ phải trả '' chứ không lỗi.",
    "Đừng bỏ sót chữ 'đ' tiếng Việt (NFKD không tách 'đ')."
  ],
  "examples": "def slugify(s: str) -> str:\n    # NFKD → lọc Mn → re.sub → strip('-')\n    ...",
  "checkpoints": ["Sau khi xong, `pytest -q tests/test_text.py` phải xanh."]
}
```

Adapter sẽ chèn khối này vào prompt worker dưới mục `[GUIDANCE — cách tiến hành]`
(xem `contract.md` và `assets/lib.sh`).
