# Rust — WebAssembly (WASM)

Áp dụng sau các rule chung trong [SKILL.md](../SKILL.md). WASM có hai nhánh rất
khác nhau: **chạy trong trình duyệt** (web) và **chạy ngoài trình duyệt**
(plugin, serverless, edge, sandbox). Xác định nhánh trước khi chọn công cụ.

## Nhánh 1 — WASM trong trình duyệt

### Nền tảng

1. **[`wasm-bindgen`](https://docs.rs/wasm-bindgen)** là nền: cầu nối Rust ↔
   JavaScript/DOM. **[`web-sys`]** và **[`js-sys`]** cho binding Web API và kiểu
   JS. **[`wasm-bindgen-futures`]** để nối `Future` của Rust với `Promise`.
2. **Build tool**:
   - [`trunk`](https://trunkrs.dev) cho app frontend (bundle HTML/CSS/WASM, dev
     server, hot reload) — mặc định cho app SPA.
   - [`wasm-pack`](https://rustwasm.github.io/wasm-pack/) khi xuất ra một npm
     package để nhúng vào dự án JS/TS sẵn có.
3. **Framework UI** (nếu làm app, không chỉ thư viện):
   - [`Leptos`](https://docs.rs/leptos) — reactive mịn (fine-grained), hỗ trợ SSR
     + hydration, cộng đồng năng động.
   - [`Dioxus`](https://dioxuslabs.com) — kiểu React, đa nền tảng (web/desktop/mobile).
   - [`Yew`](https://yew.rs) — kiểu component/Elm, trưởng thành.
   - Thư viện render/canvas thuần có thể dùng `web-sys` trực tiếp.

### Quy tắc

1. **Giảm kích thước binary** (quan trọng vì tải qua mạng):
   - `[profile.release] opt-level = "z"` (hoặc `"s"`), `lto = true`,
     `codegen-units = 1`, `panic = "abort"`.
   - Chạy `wasm-opt` (gói trong `binaryen`; trunk/wasm-pack gọi được) để tối ưu thêm.
   - Bật `console_error_panic_hook` **chỉ ở dev/debug** để panic hiện ở console;
     tắt ở release để khỏi phình binary.
   - Tránh kéo thư viện nặng; bật `default-features = false`.
2. **Không gọi code blocking.** Trình duyệt chạy đơn luồng trên main thread; việc
   async (fetch, timer) đi qua `wasm-bindgen-futures` và `Future`. Việc CPU nặng
   đẩy sang Web Worker.
3. Nhiều thứ của std không hoạt động trên target `wasm32-unknown-unknown`: thread
   thật, filesystem, thời gian hệ thống theo cách thông thường, mạng socket. Dùng
   Web API qua `web-sys` thay thế; lấy thời gian qua `js_sys::Date` hoặc
   `performance.now()`.
4. Chú thích hàm xuất ra JS bằng `#[wasm_bindgen]`; giữ bề mặt FFI nhỏ và dùng
   kiểu đơn giản (số, chuỗi, `Vec<u8>`) — chuyển struct phức tạp qua `serde` +
   `serde-wasm-bindgen`.
5. Reactive framework (ví dụ Leptos 0.8+): tạo state bằng `signal(initial)` →
   `(ReadSignal, WriteSignal)` hoặc `RwSignal::new(...)`; đọc `.get()`, ghi
   `.set()`/`.update()`. Dùng `use leptos::prelude::*`. Các hàm `create_*` cũ đã
   deprecated — dùng API mới.
6. **Test**: dùng `wasm-bindgen-test` để chạy test trong trình duyệt/Node headless;
   logic thuần tách ra để test bằng `cargo test` native cho nhanh.

## Nhánh 2 — WASM ngoài trình duyệt (WASI / plugin / edge)

1. Target: `wasm32-wasip1` (hoặc `wasip2`) cho chương trình dùng WASI (file, env,
   thời gian qua chuẩn WASI). `wasm32-unknown-unknown` cho module nhúng thuần tính
   toán.
2. **Runtime nhúng**: [`wasmtime`](https://docs.rs/wasmtime) (Bytecode Alliance,
   chuẩn mực) hoặc `wasmer`. Dùng để chạy plugin/sandbox trong một app host Rust.
3. **Component Model / WIT**: khi làm plugin có giao diện rõ ràng, định nghĩa
   interface bằng WIT và dùng [`wit-bindgen`](https://docs.rs/wit-bindgen) để sinh
   binding — đây là hướng chuẩn hóa cho thành phần WASM.
4. Tận dụng tính **cô lập** của WASM: cấp quyền tối thiểu cho module (chỉ những
   host function cần thiết), đặt giới hạn bộ nhớ và nhiên liệu (fuel) để module
   không treo host.
5. Cùng nguyên tắc kích thước/không-blocking như nhánh trình duyệt vẫn áp dụng.
