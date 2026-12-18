# Rust — CLI tool

Áp dụng sau các rule chung trong [SKILL.md](../SKILL.md). Đúc kết từ các CLI Rust
được dùng rộng rãi (ripgrep, fd, bat, exa/eza, hyperfine).

## Stack khuyến nghị

| Nhu cầu | Crate |
| --- | --- |
| Parse argument | [`clap`](https://docs.rs/clap) (feature `derive`) |
| Lỗi trong binary | [`anyhow`](https://docs.rs/anyhow) (`+ .context(...)`) |
| Log/diagnostics | [`tracing`] + `tracing-subscriber`, hoặc `env_logger` |
| Thanh tiến trình | [`indicatif`] |
| Màu / style terminal | [`anstyle`]/`owo-colors` (tôn trọng `NO_COLOR`) |
| Lỗi đẹp cho người dùng | [`miette`] (tùy chọn) |
| Serialize config/output | `serde` (`serde_json`/`toml`) |
| Test CLI | [`assert_cmd`] + [`predicates`], snapshot bằng [`insta`] |

## Quy tắc

1. **Dùng `clap` với `derive`** để khai báo giao diện dòng lệnh bằng struct:

   ```rust
   use clap::Parser;

   /// Công cụ xử lý file.
   #[derive(Parser)]
   #[command(version, about, long_about = None)]
   struct Cli {
       /// File đầu vào
       path: std::path::PathBuf,
       /// In chi tiết
       #[arg(short, long)]
       verbose: bool,
   }

   fn main() -> anyhow::Result<()> {
       let cli = Cli::parse();
       run(&cli).map_err(|e| e.context("xử lý thất bại"))
   }
   ```

   Dùng `#[command(subcommand)]` + enum cho CLI nhiều lệnh con (kiểu `git`).
2. **`main` trả `anyhow::Result<()>`** để `?` lan truyền lỗi và tự in ra stderr
   với exit code khác 0. Dùng `.context(...)` để thông điệp lỗi có ngữ cảnh người
   dùng hiểu được, không lộ panic/stack.
3. **Tôn trọng quy ước Unix (nguyên tắc để CLI ghép nối được)**:
   - Kết quả bình thường ra **stdout**; log, cảnh báo, tiến trình ra **stderr**.
   - Trả **exit code** đúng: `0` thành công, khác `0` khi lỗi.
   - Hỗ trợ đọc từ **stdin** khi input là `-` hoặc không có file, để pipe được.
   - Không in màu/animation khi stdout không phải TTY; tôn trọng biến `NO_COLOR`.
4. **I/O có đệm (buffered)**: bọc stdout/stdin trong `BufWriter`/`BufReader`. In
   ra stdout không đệm trong vòng lặp lớn là nguyên nhân chậm kinh điển. Với
   output nhiều, khóa handle một lần (`io::stdout().lock()`).
5. **Xử lý SIGPIPE/broken pipe**: khi pipe tới `head` và nó đóng sớm, đừng panic —
   kết thúc êm. (Với output lớn, chú ý lỗi `BrokenPipe` khi flush.)
6. **Cấu hình theo thứ tự ưu tiên**: flag dòng lệnh > biến môi trường > file config
   > mặc định. Đặt file config/cache theo chuẩn nền tảng bằng [`directories`] thay
   vì hardcode `~/.config`.
7. **Giúp người dùng tự khám phá**: cung cấp `--help`/`--version` (clap lo sẵn),
   thông điệp lỗi gợi ý cách sửa. Cân nhắc sinh shell completion
   (`clap_complete`) và trang man (`clap_mangen`).
8. **Hiệu năng**: với CLI xử lý file/text lớn, đọc theo khối và xử lý bằng
   iterator; song song hóa bằng `rayon` khi việc độc lập (ripgrep nhanh nhờ I/O
   đệm + song song + regex tối ưu). Luôn benchmark (ví dụ `hyperfine`) trước khi
   tối ưu.
9. **Test như hộp đen**: dùng `assert_cmd` để chạy binary, kiểm stdout/stderr/exit
   code bằng `predicates`; dùng `insta` cho snapshot output. Tách logic lõi thành
   thư viện (`lib.rs`) để unit test nhanh, `main.rs` chỉ là lớp mỏng parse arg +
   gọi lib.
10. **Đóng gói/phát hành**: build static khi có thể để dễ phân phối (ví dụ target
    `*-musl` trên Linux); cung cấp binary qua GitHub Releases và/hoặc
    `cargo install`. Cân nhắc `cargo-dist` để tự động hóa release đa nền tảng.
