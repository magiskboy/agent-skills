# Rust — Web API / service HTTP

Áp dụng sau các rule chung trong [SKILL.md](../SKILL.md). Dành cho service HTTP,
REST/JSON API, gRPC.

## Chọn framework

1. **[axum](https://docs.rs/axum)** là mặc định: xây trên `tokio` + `tower` +
   `hyper`, cộng đồng lớn, tích hợp tốt middleware qua Tower. Dùng nó trừ khi dự
   án có lý do khác.
2. **[actix-web](https://actix.rs)** khi cần hiệu năng cực cao hoặc đội đã quen —
   mô hình actor, trưởng thành.
3. **gRPC:** dùng [`tonic`](https://docs.rs/tonic) (cùng hệ `tokio`).
4. Đừng trộn nhiều web framework trong một service.

## Stack khuyến nghị (axum)

| Nhu cầu | Crate |
| --- | --- |
| Async runtime | `tokio` (feature `full` hoặc chọn lọc) |
| HTTP framework | `axum` |
| Middleware (timeout, trace, CORS, compression) | `tower`, `tower-http` |
| JSON / serialize | `serde`, `serde_json` |
| Database (async, compile-time checked SQL) | `sqlx` (hoặc `sea-orm`/`diesel` nếu cần ORM) |
| Lỗi | `thiserror` (kiểu lỗi domain) + map sang response |
| Observability | `tracing`, `tracing-subscriber` |
| Cấu hình | `config` hoặc `figment` + `serde` |
| OpenAPI (tùy chọn) | `utoipa` + `utoipa-swagger-ui` |
| Validate input | `validator` hoặc tự viết trong `TryFrom` |

## Quy tắc

1. **Cú pháp route axum 0.8**: path parameter dùng `{id}` và wildcard `{*rest}`
   (bản cũ dùng `:id` — không còn đúng). Trích bằng extractor `Path`:

   ```rust
   use axum::{Router, routing::get, extract::{Path, State}, Json};

   let app = Router::new()
       .route("/users", get(list_users).post(create_user))
       .route("/users/{id}", get(get_user))
       .with_state(state);

   async fn get_user(
       State(db): State<AppState>,
       Path(id): Path<u64>,
   ) -> Result<Json<User>, AppError> { /* ... */ }
   ```

2. **Chia sẻ trạng thái** qua `State` extractor và `.with_state(...)`, không dùng
   biến global/`lazy_static` cho pool DB hay config. Bọc tài nguyên dùng chung
   trong `Arc` (ví dụ `Arc<Pool>`); `State` thường là struct `Clone` rẻ.
3. **Handler trả `Result<T, AppError>`** với một kiểu lỗi app cài
   `IntoResponse`. Map lỗi domain → status code + body JSON ở một chỗ, đừng rải
   `unwrap()` khắp handler. Không để lộ chi tiết nội bộ (SQL, stack) ra response.
4. **DTO tách khỏi model domain / row DB.** Dùng struct `#[derive(Deserialize)]`
   cho request và `#[derive(Serialize)]` cho response; validate ngay tại biên
   (extractor hoặc `TryFrom`). Đừng serialize thẳng entity DB ra ngoài.
5. **Database**:
   - Ưu tiên `sqlx` với macro `query!`/`query_as!` để kiểm tra SQL lúc compile.
   - Tạo **một connection pool** lúc khởi động, đưa vào `State`; không mở kết nối
     mỗi request.
   - Quản lý migration bằng `sqlx migrate` (hoặc `refinery`/`sea-orm-migration`).
   - Đừng vội thêm ORM nặng khi `sqlx` thuần đã đủ.
6. **Middleware/Tower**: thêm `tower_http::trace::TraceLayer` (log request),
   `TimeoutLayer`, `CorsLayer`, `CompressionLayer`, giới hạn body
   (`RequestBodyLimitLayer`) qua `.layer(...)`. Thứ tự layer có ý nghĩa.
7. **Config từ môi trường/file**, nạp một lần lúc khởi động vào struct có kiểu;
   không gọi `std::env::var` rải rác trong handler. Không hardcode secret; đọc từ
   env/secret manager.
8. **Observability**: khởi tạo `tracing-subscriber` ở `main`, dùng
   `#[tracing::instrument]` cho handler/service quan trọng, log có cấu trúc
   (JSON ở production). Gắn request id.
9. **Graceful shutdown**: lắng nghe tín hiệu (SIGTERM/Ctrl-C) và dùng
   `axum::serve(...).with_graceful_shutdown(...)` để đóng kết nối sạch.
10. **Bảo mật**: validate và giới hạn mọi input (kích thước body, timeout, rate
    limit); dùng truy vấn tham số hóa (sqlx làm sẵn) để tránh SQL injection; set
    header bảo mật; không log dữ liệu nhạy cảm.
11. **Test**: test handler bằng cách gọi `Router` qua `tower::ServiceExt::oneshot`
    (không cần mở cổng thật); dùng DB test riêng hoặc testcontainers cho
    integration.
