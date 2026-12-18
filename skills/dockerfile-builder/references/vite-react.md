---
description: Hướng dẫn Dockerfile cho Vite + React SPA — stage build bằng Node và runner nginx phục vụ file tĩnh.
---

# Dockerfile Vite + React

Dùng reference này khi dự án là một **React SPA chạy bằng Vite** và build ra file
tĩnh (`dist/`).

Template: [assets/vite-react.Dockerfile](../assets/vite-react.Dockerfile)  
Nginx config: [assets/nginx-spa.conf](../assets/nginx-spa.conf)

## Khi nào dùng

- `vite.config.ts` / `vite.config.js` với React
- `npm run build` (hoặc `pnpm` / `yarn`) tạo ra thư mục `dist/`
- Không render phía server lúc runtime — static hosting là đủ

## Kiến trúc

```
dependencies (node)  →  install node_modules from lockfile
builder (node)       →  npm run build → dist/
runner (nginx:alpine)→  copy dist/ + nginx config, serve on port 80
```

Image cuối **chỉ** chứa nginx và file tĩnh — không có runtime Node.js.

## Routing SPA trong nginx

Ứng dụng single-page cần fallback về `index.html` cho các route phía client. Dùng
file đi kèm [assets/nginx-spa.conf](../assets/nginx-spa.conf):

```nginx
location / {
    try_files $uri $uri/ /index.html;
}
```

Copy nó trong Dockerfile:

```dockerfile
COPY assets/nginx-spa.conf /etc/nginx/conf.d/default.conf
```

Nếu dự án đã có `nginx.conf` riêng, hãy ưu tiên dùng file của dự án.

## Biến môi trường lúc build

Vite chỉ expose các biến có tiền tố `VITE_`. Truyền chúng dưới dạng build arg:

```dockerfile
ARG VITE_API_URL
ARG VITE_APP_VERSION
ENV VITE_API_URL=$VITE_API_URL
ENV VITE_APP_VERSION=$VITE_APP_VERSION
```

Đặt `VITE_APP_VERSION` từ build arg `VERSION` dùng chung để bundle build ra nhúng
thông tin release.

## Phát hiện package manager

Template tự động phát hiện lockfile (`package-lock.json`, `yarn.lock`,
`pnpm-lock.yaml`). Khớp với lockfile có trong dự án — không trộn lẫn các manager.

## Điểm cần tuỳ chỉnh

| Placeholder | Default | Đổi khi |
| --- | --- | --- |
| `NODE_VERSION` | `22-alpine` | Dự án cần một bản Node LTS cụ thể |
| `NGINX_VERSION` | `alpine` | Pin nginx để tuân thủ yêu cầu |
| Thư mục output build | `dist` | `build.outDir` của Vite được tuỳ chỉnh |
| `EXPOSE` | `80` | Đứng sau reverse proxy trên port khác |

## Proxy API (tuỳ chọn)

Nếu SPA gọi một backend API và bạn muốn nginx proxy (same-origin), thêm một block
`location /api/` trong nginx config. Với backend triển khai riêng, hãy cấu hình
`VITE_API_URL` thay vì vậy — đừng proxy trừ khi người dùng yêu cầu.

## Kiểm chứng

```bash
docker build \
  --build-arg VERSION=1.0.0 \
  --build-arg VITE_APP_VERSION=1.0.0 \
  -t my-spa .
docker run --rm -p 8080:80 my-spa
```

Mở `http://localhost:8080`, xác nhận asset tải được, và các route phía client vẫn
hoạt động khi refresh.
