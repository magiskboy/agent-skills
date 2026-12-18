# verify.md — B5: kiểm chứng mức cao (cổng cuối)

Bạn (orchestrator) là **Lớp 3** — cổng cuối. Chỉ xét những `result-bundle` mà
worker đã đưa qua Lớp 0–1 (tests đã chạy). Việc của bạn là phán xét *gần với con
người*: diff có thật sự đạt mục tiêu, có an toàn, có đúng ý định không.

## Thứ tự kiểm (dừng sớm nếu fail cứng)

1. **Khách quan trước (rẻ).** Đọc `status` + `tests` trong bundle:
   - `status != ok` hoặc `tests.passed == false` → **không** đọc kỹ diff vội.
   - Nếu `status` là `gate_blocked`/`rejected`/`scope_violation`/`oversize`/
     `timeout`/`error` → xử lý theo [`gates.md`](gates.md) (không phải lúc nào
     cũng là B6: có thể cần làm rõ hợp đồng, re-scope, hoặc leo thang cho người).
   - `failed` (test trượt) → sang B6 chẩn đoán.
2. **Đối chiếu `acceptance`.** Mọi mục `acceptance` trong `task-contract` đã
   thỏa? Nếu adapter chỉ chạy một `test_cmd`, tự chạy nốt các lệnh acceptance còn
   lại trên worktree/branch (`tests.cmd` cho biết đã chạy gì).
3. **Đối chiếu phạm vi.** `files_changed` có nằm trong `allowed_paths` và tránh
   `forbidden_paths`? Có file lạ bị đụng? Ngoài phạm vi → reject.
4. **Đọc `diff` (phán xét).** Những điểm con người sẽ soi:
   - Có đúng *ý định* của `goal`, không chỉ làm test xanh (gaming test)?
   - Edge case, lỗi off-by-one, null/empty, lỗi đồng thời.
   - Rò rỉ secret, input chưa kiểm, quyền truy cập.
   - Thay đổi public API / hành vi ngoài ý muốn.
   - `constraints` có bị vi phạm (thêm dep, đổi API...)?
5. **Rủi ro.** Xem `risk` + `routing.md`: high-risk thì ngưỡng cao hơn và
   **bắt buộc** báo con người ở bước hoàn tất.

## Chống "gaming" test

Model rẻ có xu hướng làm test xanh bằng mọi giá. Cảnh giác:

- Test bị sửa cho dễ đậu (so `files_changed` với `allowed_paths`; nếu worker
  được phép sửa test, đọc kỹ diff phần test).
- Hardcode kết quả mong đợi thay vì sửa logic.
- `skip`/`xfail`/comment-out test đang fail.
- Bắt exception rồi nuốt để "pass".

→ Nếu nghi ngờ: tự chạy lại acceptance trên một checkout sạch của branch, hoặc
thêm một acceptance cmd chặt hơn và giao lại.

## Quyết định

| Kết luận | Hành động |
|---|---|
| Đạt hết acceptance + ý định + an toàn | **accept** → merge branch vào base → subtask kế / hoàn tất |
| Trượt tiêu chí cứng (test/scope) | **reject** → B6 (`plan.md`) |
| Đạt test nhưng sai ý định / rủi ro | **reject** → B6, nêu rõ vấn đề trong contract mới |
| Phần lớn đạt, lỗi nhỏ sửa nhanh hơn giao lại | bạn tự sửa điểm nhỏ đó, ghi rõ trong báo cáo |

## Khi accept

1. Merge branch của worker vào base (`git merge --no-ff orc/<id>` hoặc
   cherry-pick) — **bạn** làm, không để worker auto-merge.
2. Nếu có subtask phụ thuộc đang chờ → base mới sẵn sàng, giao tiếp (B3).
3. Khi mọi subtask xong → tổng hợp **báo cáo** cho con người review cuối: mục
   tiêu, các thay đổi, test đã chạy, rủi ro còn lại, phần chưa chắc.

## Khi reject

Không giao lại y nguyên. Sang B6 (`plan.md`): chẩn đoán nguyên nhân, đổi ít nhất
một thứ (ngữ cảnh / tiêu chí / phạm vi / model), tôn trọng trần số vòng.
