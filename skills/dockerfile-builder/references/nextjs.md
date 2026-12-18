---
description: Hướng dẫn Dockerfile cho ứng dụng Next.js App Router — output standalone, build Node multi-stage, runner production tối giản.
---

# Dockerfile Next.js

Dùng reference này khi dự án là một **ứng dụng Next.js** cần đầy đủ tính năng
framework lúc runtime (SSR, API routes, Server Actions, v.v.).

Template: [assets/nextjs.Dockerfile](../assets/nextjs.Dockerfile)

## Khi nào dùng

- Có `next` trong dependencies của `package.json`
- Triển khai production dưới dạng một Node.js server (không phải static export)

## Cấu hình dự án bắt buộc

Dockerfile yêu cầu **`output: "standalone"`** trong `next.config.ts` (hoặc
`.js`/`.mjs`):

```typescript
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
};

export default nextConfig;
```

Thiếu dòng này thì `.next/standalone` sẽ không được sinh ra và stage runner sẽ
thất bại. Hãy nhắc người dùng thêm nó trước khi build.

## Kiến trúc

Dựa trên
[ví dụ with-docker chính thức](https://github.com/vercel/next.js/tree/canary/examples/with-docker):

```
dependencies (node)  →  npm ci / yarn / pnpm install (lockfile only)
builder (node)       →  copy source + node_modules, next build
runner (node slim)   →  copy .next/standalone + static + public
```

Output standalone chỉ trace những file cần ở runtime, giữ image nhỏ so với việc
copy toàn bộ `node_modules`.

## Nội dung stage runner

```dockerfile
COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
```

Chạy bằng user `node` (do các image Node chính thức cung cấp).

## Nhúng phiên bản lúc build

```dockerfile
ARG NEXT_PUBLIC_APP_VERSION
ENV NEXT_PUBLIC_APP_VERSION=$NEXT_PUBLIC_APP_VERSION
```

Đặt từ build arg `VERSION` dùng chung trong CI.

## Môi trường lúc runtime

```dockerfile
ENV NODE_ENV=production
ENV PORT=3000
ENV HOSTNAME="0.0.0.0"
```

Truyền secret và các giá trị theo môi trường qua `docker run -e` hoặc cấu hình của
orchestrator — đừng nhúng secret vào image.

## Điểm cần tuỳ chỉnh

| Placeholder | Default | Đổi khi |
| --- | --- | --- |
| `NODE_VERSION` | `22-slim` | Dự án cần một bản Node LTS cụ thể |
| `PORT` | `3000` | Nền tảng mong đợi một port khác |
| Monorepo | context ở gốc | Chỉnh `WORKDIR` và path copy |

## Phương án static export

Nếu người dùng chỉ cần static HTML export (`output: "export"`), họ **không** cần
template Node Next.js này — dùng mẫu nginx của [vite-react](vite-react.md) thay thế
(build bằng `next build` nhưng phục vụ `out/` qua nginx). Chỉ gợi ý điều này khi
người dùng xác nhận họ không cần SSR hay API routes.

## Kiểm chứng

```bash
docker build -t my-next-app .
docker run --rm -p 3000:3000 my-next-app
curl -s -o /dev/null -w "%{http_code}" http://localhost:3000
```

Xác nhận `output: "standalone"` đã được đặt và `server.js` khởi động được trong
runner.
