---
description: Quy ước Dockerfile dùng chung cho mọi loại dự án — build metadata, labels, nguyên tắc multi-stage, và .dockerignore.
---

# Quy ước Dockerfile dùng chung

Áp dụng các quy tắc này cho **mọi** Dockerfile mà skill này tạo ra, bất kể loại
dự án.

## Nguyên tắc thiết kế

1. **Mặc định multi-stage.** Tách riêng việc cài dependency, compile/build và
   runtime thành các stage khác nhau. Chỉ copy vào image cuối những artifact cần
   ở runtime.
2. **Giảm tối đa kích thước image cuối.** Dùng base `slim`/`alpine` ở chỗ phù hợp;
   không copy build tool, mã nguồn hay cache vào stage runner trừ khi chúng cần ở
   runtime.
3. **Giữ Dockerfile dễ đọc.** Ưu tiên tên stage rõ ràng, chú thích ngắn giải thích
   *lý do*, và các bước tuần tự thay vì những dòng shell "thông minh".
4. **Pin phiên bản công cụ.** Pin tag base image, `uv` và phiên bản Node qua `ARG`
   ở đầu file để việc nâng cấp chỉ là thay đổi một dòng.

## Dùng phiên bản mới nhất

Các `ARG` phiên bản trong template (`PYTHON_VERSION`, `NODE_VERSION`,
`UV_VERSION`, tag base image) là **ảnh chụp đã pin và sẽ lỗi thời theo thời
gian**. Trước khi viết Dockerfile, hãy xác nhận phiên bản ổn định mới nhất cho
từng công cụ và cập nhật `ARG` tương ứng — pin một phiên bản cụ thể, đừng bao giờ
dùng `latest`.

