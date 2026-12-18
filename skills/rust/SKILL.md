---
name: rust
description: >-
  Quy ước viết Rust hiệu quả về phong cách, an toàn, lỗi, hiệu năng, async, công
  cụ và lựa chọn crate — đúc kết từ Rust API Guidelines, Clippy, và các dự án
  thực tế nhiều contributor (tokio, axum, ripgrep, clap, Bevy, Leptos). Dùng khi
  viết, review hoặc refactor Rust, hoặc khi người dùng hỏi về ownership,
  borrow checker, lifetime, trait, error handling (Result, thiserror, anyhow),
  unsafe, async/tokio, cargo, clippy, rustfmt, edition 2024, hay chọn crate.
  Có reference riêng cho từng loại dự án: web API, WebAssembly (WASM), game,
  và CLI tool. Nếu dự án đã ghim phiên bản hoặc chọn sẵn công cụ/crate, theo
  cấu hình đó. Vietnamese triggers: "quy tắc viết Rust", "viết Rust", "chuẩn
  Rust", "code Rust hiệu quả", "lỗi Rust", "async Rust".
license: MIT
allowed-tools: Bash(cargo:*) Bash(rustup:*) Bash(rustc:*) Bash(git:*) Read Edit Write Grep Glob
metadata:
  author: Nguyen Khac Thanh - <ask@nkthanh.dev>
  version: "0.0.1"
---

# Rust

Quy ước viết Rust hiệu quả, an toàn và dễ bảo trì. File này là các **rule
chung** áp dụng cho mọi dự án Rust. Với từng loại dự án đặc thù, đọc thêm
reference tương ứng:

| Loại dự án | Reference |
| --- | --- |
| Web API / service HTTP | [references/web-api.md](references/web-api.md) |
| WebAssembly (web frontend và non-web) | [references/wasm.md](references/wasm.md) |
| Game / đồ họa thời gian thực | [references/game.md](references/game.md) |
| CLI tool | [references/cli.md](references/cli.md) |

> Nguyên tắc nền: để **trình biên dịch và công cụ** làm việc nặng. `cargo fmt`
> quyết định định dạng, `cargo clippy` quyết định style, kiểu dữ liệu diễn đạt
> bất biến (invariant). Đừng tranh luận những gì công cụ đã chốt.

## Quy tắc viết code

1. Dùng **edition mới nhất** mà dự án cho phép (hiện là 2024); nếu dự án đã ghim
   edition hoặc phiên bản Rust (`rust-version` trong `Cargo.toml`, `rust-toolchain.toml`),
   theo đúng cấu hình đó.
2. Định dạng bằng `rustfmt` (`cargo fmt`), dùng mặc định. Không định dạng thủ
   công, không chỉnh để "đẹp theo ý mình".
3. Bật `cargo clippy` và sửa hết cảnh báo. Trong CI chạy
   `cargo clippy --all-targets --all-features -- -D warnings`. Chỉ `#[allow(...)]`
   một lint tại phạm vi hẹp nhất có thể, kèm comment lý do.
