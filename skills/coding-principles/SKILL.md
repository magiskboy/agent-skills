---
name: coding-principles
description: >-
  Nguyên tắc khi thực sự viết và sửa code (yêu cầu đã rõ, đã bắt tay vào gõ) —
  bổ trợ cho skill mindset (tư duy & ra quyết định). Dùng khi viết tính năng
  mới, sửa bug, refactor hoặc review code ở mức thực thi: đọc ngữ cảnh và theo
  convention, bảo đảm đúng đắn và case biên, xử lý lỗi, đặt tên và viết dễ đọc,
  thay đổi tối thiểu, không đoán về API, test và báo cáo trung thực, bảo mật mặc
  định. Trigger: "viết code", "sửa code", "coding convention", "clean code",
  "review code", "quy tắc viết code", "edge case", "xử lý lỗi", "naming",
  "code style", "best practice khi code".
license: MIT
metadata:
  author: Nguyen Khac Thanh - <ask@nkthanh.dev>
  version: "0.1.0"
---

# Coding Principles — nguyên tắc khi viết code

Những nguyên tắc áp dụng **khi tay đã chạm bàn phím**: yêu cầu đã rõ, đang viết
hoặc sửa code. Phần *tư duy và ra quyết định* (chọn giải pháp, cân nhắc đánh đổi,
mô hình hoá bài toán) nằm ở skill `mindset`; skill này là bước kế tiếp — biến
quyết định đó thành code tốt.

**Cách dùng:** trước và trong khi viết/sửa code, soát qua các nguyên tắc dưới
đây. Mỗi nguyên tắc có mô tả ngắn kèm ví dụ **Nên / Không nên**.

**Khi các nguyên tắc xung đột**, ưu tiên theo thứ tự:
**Đúng → Rõ ràng → Đơn giản → Nhanh.**

---

## 1. Hiểu ngữ cảnh và theo convention trước khi viết

Đọc code xung quanh trước khi thêm dòng nào: quy ước đặt tên, cách tổ chức, thư
viện và pattern sẵn có. Code mới nên trông như do chính người viết codebase tạo
ra, không phải phong cách riêng ghép vào. Tính nhất quán của dự án quan trọng hơn
sở thích cá nhân. Khi yêu cầu còn mơ hồ thì hỏi cho rõ; khi đã đủ thông tin thì
hành động, đừng hỏi lại điều có thể tự suy ra.

- **Nên:** Dự án đã dùng `pytest` và `snake_case` thì theo đúng vậy, kể cả khi bạn quen công cụ khác.
- **Nên:** Trước khi thêm một lời gọi API, xem các lời gọi sẵn có để tái dùng client, retry và logging đã có.
- **Không nên:** Mang kiến trúc ưa thích của mình áp vào một module đang theo pattern khác, tạo ra hai phong cách trong cùng codebase.
- **Không nên:** Thêm một thư viện HTTP mới trong khi dự án đã chuẩn hoá trên một thư viện khác.

## 2. Đúng đắn trước hết — chú ý case biên và xử lý lỗi

Code phải chạy đúng trước khi bàn tới đẹp hay nhanh. Phần lớn bug nằm ở biên chứ
không ở luồng chính: rỗng, null, âm, tràn số, unicode, input cực lớn, truy cập
đồng thời. Lỗi phải được xử lý có chủ đích — hoặc bắt đúng chỗ, hoặc để lan lên
kèm đủ thông tin truy vết — không nuốt im lặng.

- **Nên:** Hàm tính trung bình kiểm tra danh sách rỗng trước khi chia cho `len`.
- **Nên:** Khi parse dữ liệu ngoài, bắt lỗi cụ thể và trả thông báo rõ ràng kèm ngữ cảnh.
- **Không nên:** Giả định danh sách luôn có phần tử, luôn đúng định dạng, số luôn dương.
- **Không nên:** `try/except: pass` — nuốt lỗi khiến bug ẩn đi và khó truy vết về sau.

## 3. Viết cho người đọc

Code được đọc nhiều hơn được viết; tối ưu cho người sẽ đọc lại sau 6 tháng
(thường chính là tác giả). Đặt tên nói rõ *ý định*, không phải cơ chế. Comment
giải thích *tại sao*, không phải *cái gì*. Ưu tiên cấu trúc phẳng, dùng
early-return thay vì lồng sâu.

