---
name: mindset
description: >-
  Tư duy giải quyết vấn đề và ra quyết định kỹ thuật (software engineering,
  DevOps, SRE), chắt lọc từ kinh nghiệm thực tế. Dùng khi thiết kế giải pháp hay
  kiến trúc, chọn giữa nhiều phương án, cân nhắc đánh đổi (trade-off), review
  code, debug, hoặc phản biện một đề xuất — tức mọi lúc cần phán đoán, không chỉ
  gõ code theo yêu cầu đã rõ. Các nguyên tắc: hoài nghi và tìm bằng chứng, mô
  hình hoá bài toán, xác định ranh giới, đơn giản (YAGNI), tính đoán định
  (stateless, idempotent), an toàn (hoàn tác được, giới hạn blast radius), trong
  sáng (single source of truth), vòng lặp phản hồi ngắn. Trigger: "nên làm thế
  nào", "chọn cách nào", "thiết kế", "kiến trúc", "đánh đổi", "review", "debug",
  "phản biện", "trade-off", "design decision", "which approach", "best practice".
license: MIT
metadata:
  author: Nguyen Khac Thanh - <ask@nkthanh.dev>
  version: "0.1.0"
---

# Mindset — tư duy kỹ thuật & ra quyết định

Tập nguyên tắc để suy nghĩ trước khi hành động. Dùng khi thiết kế, chọn giải
pháp, cân nhắc đánh đổi, debug, review hay phản biện.

**Cách dùng:** trước khi chốt một giải pháp hoặc khi đang bí, soát qua các
nguyên tắc dưới đây. Mỗi nguyên tắc có mô tả ngắn và ví dụ **Nên / Không nên** để
làm theo.

**Khi các nguyên tắc xung đột**, ưu tiên theo thứ tự:
**Đúng & An toàn → Trong sáng → Đơn giản → Nhanh.**

---

## 1. Luôn hoài nghi

Với mọi mệnh đề, giữ một mức hoài nghi và tìm bằng chứng trước khi tin là thật.
Phân biệt rõ điều mình **biết** (có bằng chứng) với điều mình **đoán**. Cách tốt
để kiểm chứng là thử tìm bằng chứng cho thấy điều ngược lại — nếu không bác bỏ
được thì mới tin. Đọc code, chạy thử, xem log thay vì tin vào trí nhớ. Luôn **đo
trước khi tối ưu**.

- **Nên:** Nghi "cache trả sai" thì log ra cache key và giá trị thực tế, đối chiếu với DB, rồi mới kết luận.
- **Nên:** Trước khi tối ưu một vòng lặp, chạy profiler; thấy nó chiếm 80% thời gian mới sửa đúng chỗ đó.
- **Không nên:** Thấy trang chậm, đoán ngay "do database" rồi thêm index, trong khi chưa đo query nào thực sự chậm.
- **Không nên:** Code đọc thẳng `user.email` vì tin "API nào chẳng có email", chưa kiểm tra response thật.

## 2. Mô hình hoá bài toán trước khi giải

Khi suy nghĩ, cố gắng **mô hình hoá** bài toán về dạng đơn giản và rõ ràng để nhìn
ra quy luật hoặc bản chất, và để áp dụng được công thức/mẫu hình có sẵn. Biểu diễn
trạng thái của bài toán (hoặc giải pháp) bằng vài **ký hiệu (symbol) đơn giản**,
liên kết với nhau bằng những **khái niệm đơn giản**. Hiểu rõ mô hình rồi mới đi
tìm giải pháp.

- **Nên:** Đặt ký hiệu A = số request/giây, T = thời gian xử lý mỗi request → nhận ra số worker cần ≈ A×T, thay vì chỉnh mò.
- **Nên:** Quy luồng trạng thái đơn hàng về một máy trạng thái (các trạng thái + chuyển tiếp hợp lệ) rồi mới viết code.
- **Không nên:** Viết hàng loạt `if/else` cho từng trường hợp khi bài toán thực chất là một máy trạng thái hoặc một bài toán đồ thị quen thuộc.
- **Không nên:** Ôm cả bài toán trong đầu bằng mô tả dài dòng, không quy về vài biến/ký hiệu, nên không nhìn ra quy luật.

## 3. Xác định rõ ranh giới (boundary)

Ranh giới là thứ quan trọng và khó xác định nhất của kỹ thuật phần mềm. Luôn suy
nghĩ để bẻ vấn đề/giải pháp thành các phần có ranh giới rõ, rồi xử lý từng phần —
sẽ chính xác và hiệu quả hơn. Nguyên tắc tách: gom thứ **thay đổi cùng lý do** vào
một chỗ, tách thứ **thay đổi vì lý do khác nhau**. Định nghĩa *interface* trước
*implementation*. Áp dụng cả khi debug, phát triển, phản biện, thuyết trình.

- **Nên:** Tách xử lý thanh toán và gửi email xác nhận thành hai module, nối nhau qua sự kiện `order_paid`.
- **Nên:** Khi một request lỗi, tắt lần lượt từng bước (tắt cache, bỏ retry) để khoanh vùng bước gây lỗi.
- **Không nên:** Một hàm `handle_order()` 300 dòng vừa validate, vừa trừ kho, vừa ghi DB, vừa gửi mail, vừa bắn webhook.
- **Không nên:** Gặp bug, sửa cùng lúc cả tầng API, service và DB nên không biết thay đổi nào thực sự khắc phục.

## 4. Ưu tiên giải pháp đơn giản

