---
name: dockerfile-builder
description: >-
  Tạo Dockerfile multi-stage sẵn sàng cho production cho Python (uv), Vite React
  SPA, Next.js, và monorepo gộp Python+Vite. Dùng khi người dùng muốn viết, tạo
  hoặc tối ưu một Dockerfile, đóng gói (containerize/dockerize) một ứng dụng,
  hoặc nhắc tới Docker + uv, Vite, React, Next.js, nginx static hosting, hay
  multi-stage build. File SKILL.md này là một chỉ mục (index) — hãy đọc reference
  tương ứng và copy từ assets/ trước khi sinh Dockerfile.
license: MIT
compatibility: Cần Docker BuildKit cho cache mount; buildx cho multi-arch. Dự án Python cần uv (pyproject.toml + uv.lock). Next.js cần output standalone.
metadata:
  author: Nguyen Khac Thanh - <ask@nkthanh.dev>
  version: "0.2.0"
---

# Dockerfile Builder

Dockerfile có quan điểm rõ ràng, sẵn sàng cho production, cho bốn loại dự án.
File này là một **chỉ mục (index)** — hãy đọc reference của loại dự án đã chọn,
rồi bắt đầu từ template tương ứng trong `assets/`.

> **Đọc [references/common.md](references/common.md) trước tiên.** File này định
> nghĩa build metadata (`VERSION`, OCI labels), nguyên tắc multi-stage, mặc định
> bảo mật, caching, cách dùng phiên bản mới nhất, pin base image theo digest,
> dọn build tool khỏi runtime, HEALTHCHECK, build multi-arch, các bước kiểm chứng
> (hadolint + trivy), và file `.dockerignore` đi kèm bắt buộc.

## Khi nào áp dụng

Dùng skill này khi người dùng muốn:

- Tạo một `Dockerfile` mới cho dự án của họ
- Đóng gói (containerize/dockerize) một ứng dụng
- Tối ưu một Dockerfile sẵn có để giảm kích thước image hoặc build nhanh hơn
- Thiết lập nginx static hosting cho một Vite/React SPA
- Gộp một backend Python với một frontend Vite trong cùng một image

## Chọn loại dự án

| Loại | Dấu hiệu trong repo | Reference | Template |
| --- | --- | --- | --- |
| **python** | `pyproject.toml` + `uv.lock`, service/CLI Python | [references/python.md](references/python.md) | [assets/python.Dockerfile](assets/python.Dockerfile) |
| **vite-react** | Vite + React, output tĩnh `dist/`, không SSR | [references/vite-react.md](references/vite-react.md) | [assets/vite-react.Dockerfile](assets/vite-react.Dockerfile) |
| **nextjs** | Có dependency `next`, SSR/API routes/Server Actions | [references/nextjs.md](references/nextjs.md) | [assets/nextjs.Dockerfile](assets/nextjs.Dockerfile) |
| **python-vite-react-bundler** | `backend/` (uv) + `frontend/` (Vite), gộp 1 container | [references/python-vite-react-bundler.md](references/python-vite-react-bundler.md) | [assets/python-vite-react-bundler.Dockerfile](assets/python-vite-react-bundler.Dockerfile) |

Template dùng chung cho mọi loại: [assets/dockerignore](assets/dockerignore) →
copy thành `.dockerignore`.

Nếu chưa rõ loại dự án, hãy kiểm tra repo (`pyproject.toml`, `package.json`,
`next.config.*`, cấu trúc thư mục) và hỏi người dùng xác nhận trước khi viết.

## Quy trình

1. Đọc [references/common.md](references/common.md).
2. Mở reference và template cho loại dự án đã xác định.
3. **Xác nhận phiên bản mới nhất** của các công cụ/base image rồi cập nhật các
   `ARG` (xem mục "Dùng phiên bản mới nhất" trong common.md). Ghim phiên bản cụ thể,
   không dùng `latest`. Với image production, **pin thêm digest** cho mọi base
   image (xem mục "Pin base image theo digest").
4. Kiểm tra dự án của người dùng: entry point, port, đường dẫn monorepo, lockfile,
   `nginx.conf` hoặc `next.config` có sẵn.
