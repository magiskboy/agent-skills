---
description: Hướng dẫn Dockerfile cho dự án Python quản lý bằng uv — build multi-stage, cache dependency, và image runtime tối giản.
---

# Dockerfile Python (uv)

Dùng reference này khi dự án là một **ứng dụng Python quản lý bằng uv**
(`pyproject.toml` + `uv.lock` ở gốc dự án hoặc trong một thư mục con đã biết).

Template: [assets/python.Dockerfile](../assets/python.Dockerfile)

## Khi nào dùng

- FastAPI, Flask, Django, công cụ CLI, worker, hoặc bất kỳ service Python nào dùng uv.
- Dự án có `pyproject.toml` và tốt nhất là có `uv.lock` đã commit.

## Kiến trúc

Build hai stage theo
[mẫu non-editable install của uv](https://docs.astral.sh/uv/guides/integration/docker/#non-editable-installs):

```
builder (python slim + uv)  →  install deps + project into .venv
runner  (python slim)       →  copy .venv only, run app entrypoint
```

Stage runner **không** chứa uv, mã nguồn, hay build cache — chỉ có virtual
environment với một bản cài non-editable.

## Các cấu hình uv quan trọng

| Biến | Giá trị | Lý do |
| --- | --- | --- |
| `UV_COMPILE_BYTECODE` | `1` | Khởi động nguội nhanh hơn ở production |
| `UV_LINK_MODE` | `copy` | Bắt buộc khi dùng cache mount |
| `UV_NO_DEV` | `1` | Bỏ qua dev dependency |
| `UV_PYTHON_DOWNLOADS` | `0` | Dùng Python của base image; tránh tải thêm |

Cài uv bằng cách copy binary từ image distroless chính thức (nhớ pin phiên bản):

```dockerfile
COPY --from=ghcr.io/astral-sh/uv:0.11.21 /uv /uvx /bin/
```

## Chiến lược cache theo layer

1. Chỉ copy `pyproject.toml` + `uv.lock` (bind-mount trong `RUN`).
2. `uv sync --locked --no-install-project --no-editable` — cài dependency gián tiếp.
3. `COPY` mã nguồn ứng dụng.
4. `uv sync --locked --no-editable` — cài chính project.

Cách này phản ánh tối ưu hoá [intermediate layers](https://docs.astral.sh/uv/guides/integration/docker/#intermediate-layers)
trong tài liệu uv.

## Entrypoint

Ưu tiên gọi trực tiếp console script đã cài từ `.venv`:

```dockerfile
CMD ["/app/.venv/bin/my-app"]
```

Hoặc đặt `PATH` và dùng một module:

```dockerfile
ENV PATH="/app/.venv/bin:$PATH"
CMD ["python", "-m", "my_app"]
```

Điều chỉnh theo entry point thực tế của dự án (`[project.scripts]` trong
`pyproject.toml` hoặc lệnh chạy được ghi trong tài liệu).

## Điểm cần tuỳ chỉnh

| Placeholder | Default | Đổi khi |
| --- | --- | --- |
| `PYTHON_VERSION` | `3.12` | Dự án cần phiên bản Python khác |
| `UV_VERSION` | `0.11.21` | Pin cho khớp với uv cục bộ |
| `WORKDIR` | `/app` | Monorepo với backend nằm trong thư mục con |
| `CMD` | ví dụ `uvicorn` | Khớp với entry ASGI/WSGI/CLI thực tế |

## Monorepo / thư mục con

Nếu `pyproject.toml` nằm trong `backend/`:

- Đặt `WORKDIR /app/backend`
- Chỉnh path `COPY` cho các bind mount lockfile
- Giữ `.dockerignore` ở **gốc build context** (thường là gốc repo)

## Dự án workspace

Với uv workspace, dùng `--no-install-workspace` ở lần sync đầu và `--frozen` thay
cho `--locked` cho đến khi mọi thành viên workspace được copy. Xem
[tài liệu Docker cho uv workspace](https://docs.astral.sh/uv/guides/integration/docker/#intermediate-layers-in-workspaces).

## Kiểm chứng

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 my-app
```

Xác nhận service khởi động được, endpoint health phản hồi, và `docker inspect` hiển
thị các OCI label từ [common.md](common.md).
