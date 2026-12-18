---
name: python
description: >-
  Quy ước Python về phong cách, hiệu năng, thiết kế, công cụ và lựa chọn thư
  viện. Dùng khi viết, review hoặc refactor Python, hoặc khi người dùng hỏi về
  PEP 8, Pylint, Ruff, docstring kiểu Google, type annotation, Python 3.13/3.14,
  uv, mypy, pytest, unittest, argparse, async/threading/multiprocessing, hay thư
  viện machine learning (scikit-learn, scipy, numpy, pandas, matplotlib,
  Jupyter) và web (FastAPI, pydantic, Django, Flask). Nếu dự án đã chọn sẵn công
  cụ hoặc phiên bản Python, hãy theo cấu hình đó. Vietnamese triggers: "quy tắc
  viết code Python", "viết Python", "hiệu năng", "thư viện Python".
---

# Python

## Quy tắc viết code

1. Tuân theo PEP 8.
2. Dùng Ruff làm linter và formatter chính (nhanh, đã gộp nhiều rule của Flake8, isort, pyupgrade và Pylint). Chỉ bổ sung Pylint khi cần các rule thiên về thiết kế mà Ruff chưa có; tránh để hai công cụ báo trùng hoặc xung đột.
3. Viết docstring cho mọi hàm, method, class và module. Dùng kiểu Google.
4. Dùng comment để giải thích một câu lệnh, hoặc một nhóm câu lệnh, khó hiểu.
5. Khi một nhánh rẽ hoặc vòng lặp có điều kiện phức tạp, tách điều kiện đó ra một biến có tên rõ ràng.
6. Đặt tên:
    - File: `snake_case`
    - Biến: `snake_case`
    - Hàm và method: `snake_case`
    - Class: `PascalCase`
    - Hằng số: `UPPER_CASE`
7. Viết code an toàn về kiểu với type annotation sẵn có của Python và kiểm tra kiểu (mypy).
8. Dùng phiên bản Python mà dự án quy định. Nếu dự án không ghim phiên bản, dùng bản ổn định mới nhất (hiện tại là 3.14).
9. Khi một hằng số biểu diễn một công thức, hãy viết công thức thay vì số đã tính sẵn. Ví dụ: `SECONDS_PER_HOUR = 60 * 60`.
10. Không gọi `os.getenv` ngay tại chỗ dùng. Gán giá trị vào một hằng số hoặc biến trước. Khi code cần nhiều giá trị môi trường, gom chúng vào một module cấu hình như `config.py`.
11. Ưu tiên API mức cao hơn API mức thấp. Ví dụ: dùng `concurrent.futures.ThreadPoolExecutor` thay vì gọi `threading.Thread` trực tiếp.
12. Khởi tạo mọi biến và hằng số trước khi dùng.
13. Đặt import ở đầu module. Dùng lazy import khi cần phá vòng lặp import, hoặc để trì hoãn một dependency nặng hay tùy chọn (giảm thời gian khởi động).
14. Ưu tiên composition hơn inheritance. Chỉ dùng mixin khi nó thực sự phù hợp, không mặc định chọn mixin.

## Hiệu năng

1. Cải thiện thuật toán trước khi tính đến phần cứng hay kiến trúc. Làm cho code chạy nhanh trên một đơn vị xử lý trước đã.
2. Với việc I/O-bound như truy cập mạng hoặc hệ thống file, ưu tiên async. Nếu không dùng được async, dùng threading, hoặc green thread như greenlet hoặc gevent.
3. Với việc CPU-bound như tính toán ma trận, dùng multiprocessing. Từ Python 3.13 trở lên có thêm lựa chọn như bản free-threaded (no-GIL) và sub-interpreters (`concurrent.futures.InterpreterPoolExecutor`, từ 3.14). Dù dùng cách nào, số lượng thread, process hay interpreter tạo ra phải đoán định được và có giới hạn trên: tạo quá nhiều sẽ gây hại cho hệ thống (cạn kiệt tài nguyên, tranh chấp lịch biểu, chậm đi thay vì nhanh lên).
4. Không gọi hàm đồng bộ (sync) từ code async. Một lời gọi sync sẽ chặn event loop. Khi buộc phải gọi, đẩy nó sang thread bằng `asyncio.to_thread()` hoặc `loop.run_in_executor()`.
5. Khi truyền dữ liệu giữa các thread, process hoặc async task, dùng kiểu dữ liệu riêng của runtime đó, như `Queue`, `Event` hoặc `Pipe`, để dữ liệu không rò rỉ.
6. Ưu tiên code có hành vi đoán định được.
7. Xử lý mọi exception bạn có thể lường trước. Khi phát triển, để các exception bất ngờ không bị bắt để còn sửa được nguyên nhân. Khi chạy production, bắt các exception bất ngờ và ghi log để truy vết và ứng dụng không bị sập.
8. Mọi vòng lặp và mọi lời gọi đệ quy phải có điều kiện dừng đoán định được. Nếu không đoán được nó dừng thế nào, đừng dùng.
9. Với container như `list` và `dict`, kích thước lúc chạy phải đoán định được, và phải có kích thước tối đa để bộ nhớ không phình vô hạn.
10. Hạn chế dùng `del` để "dọn dẹp" thủ công thay cho việc quản lý scope đúng cách. Không thay thế attribute trên một module.