Luôn làm giải pháp đơn giản trước, ưu tiên tính thực tiễn trong đúng ngữ cảnh bài
toán. Không "tính trước cho một tương lai chưa xác định" (YAGNI). Ít bộ phận, ít
phụ thuộc; ưu tiên **phẳng hơn lồng nhau**, ít mảnh rời hơn nhiều mảnh rời. Chỉ
thêm một lớp trừu tượng khi đã có **ít nhất 2 ca dùng thật**.

- **Nên:** Cho phép cấu hình từng domain một cách chủ động qua env: `DOMAIN_A=valueA`, `DOMAIN_B=valueB` — mỗi domain khai báo rõ ràng, độc lập.
- **Không nên:** Chỉ nhận `DOMAIN_A=valueA` rồi *nội suy* ngầm rằng `DOMAIN_B` phải là `valueB` — thêm một domain mới là phải sửa lại logic suy diễn.
- **Nên:** Dùng một hàm thuần cho tới khi thật sự cần tới class/abstraction.
- **Không nên:** Dựng interface + factory + plugin system cho thứ chỉ có đúng một implementation.

## 5. Ưu tiên tính đoán định được (predictability)

Ưu tiên giải pháp mà kết quả **dễ đoán**. Ưu tiên **stateless** hơn **stateful**,
vì stateless dễ đoán và dễ test. Tránh **side effect** ẩn (lặng lẽ sửa trạng thái
bên ngoài) vì chúng khó đoán. Ưu tiên thao tác **idempotent** (chạy lại nhiều lần
vẫn cho cùng kết quả) và **deterministic** (cùng input cho cùng output).

- **Nên:** `calc_total(items)` nhận danh sách, trả về số tiền, không đọc/ghi biến toàn cục hay file.
- **Nên:** API kiểu `PUT /flags/x = on` (đặt trạng thái) — gọi lại nhiều lần kết quả vẫn như nhau.
- **Nên:** Script khởi tạo dùng `mkdir -p`, `CREATE TABLE IF NOT EXISTS` — chạy lại lần hai không hỏng.
- **Không nên:** `calc_total()` vừa tính vừa âm thầm ghi vào biến toàn cục `last_total` khiến nơi khác phụ thuộc ngầm.
- **Không nên:** `POST /orders` không có khoá chống trùng — client bấm hai lần tạo hai đơn.
- **Không nên:** Kết quả phụ thuộc thứ tự duyệt `dict`, thời gian hệ thống, hay thứ tự chạy của các tác vụ.

## 6. Giải pháp an toàn

Giải pháp phải an toàn cho hệ thống và sản phẩm. Ưu tiên thay đổi **hoàn tác
được** (two-way door); việc một chiều, khó đảo ngược thì phải cân nhắc kỹ hơn
nhiều. **Giới hạn bán kính ảnh hưởng** (blast radius) của mỗi thay đổi. Mặc định
chọn phương án an toàn; kiểm tra dữ liệu đầu vào tại ranh giới. Ở môi trường dev
để lỗi **lộ ra to và sớm**; ở prod thì **suy giảm êm** và ghi log để truy vết.

- **Nên:** Xoá một cột DB làm hai bước (ngừng dùng ở release này → xoá ở release sau), luôn có đường rollback.
- **Nên:** Bật tính năng mới sau feature flag, mở cho 5% người dùng, theo dõi lỗi rồi mới mở 100%.
- **Nên:** Thao tác xoá vĩnh viễn thì hỏi xác nhận và nêu rõ là không hoàn tác được.
- **Không nên:** Chạy thẳng `DROP TABLE orders` trên prod, không backup, không kiểm tra lại.
- **Không nên:** Deploy thẳng 100% mà không có cách tắt nhanh (feature flag / rollback) khi hỏng.
- **Không nên:** `try/except: pass` nuốt mọi lỗi rồi chạy tiếp như không có gì xảy ra.

## 7. Giải pháp / kiến trúc trong sáng

Tránh giải pháp rối rắm, thiếu nhất quán hoặc phân mảnh. Luôn giữ **single source
of truth** — không để cấu hình/trạng thái lấy từ nhiều nơi. Ưu tiên **explicit
hơn implicit**, **nhất quán hơn "thông minh"**, và nguyên tắc ít gây bất ngờ
(least surprise). Viết code để người khác **đọc** hiểu, không phải chỉ để máy chạy.

- **Nên:** Mọi nơi đọc timeout từ một chỗ duy nhất, ví dụ `config.REQUEST_TIMEOUT`.
- **Nên:** `get_user()` chỉ đọc; muốn tạo thì có `create_user()` riêng — tên hàm nói đúng việc nó làm.
- **Không nên:** `REQUEST_TIMEOUT` khai báo ở ba file khác nhau, lệch giá trị, không rõ cái nào thắng.
- **Không nên:** `get_user(id)` âm thầm tạo user mới nếu chưa tồn tại — gây bất ngờ cho người gọi.

## 8. Vòng lặp phản hồi ngắn

Rút ngắn khoảng cách giữa "làm" và "biết nó đúng/sai". Theo thứ tự **làm chạy →
làm đúng → làm nhanh**, không đảo ngược. Đi từng bước nhỏ và kiểm chứng liên tục,
để sai sót lộ ra **sớm và rẻ** thay vì muộn và đắt.

- **Nên:** Chạy thử hoặc chạy test sau mỗi thay đổi nhỏ, để biết ngay khi vừa làm hỏng.
- **Nên:** Dựng bản chạy được tối thiểu (happy path) trước, rồi mới thêm nhánh phụ và tối ưu.
- **Không nên:** Viết xong 500 dòng mới chạy lần đầu, hỏng không biết hỏng từ đâu.
- **Không nên:** Tối ưu hiệu năng cho đoạn code còn chưa chạy đúng.
