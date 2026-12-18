# plan.md — B3 lập kế hoạch & phân rã, B6 re-plan

## B3 — Lập kế hoạch

Đầu vào: mục tiêu đã làm rõ (B1) + digest ngữ cảnh (B2). Đầu ra: một tập
`task-contract` giao cho worker, kèm thứ tự và phụ thuộc.

### Nguyên tắc phân rã

1. **Mỗi subtask độc lập, kiểm được.** Một subtask tốt: có mục tiêu hẹp,
   `allowed_paths` rõ, và **`acceptance` chạy được bằng lệnh** (test/lint/build).
   Nếu không nghĩ ra lệnh kiểm → subtask chưa đủ rõ, chẻ tiếp hoặc định nghĩa lại.
2. **Giảm phụ thuộc chéo.** Ưu tiên các subtask song song được, không đụng cùng
   file. Subtask đụng cùng file phải chạy **tuần tự** (một writer tại một thời điểm).
3. **Biên file rõ ràng.** Mỗi subtask khai báo `allowed_paths` (và
   `forbidden_paths` nếu cần). Đây vừa là hướng dẫn cho worker vừa là ràng buộc
   để review diff.
4. **Khung test đến từ orchestrator, không từ worker.** Không để worker vừa viết
   code vừa tự viết test rồi tự chấm. Nêu rõ test nào phải pass trong `acceptance`;
   nếu cần viết test mới, tách thành subtask riêng do worker khác làm.
5. **Scale theo độ phức tạp** (xem `routing.md`): đơn giản 1 worker; đối chiếu
   2–4; task lớn mới >5. Đừng over-scale.
6. **Kèm hướng dẫn cho việc khó.** Với subtask khó hoặc nhập nhằng, đính
   `guidance` (cách tiến hành) vào task-contract theo [`guide.md`](guide.md) —
   đừng để model rẻ tự mò kiến trúc. Việc dễ thì để trống cho khỏi bó tay worker.

### Thứ tự & phụ thuộc

Ghi rõ đồ thị phụ thuộc trước khi giao:

```
S1 (schema)  ─┐
S2 (api)     ─┼─→ S4 (integration test)   # S4 chờ S1,S2,S3
S3 (ui)      ─┘
```

- Subtask không phụ thuộc nhau → giao song song (nhiều adapter cùng lúc).
- Subtask phụ thuộc → chờ `result-bundle` của tiền nhiệm, merge vào base, rồi mới
  giao kế tiếp.

### Bảng tiến độ (orchestrator tự giữ)

Giữ một bảng trạng thái nhỏ trong đầu/notes, **không** ôm context của worker:

| subtask | trạng thái | branch | ghi chú |
|---|---|---|---|
| S1 | done (accepted) | orc/s1 | merged vào base |
| S2 | in-progress | orc/s2 | worker opencode, haiku |
| S3 | blocked | — | chờ S1 |

## B6 — Chẩn đoán lỗi & re-plan

Vào đây khi B5 **reject**. Mục tiêu: hiểu *vì sao sai* rồi quay lại B3 với kế
hoạch sửa — **không** giao lại y nguyên.

### Quy trình chẩn đoán

1. **Đọc bằng chứng, không đoán.** Căn cứ: `tests` (lệnh nào fail, output),
   `diff`, `summary` của worker. Xác định *lỗi thật* (sai logic? thiếu ngữ cảnh?
   hiểu sai mục tiêu? ràng buộc chưa nêu?).
2. **Phân loại nguyên nhân** → chọn cách sửa:
   - *Thiếu/hiểu sai ngữ cảnh* → quay B2 bổ sung digest, rồi giao lại.
   - *Acceptance mơ hồ / thiếu* → sửa `task-contract`, nêu tiêu chí rõ hơn.
   - *Subtask quá to* → chẻ nhỏ.
   - *Worker model quá yếu cho việc này* → nâng tier model (xem `routing.md`).
3. **Giới hạn số vòng (gate G1).** Trần `max_attempts` (mặc định 3) do ledger
   cưỡng chế, không phải tự giác — xem [`gates.md`](gates.md). Chạm trần →
   `status=gate_blocked`: leo thang cho người (mặc định) hoặc abort.
4. **Viết guidance sửa lỗi** cho contract mới: lỗi thật + bằng chứng (lệnh fail,
   dòng lỗi) + cách sửa cụ thể, để worker hội tụ — xem `guide.md`, mục "Guidance
   sửa lỗi". Ghi thêm bài học vào `constraints` để không lặp lỗi.

### Chống lặp vô hạn

- Mỗi vòng phải **đổi** ít nhất một thứ (ngữ cảnh, tiêu chí, phạm vi, hoặc model).
- Gate G1b tự phát hiện: 2 vòng liên tiếp cùng diff/lỗi → `status=gate_blocked`
  (`no_progress`) → dừng, leo thang cho người.
