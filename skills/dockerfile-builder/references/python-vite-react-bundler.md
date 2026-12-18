---
description: Hướng dẫn Dockerfile cho monorepo có backend Python (uv) và frontend Vite React gộp chung vào một image container duy nhất.
---

# Dockerfile Python + Vite React Bundler

Dùng reference này khi **một container duy nhất** phục vụ cả một API Python và một
Vite React SPA đã build sẵn. Cấu trúc điển hình:

```
project/
├── backend/           # uv Python project (FastAPI, etc.)
│   ├── pyproject.toml
│   ├── uv.lock
│   └── app/
│       └── main.py    # serves /api + static files
└── frontend/          # Vite React SPA
    ├── package.json
    └── src/
```

Template: [assets/python-vite-react-bundler.Dockerfile](../assets/python-vite-react-bundler.Dockerfile)

## Khi nào dùng

- Backend Python phục vụ frontend đã build dưới dạng file tĩnh (ví dụ mount
  `StaticFiles` tại `/` hoặc `/assets`)
- Người dùng muốn một image, một process — không tách riêng container nginx + API
- Các lời gọi API của frontend dùng path tương đối (`/api/...`) được app Python proxy

## Kiến trúc

Build ba stage:

```
frontend-builder (node)  →  build Vite → dist/
python-builder (uv)      →  uv sync --no-editable → .venv
runner (python slim)     →  .venv + static files, run Python server
```

```
┌─────────────────────────────────────┐
│  runner (python:3.12-slim)          │
│  ├── /app/.venv/                    │
│  └── /app/static/  ← frontend dist  │
│       CMD → uvicorn / gunicorn       │
└─────────────────────────────────────┘
```

## Đích đến của file tĩnh

Template copy output build của Vite vào `/app/static/`. App Python phải phục vụ
thư mục này:

**Ví dụ FastAPI:**

```python
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI()
app.mount("/assets", StaticFiles(directory="static/assets"), name="assets")

@app.get("/{full_path:path}")
async def spa(full_path: str):
  # Return index.html for client-side routes
  return FileResponse("static/index.html")
```

Điều chỉnh các mount path cho khớp với cấu hình `base` của Vite và thiết lập phục
vụ file tĩnh sẵn có của dự án.

## URL API của frontend

Với triển khai gộp, ưu tiên URL API **tương đối** trong frontend:

```typescript
const api = import.meta.env.VITE_API_URL ?? "/api";
```

Đặt `VITE_API_URL=/api` lúc build (hoặc bỏ qua nó) để cùng một image hoạt động
sau bất kỳ host nào.

## Điểm cần tuỳ chỉnh

| Placeholder | Default | Đổi khi |
| --- | --- | --- |
| `BACKEND_DIR` | `backend` | Gốc Python nằm ở nơi khác |
| `FRONTEND_DIR` | `frontend` | Gốc frontend nằm ở nơi khác |
| `STATIC_DIR` | `/app/static` | Backend mong đợi một path khác |
| `CMD` | ví dụ `uvicorn` | Khớp với entry ASGI thực tế |

## Phương án thay thế: tách container

Nếu người dùng muốn scale độc lập hoặc dùng nginx cho SPA, **đừng** dùng template
này — sinh các Dockerfile riêng theo [python.md](python.md) và
[vite-react.md](vite-react.md) cộng với một `docker-compose.yaml`.

## Kiểm chứng

```bash
docker build -t my-bundled-app .
docker run --rm -p 8000:8000 my-bundled-app
```

- `curl http://localhost:8000/` trả về HTML của SPA
- `curl http://localhost:8000/api/health` (hoặc tương đương) trả về phản hồi API
- Điều hướng phía client hoạt động sau khi trang đã tải