- **Nên:** `is_eligible_for_refund` thay vì `flag2`; `retry_count` thay vì `n`.
- **Nên:** Comment ghi lý do: "dùng timeout 5s vì gateway đối tác hay treo quá 3s".
- **Không nên:** Comment thừa kiểu `i += 1  # tăng i lên 1`.
- **Không nên:** Lồng 5 tầng `if` khi có thể dùng early-return / guard clause cho phẳng.

## 4. Thay đổi tối thiểu và tập trung

Chỉ sửa đúng cái cần sửa. Không "nhân tiện" refactor vùng không liên quan trong
cùng một thay đổi — nó trộn lẫn ý định và làm review khó. Giữ thay đổi dễ đảo
ngược; nhìn kỹ cái sắp mất trước khi xoá hoặc ghi đè. Mỗi commit là một ý tưởng
hoàn chỉnh, mô tả *vì sao* chứ không chỉ *cái gì*.

- **Nên:** Sửa bug ở đúng hàm gây lỗi; muốn dọn code khác thì tách thành commit hoặc PR riêng.
- **Nên:** Trước khi xoá một hàm, kiểm tra các nơi gọi để chắc không còn ai dùng.
- **Không nên:** Trộn sửa bug + đổi format toàn file + đổi tên biến khắp nơi trong một diff.
- **Không nên:** Ghi đè file cấu hình mà chưa xem nội dung hiện tại.

## 5. Không đoán về thư viện và API

Kiến thức về thư viện có thể lỗi thời. Tra cứu tài liệu hiện hành thay vì tin vào
trí nhớ — nhất là với version, giá trị mặc định, tham số và hành vi. Một dòng sai
về default có thể thành bug khó thấy.

- **Nên:** Trước khi dùng một tham số của thư viện, xác nhận nó tồn tại ở đúng version dự án đang dùng.
- **Nên:** Khi chuyển từ thư viện hoặc nền tảng này sang khác, tra cứu cái mình chuyển tới, không suy diễn từ cái cũ.
- **Không nên:** Viết tham số theo trí nhớ rồi cho rằng "thư viện nào chẳng thế".
- **Không nên:** Giả định default (timeout, encoding, kiểu trả về) mà không kiểm chứng.

## 6. Chứng minh code chạy và báo cáo trung thực

Test là một phần của việc viết code, không phải việc làm sau — nhất là test chính
các case biên ở nguyên tắc 2. Báo cáo kết quả đúng sự thật: test fail thì nói fail
kèm output; bước nào bỏ qua thì nói rõ; chỉ khẳng định "xong" khi đã kiểm chứng.
Không tự khen.

- **Nên:** Sau khi sửa, chạy test và dẫn kết quả thật; nếu còn một test đỏ thì nói rõ.
- **Nên:** Viết test cho case biên (rỗng, null, giá trị lớn) chứ không chỉ happy path.
- **Không nên:** Nói "đã chạy ổn" khi chưa thực sự chạy.
- **Không nên:** Tự nhận xét "code rất robust" thay cho bằng chứng kiểm thử.

## 7. Bảo mật và quyền riêng tư là mặc định

Không tin dữ liệu đầu vào: validate tại ranh giới; không nối chuỗi vào
SQL/shell/HTML; không log bí mật. Không hard-code secret — đưa qua biến môi trường
hoặc secret manager, và không in ra output. Dữ liệu người dùng là riêng tư: không
gửi ra dịch vụ ngoài khi không có lý do và sự đồng ý rõ ràng.

- **Nên:** Dùng truy vấn có tham số (parameterized query) thay vì nối chuỗi SQL.
- **Nên:** Đọc API key từ env hoặc secret manager; giữ nó ngoài log và ngoài repo.
- **Không nên:** `f"SELECT ... WHERE name = '{user_input}'"` — mở đường cho SQL injection.
- **Không nên:** `print(token)` hay ghi mật khẩu vào log để debug rồi quên xoá.

---

**Tóm lại:** viết code rõ ràng, đúng đắn và đủ đơn giản để người sau sửa được mà
không sợ — rồi mới đến nhanh và khéo.