5. Copy template vào thư mục gốc dự án (hoặc thư mục phù hợp) và chỉnh lại:
   - `CMD` / entry point
   - Port `EXPOSE`
   - `WORKDIR` và các đường dẫn `COPY` cho monorepo
   - `IMAGE_TITLE`, `IMAGE_AUTHORS`
   - Biến env lúc build (`VITE_*`, `NEXT_PUBLIC_*`)
6. **Thêm/giữ `HEALTHCHECK`** trỏ tới một endpoint thật (xem mục "Health check"
   trong common.md). Dùng runtime image đã có sẵn, đừng cài thêm `curl`/`wget`.
   **Dọn package manager/tool không cần** khỏi stage runtime (`pip`, `npm`,
   `corepack`, …) — chạy bước xoá dưới quyền root, trước `USER` (xem mục
   "Loại bỏ build tool khỏi runtime production").
7. Copy [assets/dockerignore](assets/dockerignore) thành `.dockerignore` ở thư mục
   gốc của build context; bỏ các phần không áp dụng (xem [common.md](references/common.md)).
8. Với **nextjs**: đảm bảo `output: "standalone"` trong `next.config`.
9. Với **vite-react**: copy [assets/nginx-spa.conf](assets/nginx-spa.conf) đặt cạnh
   Dockerfile (hoặc dùng nginx config của dự án).
10. **Kiểm chứng image**: lint bằng hadolint và scan image đã build bằng trivy
    (xem mục "Kiểm chứng image" trong common.md); sửa các cảnh báo có thể xử lý.
11. Cung cấp lệnh `docker build` (hoặc `docker buildx` kèm cờ multi-arch khi cần
    nhiều kiến trúc) với `--build-arg` cho version metadata.

## Yêu cầu kỹ thuật (bắt buộc)

1. **Multi-stage build** — tách riêng các stage deps, build và runtime.
2. **Image cuối tối giản** — không đưa compiler, uv hay Node vào stage runtime trừ
   khi chúng cần ở runtime.
3. **Pin base image theo digest** — với image production, ghim mọi base image theo
   digest bất biến (`@sha256:…`), không chỉ theo tag; đây là khuyến nghị bảo mật
   để build có thể tái lập và chống tag bị thay đổi ngầm (xem common reference).
4. **Dọn tool khỏi runtime production** — gỡ mọi package manager/tool không cần ở
   runtime khỏi stage cuối (`pip`, `uv`, `npm`, `pnpm`, `yarn`, …) để giảm bề mặt
   tấn công và hạn chế thiệt hại nếu bị xâm nhập (xem common reference).
5. **SPA (vite-react)** — stage cuối dùng **nginx** để phục vụ `dist/`.
6. **Build provenance** — mọi Dockerfile đều có `VERSION`, `BUILD_DATE`,
   `VCS_REF` và các `LABEL` OCI (xem common reference).
7. **Health check** — service chạy lâu dài phải khai báo `HEALTHCHECK`.
8. **Đã kiểm chứng** — Dockerfile chỉ coi là xong sau khi đã lint (hadolint) và
   scan bảo mật (trivy).
9. **Đơn giản** — ưu tiên các bước dễ đọc hơn là shell "thông minh"; chỉ chú thích
   ở chỗ mà lý do không hiển nhiên.

## So sánh nhanh

| Loại | Base cuối | Runtime | Port thường dùng |
| --- | --- | --- | --- |
| python | `python:*-slim` | entrypoint `.venv` | 8000 |
| vite-react | `nginx:alpine` | file tĩnh | 80 |
| nextjs | `node:*-slim` | `node server.js` (standalone) | 3000 |
| python-vite-react-bundler | `python:*-slim` | API + `/app/static` | 8000 |

## Tham khảo bên ngoài

- [uv — Using uv in Docker](https://docs.astral.sh/uv/guides/integration/docker/)
- [uv-docker-example](https://github.com/astral-sh/uv-docker-example)
- [Next.js with-docker example](https://github.com/vercel/next.js/tree/canary/examples/with-docker)
- [hadolint — Dockerfile linter](https://github.com/hadolint/hadolint)
- [trivy — container image scanner](https://github.com/aquasecurity/trivy)
- [Docker buildx — multi-platform builds](https://docs.docker.com/build/building/multi-platform/)
- [Agent Skills specification](https://agentskills.io/specification)