4. Đặt tên theo [Rust API Guidelines](https://rust-lang.github.io/api-guidelines/) (RFC 430):
   - Module, hàm, method, biến, macro: `snake_case`
   - Type, trait, enum variant: `PascalCase`
   - Hằng số và static: `UPPER_SNAKE_CASE`
   - Type parameter: một chữ in hoa (`T`, `K`, `V`) hoặc `PascalCase` ngắn
   - Hàm chuyển đổi: `as_` (mượn, rẻ), `to_` (sao chép, tốn), `into_` (tiêu thụ `self`)
5. Viết doc comment `///` cho mọi public item; dùng `//!` cho doc mức module/crate.
   Trong doc nên có ví dụ dạng doctest (`cargo test` chạy được chúng) và nêu rõ
   khi nào hàm `panic!`, trả `Err`, hay có hành vi `unsafe`.
6. Dùng `//` cho comment giải thích *tại sao*, không mô tả lại *cái gì* code đã
   nói rõ. Khi một điều kiện rẽ nhánh phức tạp, tách ra biến `let` có tên rõ ràng.
7. **Không `unwrap()` / `expect()` / `panic!` trong code thư viện hay đường dẫn
   xử lý bình thường.** Trả `Result` hoặc `Option` để caller quyết định. `unwrap`
   chỉ chấp nhận trong test, prototype, hay khi bất biến đã được chứng minh — và
   khi đó dùng `expect("lý do tại sao điều này không thể xảy ra")`.
8. Lan truyền lỗi bằng toán tử `?`. Định nghĩa `From` giữa các kiểu lỗi (hoặc để
   `thiserror` sinh) để `?` tự chuyển đổi.
9. Ưu tiên biểu thức hơn câu lệnh: `let x = if ... { a } else { b };`,
   `match`, và `let ... else` cho early return. Tránh biến `mut` không cần thiết.
10. Dùng `match` / `if let` / `let else` để khai thác enum và `Option`/`Result`.
    Xử lý mọi variant một cách tường minh; tránh nhánh `_ => {}` nuốt mất case mới.
11. Khai báo kiểu ở biên public cho rõ ràng; để kiểu được suy diễn trong thân hàm
    khi nó hiển nhiên.
12. Tổ chức module theo tính năng. Dùng `mod.rs` hoặc file cùng tên thư mục nhất
    quán trong một crate. Khai báo `pub` có chủ đích — mặc định private, chỉ mở ra
    những gì là API thực sự. Dùng `pub(crate)` cho nội bộ crate.
13. Import ở đầu file, gom nhóm (std, crate ngoài, crate nội bộ). Tránh glob
    `use foo::*` trừ prelude có chủ đích.
14. Không `clone()` để "cho qua" borrow checker. Trước hết hãy mượn (`&`, `&mut`),
    điều chỉnh lifetime hoặc cấu trúc dữ liệu. Chỉ `clone` khi thực sự cần một bản
    sao, và biết cái giá của nó.

## An toàn và `unsafe`

1. Viết Rust an toàn (safe) theo mặc định. **Chỉ dùng `unsafe` khi không còn cách
   an toàn** và lợi ích (thường là hiệu năng hoặc FFI) là rõ ràng, đo được.
2. Mỗi khối `unsafe` phải có comment `// SAFETY:` nêu bất biến mà caller/khối này
   phải giữ để nó đúng.
3. Giữ `unsafe` trong phạm vi nhỏ nhất và bọc lại sau một API an toàn, sao cho
   không có đầu vào an toàn nào từ bên ngoài phá được bất biến.
4. Trong dự án đòi hỏi độ tin cậy cao, cân nhắc `#![forbid(unsafe_code)]` ở mức
   crate và chỉ gỡ ở crate hạ tầng thực sự cần.
5. Kiểm thử phần `unsafe` bằng Miri (`cargo +nightly miri test`) để bắt undefined
   behavior.

## Xử lý lỗi

1. **Thư viện (library crate):** định nghĩa kiểu lỗi riêng bằng
   [`thiserror`](https://docs.rs/thiserror). Lỗi là một phần API, nên nó cần cụ
   thể, cài `std::error::Error`, và cho caller phân biệt được các trường hợp.
2. **Ứng dụng (binary):** dùng [`anyhow`](https://docs.rs/anyhow) (hoặc `eyre`)
   với `anyhow::Result<T>`. Thêm ngữ cảnh bằng `.context("...")` tại mỗi tầng để
   thông điệp lỗi truy được nguồn gốc.
3. Không dùng `String` làm kiểu lỗi, không "nuốt" lỗi bằng `let _ = ...` hay
   `.ok()` trừ khi thực sự có chủ đích (kèm comment).
4. Phân biệt lỗi *có thể khôi phục* (dùng `Result`) với *lập trình sai / bất biến
   bị phá* (dùng `panic!`/`assert!`). Không dùng panic để điều khiển luồng.
5. Tránh `.unwrap()` trên `Option`/`Result` từ input ngoài (file, mạng, env,
   người dùng). Đó là nguồn panic phổ biến nhất.

## Hiệu năng

1. Cải thiện thuật toán và cấu trúc dữ liệu trước khi nghĩ đến vi tối ưu. Đo bằng
   `cargo bench` (Criterion) hoặc profiler; đừng đoán.
2. Hiểu chi phí sở hữu: truyền `&str` thay vì `String`, `&[T]` thay vì `&Vec<T>`,
   `&T` thay vì `T` khi chỉ cần đọc. Nhận `impl AsRef<str>` / `impl Into<String>`
   ở biên API khi phù hợp.
3. Tránh cấp phát (allocation) thừa trong vòng nóng: tái dùng buffer, dùng
   iterator thay vì tạo `Vec` trung gian, `Cow<'_, T>` khi lúc mượn lúc sở hữu.
4. Iterator là zero-cost và thường nhanh bằng vòng lặp tay mà rõ hơn — ưu tiên
   `.iter().map().filter().collect()` hơn là tự quản index.
5. Chọn collection đúng: `Vec` cho tuần tự, `HashMap`/`HashSet` cho tra cứu
   (cân nhắc `ahash`/`FxHashMap` khi không cần chống DoS), `BTreeMap` khi cần thứ tự.
   `reserve`/`with_capacity` khi biết trước kích thước.
6. Với concurrency: ưu tiên message passing (channel) và kiểu bất biến. Khi chia
   sẻ trạng thái, dùng `Arc<Mutex<T>>` / `Arc<RwLock<T>>`; giữ critical section
   ngắn. Dùng [`rayon`](https://docs.rs/rayon) cho song song hóa dữ liệu
   CPU-bound (`par_iter`).
7. Build release có đo đạc. Khi cần, chỉnh profile:
   `[profile.release] lto = "thin"`, `codegen-units = 1`, `panic = "abort"` (cho
   binary không cần unwind). Luôn benchmark lại sau khi đổi.
8. Mọi vòng lặp và đệ quy phải có điều kiện dừng rõ ràng và giới hạn trên dự đoán
   được. Giới hạn kích thước collection nhận từ ngoài để tránh phình bộ nhớ.

## Thiết kế API và kiến trúc

1. Bắt đầu đơn giản. Đừng thêm generic, trait, hay abstraction mà bài toán hiện
   tại chưa cần.
2. **Dùng type system để diễn đạt bất biến** ("make illegal states
   unrepresentable"): newtype (`struct UserId(u64)`), enum cho trạng thái hữu
   hạn, `NonZeroU32`, builder cho cấu hình nhiều tùy chọn. Đừng dùng `bool`/`String`
   trần khi một enum nói rõ hơn.
3. Ưu tiên **composition hơn inheritance** (Rust không có kế thừa): gộp dữ liệu
   qua struct, chia sẻ hành vi qua trait.
4. Chọn giữa static và dynamic dispatch có chủ đích: generic `fn f<T: Trait>` /
   `impl Trait` (nhanh, sinh mã nhiều) hơn `dyn Trait` (gọn mã, linh hoạt, có
   vtable). Dùng `Box<dyn Trait>` khi cần lưu nhiều kiểu khác nhau cùng chỗ.
5. Cài các trait chuẩn khi hợp lý: `Debug` (gần như luôn luôn), `Clone`,
   `PartialEq`/`Eq`, `Default`, `Hash`, và `From`/`TryFrom` cho chuyển đổi. Theo
   quy ước C-COMMON-TRAITS của API Guidelines.
6. Giữ hàm nhận đối số tổng quát (`&str`, `&[T]`, `impl IntoIterator`) và trả về
   kiểu cụ thể. Trả `impl Iterator` thay vì `Vec` khi caller có thể không cần cấp
   phát.
7. Với phần không trạng thái, ưu tiên hàm thuần. Với phần có trạng thái, khoanh
   vùng trạng thái rõ ràng và cân nhắc kỹ quyền sở hữu trước khi thiết kế.
8. Thiết kế cho test: tách I/O khỏi logic, nhận dependency qua tham số/trait để
   mock được.

## Async

1. Chỉ dùng async khi bài toán **I/O-bound và nhiều kết nối đồng thời** (mạng,
   server). Việc CPU-bound dùng thread / `rayon`; việc đơn giản tuần tự dùng code
   đồng bộ cho gọn.
2. Chọn một runtime và nhất quán: [`tokio`](https://docs.rs/tokio) là mặc định
   của hệ sinh thái (axum, tonic, sqlx, reqwest...). Đừng trộn nhiều runtime.
3. **Không gọi hàm blocking trong code async** — nó chặn cả executor thread. Dùng
   `tokio::task::spawn_blocking` cho việc blocking/CPU nặng; dùng API async cho
   I/O.
4. Không giữ lock đồng bộ (`std::sync::Mutex`) qua một `.await`. Nếu phải giữ
   trạng thái qua await point, dùng `tokio::sync::Mutex`, nhưng tốt hơn là thu hẹp
   scope để không cần.
5. Dùng kiểu đồng bộ hóa của runtime (`tokio::sync::{mpsc, oneshot, RwLock}`) khi
   truyền dữ liệu giữa task. Hủy task đúng cách và cân nhắc graceful shutdown.
6. Giới hạn số task/kết nối đồng thời (semaphore, pool, `buffer_unordered`) để
   không cạn tài nguyên.

## Công cụ

Theo công cụ dự án đã dùng. Nếu chưa có cấu hình, dùng bộ dưới đây:

1. **`rustup`** quản lý toolchain; ghim bằng `rust-toolchain.toml` để cả nhóm và
   CI dùng cùng phiên bản.
2. **Cargo** cho build, test, chạy, quản lý dependency. Commit `Cargo.lock` cho
   binary (bắt buộc), cân nhắc với library.
3. **`cargo fmt`** (rustfmt) và **`cargo clippy`** là cổng chất lượng bắt buộc.
4. **`cargo test`** cho test (gồm cả doctest). Cân nhắc
   [`cargo-nextest`](https://nexte.st/) cho bộ test lớn (nhanh hơn, output gọn).
5. **`rust-analyzer`** cho IDE.
6. Workspace đa crate: dùng `[workspace]` với `resolver = "2"` (mặc định từ
   edition 2021) và khai báo dependency dùng chung ở `[workspace.dependencies]`.
7. Hữu ích: `cargo-audit`/`cargo-deny` (lỗ hổng, license), `cargo-machete` (dep
   thừa), `cargo-watch`/`bacon` (chạy lại khi lưu), `criterion` (benchmark).
8. CI chạy tối thiểu: `cargo fmt --check`, `cargo clippy -- -D warnings`,
   `cargo test` trên các target cần hỗ trợ; thêm `cargo audit` cho bảo mật.

## Testing

1. Unit test đặt trong `#[cfg(test)] mod tests` cùng file với code (truy cập được
   private). Integration test đặt ở `tests/` (dùng crate như người ngoài).
2. Đặt tên test mô tả hành vi. Một test kiểm một thứ. Dùng `assert_eq!` /
   `assert!` với thông điệp rõ.
3. Viết doctest cho ví dụ trong doc — chúng vừa là tài liệu vừa là test.
4. Cân nhắc property-based testing ([`proptest`]/[`quickcheck`]) cho logic thuần,
   và snapshot testing ([`insta`]) cho output phức tạp.
5. Benchmark bằng Criterion khi hiệu năng là yêu cầu; để kết quả nói thay vì đoán.

## Dependency

1. Tối giản. Mỗi dependency là bề mặt bảo trì, build time và rủi ro bảo mật. Ưu
   tiên std và crate nhỏ, được bảo trì tốt.
2. Dùng các crate nền tảng đã thành chuẩn: `serde` (serialize/deserialize),
   `tokio` (async runtime), `thiserror`/`anyhow` (lỗi), `tracing`
   (log/observability có cấu trúc), `clap` (CLI), `rayon` (song song dữ liệu).
3. Bật `features` có chủ đích; dùng `default-features = false` rồi thêm đúng thứ
   cần để giảm build và bề mặt.
4. Dùng semver range hợp lý và kiểm tra bằng `cargo-audit`/`cargo-deny` định kỳ.