## Thiết kế

1. Bắt đầu từ bản đơn giản. Đừng thêm độ phức tạp mà bài toán không cần.
2. Ưu tiên code dễ đọc. Ưu tiên cấu trúc phẳng hơn là lồng sâu.
3. Cho mỗi module và package một ranh giới rõ ràng. Tránh chồng lấn lớn giữa chúng.
4. Với phần không trạng thái (stateless), ưu tiên lập trình hàm. Với phần có trạng thái (stateful), phân tích trạng thái kỹ và thiết kế class theo thực hành OOP thông thường.
5. Ưu tiên thiết kế stateless hơn stateful.

## Công cụ

Theo công cụ mà dự án đã dùng. Nếu chưa có cấu hình, dùng các công cụ dưới đây.

1. Dùng [uv](https://docs.astral.sh/uv/) để quản lý dự án, phiên bản Python, virtual environment, dependency và đóng gói. uv tự tạo và quản lý venv (`.venv`), nên không cần thiết lập venv thủ công riêng.
2. Dùng Ruff làm linter và formatter.
3. Dùng mypy làm trình kiểm tra kiểu.
4. Ưu tiên pytest để viết và chạy test. Dùng `unittest` của thư viện chuẩn khi muốn không phụ thuộc thư viện ngoài.
5. Nếu ứng dụng cần framework CLI, dùng `argparse` của thư viện chuẩn.
6. Ghim phiên bản dependency và commit lockfile (`uv.lock`) để build tái lập được.
7. Thiết lập CI chạy Ruff, mypy và test (kèm đo coverage) trên mỗi thay đổi.

## Một số thực hành nên theo

- Dùng module `logging` thay cho `print`; cấu hình logging ở entrypoint.
- Dùng `pathlib` thay cho `os.path` khi thao tác với đường dẫn.
- Dùng f-string để định dạng chuỗi.
- Dùng context manager (`with`) để quản lý tài nguyên (file, kết nối, lock).
- Dùng `dataclass` hoặc pydantic cho cấu trúc dữ liệu thay vì dict tùy tiện.

## Thư viện khuyến nghị

### Machine learning

Ưu tiên thư viện nhỏ, hiệu quả:

- scikit-learn cho các thuật toán machine learning
- SciPy cho tính toán khoa học, phương pháp số và tối ưu hóa
- NumPy cho mảng nhiều chiều và tính toán vector hóa
- pandas để đọc và biến đổi bảng, kể cả CSV và Excel
- Matplotlib cho biểu đồ và đồ thị
- Jupyter Notebook khi công việc cần notebook

### Web

Dự án web thường thuộc hai loại.

1. Chỉ có API

- Ưu tiên code async.
- Ưu tiên FastAPI làm web framework.
- Dùng Pydantic cho DTO, validation và serialization.
- Dùng `pydantic-settings` để nạp cấu hình từ file hoặc từ môi trường.
- Dùng asyncpg hoặc aiomysql cho database. Đừng vội dùng SQLModel, SQLAlchemy hay ORM khác trừ khi dự án thực sự cần.
- Dùng Gunicorn làm web server, với worker class `uvicorn[standard]` (bản dùng uvloop làm event loop).

2. Có giao diện HTML

- Dùng Django. Với dự án nhỏ, dùng Flask với Jinja2.
- Dùng Gunicorn làm web server.
