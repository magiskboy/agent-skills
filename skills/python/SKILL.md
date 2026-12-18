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

   ```python
   # ❌ Không nên
   if user.age >= 18 and user.country in ALLOWED and not user.is_banned:
       grant_access()

   # ✅ Nên
   is_adult = user.age >= 18
   is_eligible = is_adult and user.country in ALLOWED and not user.is_banned
   if is_eligible:
       grant_access()
   ```
6. Đặt tên:
    - File: `snake_case`
    - Biến: `snake_case`
    - Hàm và method: `snake_case`
    - Class: `PascalCase`
    - Hằng số: `UPPER_CASE`
7. Viết code an toàn về kiểu với type annotation sẵn có của Python và kiểm tra kiểu (mypy).
8. Dùng phiên bản Python mà dự án quy định. Nếu dự án không ghim phiên bản, dùng bản ổn định mới nhất (hiện tại là 3.14).
9. Khi một hằng số biểu diễn một công thức, hãy viết công thức thay vì số đã tính sẵn. Ví dụ: `SECONDS_PER_HOUR = 60 * 60`.

   ```python
   # ❌ Không nên: 86400 là số gì?
   TIMEOUT = 86400

   # ✅ Nên: ý nghĩa tự lộ ra
   SECONDS_PER_DAY = 24 * 60 * 60
   TIMEOUT = SECONDS_PER_DAY
   ```
10. Không gọi `os.getenv` ngay tại chỗ dùng. Gán giá trị vào một hằng số hoặc biến trước. Khi code cần nhiều giá trị môi trường, gom chúng vào một module cấu hình như `config.py`.

    ```python
    # ❌ Không nên: rải getenv khắp nơi, không validate, khó test
    def connect():
        return create_engine(os.getenv("DATABASE_URL"))

    # ✅ Nên: gom vào config.py, fail-fast nếu thiếu
    # config.py
    DATABASE_URL = os.environ["DATABASE_URL"]
    POOL_SIZE = int(os.getenv("POOL_SIZE", "5"))

    # db.py
    from config import DATABASE_URL
    def connect():
        return create_engine(DATABASE_URL)
    ```
11. Ưu tiên API mức cao hơn API mức thấp. Ví dụ: dùng `concurrent.futures.ThreadPoolExecutor` thay vì gọi `threading.Thread` trực tiếp.

    ```python
    # ❌ Không nên: tự quản lý Thread, dễ rò, khó lấy kết quả
    threads = [threading.Thread(target=work, args=(x,)) for x in items]
    for t in threads: t.start()
    for t in threads: t.join()

    # ✅ Nên: giới hạn số worker, gom được kết quả
    from concurrent.futures import ThreadPoolExecutor

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(work, items))
    ```
12. Khởi tạo mọi biến và hằng số trước khi dùng.
13. Đặt import ở đầu module. Dùng lazy import khi cần phá vòng lặp import, hoặc để trì hoãn một dependency nặng hay tùy chọn (giảm thời gian khởi động).

    ```python
    # ❌ Không nên: import rải trong hàm (khi không có lý do lazy rõ ràng)
    def parse(path):
        import json
        from pathlib import Path
        return json.loads(Path(path).read_text())

    # ✅ Nên
    import json
    from pathlib import Path

    def parse(path):
        return json.loads(Path(path).read_text())
    ```
14. Ưu tiên composition hơn inheritance. Chỉ dùng mixin khi nó thực sự phù hợp, không mặc định chọn mixin.

## Hiệu năng

1. Cải thiện thuật toán trước khi tính đến phần cứng hay kiến trúc. Làm cho code chạy nhanh trên một đơn vị xử lý trước đã.
2. Với việc I/O-bound như truy cập mạng hoặc hệ thống file, ưu tiên async. Nếu không dùng được async, dùng threading, hoặc green thread như greenlet hoặc gevent.
3. Với việc CPU-bound như tính toán ma trận, dùng multiprocessing. Từ Python 3.13 trở lên có thêm lựa chọn như bản free-threaded (no-GIL) và sub-interpreters (`concurrent.futures.InterpreterPoolExecutor`, từ 3.14). Dù dùng cách nào, số lượng thread, process hay interpreter tạo ra phải đoán định được và có giới hạn trên: tạo quá nhiều sẽ gây hại cho hệ thống (cạn kiệt tài nguyên, tranh chấp lịch biểu, chậm đi thay vì nhanh lên).
4. Không gọi hàm đồng bộ (sync) từ code async. Một lời gọi sync sẽ chặn event loop. Khi buộc phải gọi, đẩy nó sang thread bằng `asyncio.to_thread()` hoặc `loop.run_in_executor()`.

   ```python
   # ❌ Không nên: requests.get() chặn toàn bộ event loop
   async def fetch(url):
       return requests.get(url).json()

   # ✅ Nên: dùng client async ngay từ đầu
   async def fetch(url):
       async with httpx.AsyncClient() as client:
           resp = await client.get(url)
           return resp.json()

   # ✅ Nếu buộc phải gọi lib sync: đẩy sang thread
   async def fetch(url):
       return await asyncio.to_thread(lambda: requests.get(url).json())
   ```
5. Khi truyền dữ liệu giữa các thread, process hoặc async task, dùng kiểu dữ liệu riêng của runtime đó, như `Queue`, `Event` hoặc `Pipe`, để dữ liệu không rò rỉ.
6. Ưu tiên code có hành vi đoán định được.
7. Xử lý mọi exception bạn có thể lường trước. Khi phát triển, để các exception bất ngờ không bị bắt để còn sửa được nguyên nhân. Khi chạy production, bắt các exception bất ngờ và ghi log để truy vết và ứng dụng không bị sập.

   ```python
   # ❌ Không nên: nuốt mọi lỗi, giấu cả bug
   try:
       data = parse(payload)
   except Exception:
       data = None

   # ✅ Nên: bắt đúng loại đã lường trước, log nguyên nhân
   try:
       data = parse(payload)
   except (ValueError, KeyError) as exc:
       logger.warning("Payload không hợp lệ: %s", exc)
       data = None
   ```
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

  ```python
  print(f"Đã xử lý {n} bản ghi")       # ❌
  logger.info("Đã xử lý %d bản ghi", n)  # ✅
  ```

- Dùng `pathlib` thay cho `os.path` khi thao tác với đường dẫn.

  ```python
  full = os.path.join(os.path.dirname(__file__), "data", "in.csv")  # ❌
  full = Path(__file__).parent / "data" / "in.csv"                   # ✅
  ```

- Dùng f-string để định dạng chuỗi.

  ```python
  msg = "Xin chào " + name + ", bạn có " + str(n) + " tin"  # ❌
  msg = f"Xin chào {name}, bạn có {n} tin"                   # ✅
  ```

- Dùng context manager (`with`) để quản lý tài nguyên (file, kết nối, lock).

  ```python
  # ❌ Không nên: quên close khi có exception
  f = open("in.txt")
  data = f.read()
  f.close()

  # ✅ Nên
  with open("in.txt", encoding="utf-8") as f:
      data = f.read()
  ```

- Dùng `dataclass` hoặc pydantic cho cấu trúc dữ liệu thay vì dict tùy tiện.

  ```python
  # ❌ Không nên: không có kiểu, gõ sai key là lỗi runtime
  user = {"name": "An", "age": 30}

  # ✅ Nên
  from dataclasses import dataclass

  @dataclass(frozen=True, slots=True)
  class User:
      name: str
      age: int

  user = User(name="An", age=30)
  ```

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