| Công cụ | Nơi kiểm tra phiên bản ổn định mới nhất |
| --- | --- |
| Python base image | [hub.docker.com/_/python/tags](https://hub.docker.com/_/python/tags) (ưu tiên `-slim`/`-trixie`) |
| Node base image | [hub.docker.com/_/node/tags](https://hub.docker.com/_/node/tags) (ưu tiên LTS `-slim`/`-alpine`) |
| nginx base image | [hub.docker.com/_/nginx/tags](https://hub.docker.com/_/nginx/tags) |
| uv | [github.com/astral-sh/uv/releases](https://github.com/astral-sh/uv/releases) |
| hadolint | [github.com/hadolint/hadolint/releases](https://github.com/hadolint/hadolint/releases) |
| trivy | [github.com/aquasecurity/trivy/releases](https://github.com/aquasecurity/trivy/releases) |

Kiểm tra nhanh từ shell (cần có mạng):

```bash
# Latest uv release tag
curl -fsSL https://api.github.com/repos/astral-sh/uv/releases/latest | grep -oE '"tag_name": *"[^"]+"'
# Latest hadolint release tag
curl -fsSL https://api.github.com/repos/hadolint/hadolint/releases/latest | grep -oE '"tag_name": *"[^"]+"'
```

Nếu môi trường không có mạng, hãy giữ các giá trị default đã pin và nói cho người
dùng biết họ nên tự xác minh các phiên bản có còn mới không.

## Pin base image theo digest

Một tag như `python:3.12-slim-trixie` là **mutable (có thể đổi)** — cùng một tag
có thể trỏ tới nội dung image khác nhau theo thời gian. Với image production,
cộng đồng bảo mật khuyến nghị pin mỗi base image theo **digest bất biến**
(`@sha256:…`) để mọi lần build đều dùng chính xác từng byte cùng một base, và một
tag bị giả mạo hoặc bị cập nhật ngầm không thể lọt vào. Giữ tag dễ đọc bên cạnh
digest; digest mới là thứ Docker thực thi.

```dockerfile
# Tag + digest: readable AND reproducible
FROM python:3.12-slim-trixie@sha256:<digest> AS builder
```

Với các `ARG` phiên bản trong template, thêm một `ARG` digest đi kèm mỗi image:

```dockerfile
ARG PYTHON_VERSION=3.12
ARG PYTHON_DIGEST=sha256:<digest>
FROM python:${PYTHON_VERSION}-slim-trixie@${PYTHON_DIGEST} AS builder
```

Lấy digest hiện tại của một tag:

```bash
docker pull python:3.12-slim-trixie
docker inspect --format='{{index .RepoDigests 0}}' python:3.12-slim-trixie
# Alternative, without pulling:
docker buildx imagetools inspect python:3.12-slim-trixie --format '{{.Manifest.Digest}}'
```

Quy tắc:

- Pin **mọi** base image (mỗi `FROM`), bao gồm cả các stage build trung gian và
  các tool image dạng `COPY --from=…` (ví dụ `ghcr.io/astral-sh/uv`).
- Lấy lại và cập nhật digest **mỗi khi bạn đổi tag** — một digest cũ pin vào tag
  cũ sẽ vô hiệu hoá việc nâng cấp phiên bản. Các công cụ như Renovate hoặc
  Dependabot có thể tự cập nhật cặp tag+digest.
- Nếu không lấy được digest (không truy cập được registry), hãy dùng tạm tag chính
  xác và nói cho người dùng biết cần thêm digest trước khi đưa lên production.

## Build metadata (bắt buộc)

Mọi Dockerfile phải khai báo build argument và OCI label để image mang theo thông
tin provenance của lần build tạo ra nó.

```dockerfile
# syntax=docker/dockerfile:1

# --- Build metadata (set via --build-arg or CI) ---
ARG VERSION=dev
ARG BUILD_DATE
ARG VCS_REF
ARG IMAGE_AUTHORS="Your Name <you@example.com>"

LABEL org.opencontainers.image.title="my-app" \
      org.opencontainers.image.description="Short description of the service" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.created="${BUILD_DATE}" \
      org.opencontainers.image.revision="${VCS_REF}" \
      org.opencontainers.image.authors="${IMAGE_AUTHORS}"
```

**Ví dụ build trong CI:**

```bash
docker build \
  --build-arg VERSION="$(git describe --tags --always)" \
  --build-arg BUILD_DATE="$(date -u +'%Y-%m-%dT%H:%M:%SZ')" \
  --build-arg VCS_REF="$(git rev-parse --short HEAD)" \
  --build-arg IMAGE_AUTHORS="Your Name <you@example.com>" \
  -t my-app:latest .
```

Khai báo lại `ARG VERSION` (và mọi arg khác dùng trong `ENV` hoặc `RUN`) trong mỗi
stage cần đến — phạm vi của `ARG` không được giữ qua các dòng `FROM`.

Nhúng phiên bản vào ứng dụng khi stack hỗ trợ:

| Stack | Cơ chế |
| --- | --- |
| Vite | `ARG VITE_APP_VERSION` → `ENV VITE_APP_VERSION=$VITE_APP_VERSION` trước `npm run build` |
| Next.js | `ARG NEXT_PUBLIC_APP_VERSION` trước `npm run build` |
| Python | `ENV APP_VERSION=$VERSION` trong stage runner |

## Đặt tên stage multi-stage

Dùng các alias stage có ý nghĩa mô tả:

| Alias stage | Mục đích |
| --- | --- |
| `dependencies` | Chỉ cài dependency theo lockfile (tối đa hoá layer cache) |
| `builder` | Compile / build artifact của ứng dụng |
| `runner` | Runtime production tối giản |

Với SPA phục vụ bởi nginx, stage cuối thường là `runner` dựa trên `nginx:alpine`.

## Mặc định bảo mật

- Chạy bằng user **non-root** ở stage cuối khi base image cho phép.
- Đặt `ENV PYTHONUNBUFFERED=1` cho service Python.
- Đặt `ENV NODE_ENV=production` cho stage build và runtime của Node.
- Không cài dev dependency vào image production.

## Loại bỏ build tool khỏi runtime production

Multi-stage build vốn đã giữ compiler và SDK ra khỏi image cuối, nhưng **các base
image ngôn ngữ vẫn kèm sẵn package manager** mà ứng dụng khi chạy không cần đến:
`python:*-slim` có `pip`, còn `node:*-slim` có `npm` (cùng các shim
`corepack`/`yarn`/`pnpm`). Bất cứ thứ gì tồn tại trong runtime đều là bề mặt tấn
công — một package manager cho phép kẻ tấn công đã có code execution tải và cài
mã tuỳ ý, đồng thời bản thân nó cũng mang theo CVE. Hãy gỡ khỏi **stage runner**
mọi công cụ không cần ở runtime.

| Loại | Vốn đã không có (chỉ ở stage build) | Gỡ khỏi runner |
| --- | --- | --- |
| python | `uv` | `pip` hệ thống (app chạy từ `.venv`, vốn không có pip) |
| nextjs | `yarn`/`pnpm` (corepack, chỉ dùng lúc build) | `npm`, `npx`, `corepack` |
| vite-react | node, npm, yarn, pnpm | không cần gỡ gì — `nginx:alpine` không có package manager |
| python-vite-react-bundler | `uv`, node, npm, yarn, pnpm | `pip` hệ thống |

```dockerfile
# python runner — drop pip (and friends); the venv on PATH is untouched
RUN rm -rf /usr/local/bin/pip /usr/local/bin/pip[0-9]* \
    /usr/local/lib/python*/ensurepip \
    /usr/local/lib/python*/site-packages/pip \
    /usr/local/lib/python*/site-packages/pip-*.dist-info \
    /usr/local/lib/python*/site-packages/setuptools \
    /usr/local/lib/python*/site-packages/setuptools-*.dist-info
```

```dockerfile
# node runner — standalone server needs only the node binary
RUN rm -rf /usr/local/bin/npm /usr/local/bin/npx /usr/local/bin/corepack \
    /usr/local/lib/node_modules
```

Chạy các bước dọn dẹp này dưới quyền **root, trước `USER …`**. Đừng gỡ những công
cụ mà runtime thực sự gọi đến (kiểm tra `CMD`/entrypoint và mọi script khởi động
trước). Các probe health-check trong template chỉ dùng runtime của ngôn ngữ
(`python -c`, `node -e`) hoặc BusyBox, nên việc gỡ package manager không làm hỏng
chúng.

## Health check (bắt buộc)

Mọi image service chạy lâu dài phải khai báo `HEALTHCHECK` để orchestrator
(Docker, Compose, Swarm, Kubernetes qua image) biết được khi nào container thực
sự sẵn sàng, chứ không chỉ đã khởi động. Ưu tiên một probe dùng runtime mà image
**đã có sẵn** — đừng cài `curl`/`wget` chỉ để phục vụ health check.

| Loại | Cơ chế probe | Endpoint |
| --- | --- | --- |
| python / bundler | `python -c` với `urllib.request` của stdlib | route `/health` của app |
| vite-react (nginx) | BusyBox `wget -q -O /dev/null` (có sẵn trong `nginx:alpine`) | `/health` trong `nginx-spa.conf` |
| nextjs (node) | `node -e` với `fetch()` toàn cục (Node 18+) | `/` hoặc một route `/api/health` |

```dockerfile
# python / bundler — no extra package needed
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD python -c "import sys,urllib.request; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/health', timeout=2).status == 200 else 1)" \
    || exit 1
```

Tinh chỉnh các cờ theo từng service: tăng `--start-period` cho ứng dụng khởi động
chậm (migration, nạp model), và trỏ probe tới một endpoint thật, nhẹ. Template giả
định có endpoint `/health` — hãy thêm nó vào app hoặc đổi path.

## Caching

Dùng BuildKit cache mount cho package manager:

```dockerfile
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked
```

```dockerfile
RUN --mount=type=cache,target=/root/.npm \
    npm ci
```

Bật BuildKit: `DOCKER_BUILDKIT=1 docker build ...`

## Build đa kiến trúc (multi-arch)

Build cho cả `amd64` và `arm64` (Apple Silicon, AWS Graviton, CI hiện đại) bằng
`docker buildx`. Giữ Dockerfile trung lập về kiến trúc: dựa vào manifest multi-arch
của base image, tránh hardcode một platform trong `FROM`, và khi tải một binary
(ví dụ một linter lúc build), hãy xác định kiến trúc từ các build arg
`TARGETARCH`/`TARGETPLATFORM` mà BuildKit cung cấp.

```bash
# One-time: a builder that supports multiple platforms
docker buildx create --name multi --use

# Build and push a multi-arch image in one pass
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  --build-arg VERSION="$(git describe --tags --always)" \
  --build-arg BUILD_DATE="$(date -u +'%Y-%m-%dT%H:%M:%SZ')" \
  --build-arg VCS_REF="$(git rev-parse --short HEAD)" \
  -t my-app:latest \
  --push .
```

Lưu ý:

- Một image multi-arch không thể `--load` vào Docker daemon cục bộ; hãy `--push`
  lên registry, hoặc build một platform duy nhất với `--load` để test cục bộ.
- Build giả lập (ví dụ `arm64` trên host `amd64`) dùng QEMU và rất chậm; ưu tiên
  runner native cho từng kiến trúc trong CI khi cần tốc độ.
- Khi một stage tải binary theo platform, dùng `ARG TARGETARCH` và ánh xạ nó
  (`amd64`→`x86_64`, `arm64`→`aarch64`) thay vì mặc định một kiến trúc.

## Kiểm chứng image

Hãy coi một Dockerfile vừa sinh ra là chưa hoàn tất cho đến khi đã được **lint**
và **scan**. Chạy các bước này sau khi viết Dockerfile; báo cáo phát hiện cho người
dùng và sửa những cái có thể xử lý.

### 1. Lint bằng hadolint

Ưu tiên **container image** hadolint chính thức (không cần cài, luôn mới):

```bash
docker run --rm -i hadolint/hadolint < Dockerfile
```

Nếu **không có container runtime** (không có Docker/Podman), hãy tải binary
hadolint từ GitHub release của nó và chạy trực tiếp. Xác định phiên bản mới nhất và
asset đúng cho OS/arch:

```bash
# Resolve latest version
HADOLINT_VERSION="$(curl -fsSL https://api.github.com/repos/hadolint/hadolint/releases/latest \
  | grep -oE '"tag_name": *"[^"]+"' | grep -oE 'v[0-9.]+')"

# Map the OS/arch to the release asset name. The asset names are:
#   hadolint-Linux-x86_64  hadolint-Linux-arm64
#   hadolint-Darwin-x86_64 (macOS; runs under Rosetta on Apple Silicon)
#   hadolint-Windows-x86_64.exe
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64)        ASSET=hadolint-Linux-x86_64 ;;
  Linux-aarch64|Linux-arm64) ASSET=hadolint-Linux-arm64 ;;
  Darwin-*)            ASSET=hadolint-Darwin-x86_64 ;;
  *) echo "Unsupported platform; see releases page" && exit 1 ;;
esac

curl -fsSL -o /tmp/hadolint \
  "https://github.com/hadolint/hadolint/releases/download/${HADOLINT_VERSION}/${ASSET}"
chmod +x /tmp/hadolint
/tmp/hadolint Dockerfile
```

Xử lý các cảnh báo thực sự (package `apt` không pin, thiếu `--no-install-recommends`,
quoting trong shell, v.v.). Chỉ tắt một rule bằng chú thích inline có lý do rõ ràng
`# hadolint ignore=DLxxxx`.

### 2. Scan lỗ hổng bằng trivy

Scan trên **image đã build** (build trước, rồi scan tag). Ưu tiên container image
của trivy; dùng binary từ GitHub release nếu không có container runtime.

```bash
# Build, then scan — fail only on fixable HIGH/CRITICAL issues
docker build -t my-app:scan .

docker run --rm \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v "${HOME}/.cache/trivy:/root/.cache/" \
  aquasec/trivy:latest image \
    --severity HIGH,CRITICAL \
    --ignore-unfixed \
    --exit-code 1 \
    my-app:scan
```

- `--ignore-unfixed` tránh nhiễu từ các lỗ hổng chưa có bản vá.
- `--exit-code 1` khiến CI fail khi có phát hiện; bỏ cờ này nếu chỉ chạy để tham
  khảo.
- Sửa phát hiện bằng cách nâng tag base image (phần lớn CVE đến từ base) hoặc
  dependency gây lỗi, rồi build và scan lại.
- Không có container runtime? Cài binary trivy từ
  [trang releases](https://github.com/aquasecurity/trivy/releases) và chạy
  `trivy image --severity HIGH,CRITICAL --ignore-unfixed my-app:scan`.

## `.dockerignore` (file đi kèm bắt buộc)

Luôn tạo hoặc cập nhật `.dockerignore` ở **gốc build context của Docker** (cùng cấp
hoặc trên `Dockerfile`). Bắt đầu từ template của skill:

**[assets/dockerignore](../assets/dockerignore)** → copy thành `.dockerignore` trong
dự án, rồi bỏ các phần không áp dụng.

| Loại dự án | Các phần cần có trong `.dockerignore` |
| --- | --- |
| python | Version control, Python/uv, Environment, IDE |
| vite-react | Version control, Node/frontend, Environment, IDE |
| nextjs | Version control, Node/frontend, Environment, IDE |
| python-vite-react-bundler | Tất cả các phần trên (các pattern `**/` bao phủ monorepo) |

**Quy tắc quan trọng:**

- **`.venv` phải được ignore** (dùng `**/.venv` trong monorepo) — virtualenv phụ
  thuộc nền tảng và phải được tạo bên trong image. Xem
  [hướng dẫn uv Docker](https://docs.astral.sh/uv/guides/integration/docker/).
- **`node_modules`, `dist`, `.next`, `out` phải được ignore** — chúng được build
  lại trong image; copy từ host phá vỡ tính tái lập và làm hỏng layer cache.
- **Không bao giờ đưa file `.env`** chứa secret vào — truyền cấu hình runtime qua
  env var của orchestrator hoặc secret được mount.

## Checklist quy trình

Khi viết Dockerfile cho một dự án của người dùng:

1. Xác định loại dự án (xem chỉ mục trong `SKILL.md`).
2. Đọc `references/<type>.md` tương ứng.
3. Xác nhận phiên bản công cụ/base-image hiện tại và cập nhật các `ARG` (xem mục
   **Dùng phiên bản mới nhất**). Với production, pin thêm digest cho mỗi base image
   (xem mục **Pin base image theo digest**).
4. Bắt đầu từ `assets/<type>.Dockerfile` và chỉnh path, lệnh, port cho đúng dự án
   thực tế.
5. Áp dụng khối build metadata trong file này.
6. Thêm/giữ `HEALTHCHECK` trỏ tới một endpoint thật (xem mục **Health check**), và
   gỡ các package manager không cần khỏi runner (xem mục
   **Loại bỏ build tool khỏi runtime production**).
7. Copy [assets/dockerignore](../assets/dockerignore) thành `.dockerignore` và bỏ
   các phần không dùng.
8. Báo cho người dùng mọi thay đổi cấu hình cần thiết (ví dụ `output: "standalone"`
   cho Next.js).
9. Lint bằng hadolint và scan image đã build bằng trivy (xem mục
   **Kiểm chứng image**); sửa các phát hiện có thể xử lý.
10. Đưa ra lệnh `docker build` / `docker buildx`, kèm cờ multi-arch khi người dùng
    nhắm tới nhiều hơn một platform.

## Tham khảo

- [Agent Skills specification](https://agentskills.io/specification)
- [uv — Using uv in Docker](https://docs.astral.sh/uv/guides/integration/docker/)
- [OCI image annotations](https://github.com/opencontainers/image-spec/blob/main/annotations.md)
