# Rust — Game / đồ họa thời gian thực

Áp dụng sau các rule chung trong [SKILL.md](../SKILL.md).

## Chọn engine / thư viện

1. **[Bevy](https://bevyengine.org)** là lựa chọn chính: engine 2D/3D data-driven
   dựa trên ECS, cộng đồng và số contributor rất lớn, phát triển nhanh. Dùng cho
   hầu hết game mới.
2. **[macroquad](https://docs.rs/macroquad)** / **[ggez](https://ggez.rs)** cho
   game 2D nhỏ, học tập, jam — API đơn giản, ít khái niệm hơn ECS.
3. **[wgpu](https://wgpu.rs)** khi cần tự viết lớp render (đồ họa thấp cấp,
   cross-platform, chuẩn WebGPU); kết hợp **[winit](https://docs.rs/winit)** cho
   cửa sổ/input.
4. **[Fyrox](https://fyrox.rs)** nếu muốn engine có scene editor tích hợp.

Lưu ý: hệ game Rust tiến hóa nhanh và hay có breaking change giữa các phiên bản
(nhất là Bevy). **Luôn theo phiên bản dự án đã ghim**, và khi viết code mới hãy
kiểm tra API của đúng phiên bản đó (ví dụ qua Context7 / docs.rs) thay vì theo
trí nhớ.

## Quy tắc chung cho game

1. **Cô lập game loop khỏi logic**: tách phần mô phỏng (update theo thời gian)
   khỏi phần render. Dùng delta-time (`dt`) để chuyển động độc lập framerate;
   cân nhắc fixed timestep cho vật lý/logic cần ổn định.
2. **Quản lý bộ nhớ cho vòng nóng**: tránh cấp phát trong mỗi frame. Tái dùng
   buffer, pool đối tượng, và cấu trúc dữ liệu liền mạch (contiguous) thân thiện
   với cache. Trong game, allocation mỗi frame là nguyên nhân giật phổ biến.
3. **Hạn chế `unwrap()` ở runtime game**: một panic làm sập cả game. Xử lý lỗi
   load asset/khởi tạo tường minh; panic (hoặc `expect` có thông điệp) chỉ cho
   lỗi lập trình lúc khởi động.
4. **Profile trước khi tối ưu**: đo frame time, tìm spike. Dùng tracing/profiler
   của engine. Đừng vi tối ưu mù.
5. **Asset bất đồng bộ**: load asset nền (async) để không chặn frame; hiện màn
   loading thay vì khựng.
6. Tổ chức dự án theo tính năng/hệ thống; tách data (component/asset) khỏi behavior
   (system) ngay cả khi không dùng ECS đầy đủ.

## Khi dùng Bevy (ECS)

1. **Cấu trúc ECS**:
   - **Component** = dữ liệu thuần: `#[derive(Component)] struct Velocity(Vec2);`
   - **System** = hàm nhận `Query`/`Res`/`Commands`, chứa logic.
   - **Resource** = trạng thái toàn cục dùng chung (`#[derive(Resource)]`).
   - Giữ component nhỏ và là dữ liệu; đừng nhét logic vào method của component.
2. **Đăng ký system qua schedule**, không tự viết loop:

   ```rust
   use bevy::prelude::*;

   fn main() {
       App::new()
           .add_plugins(DefaultPlugins)
           .insert_resource(Score(0))
           .add_systems(Startup, setup)                 // chạy một lần
           .add_systems(Update, (move_player, check_collisions).chain())
           .run();
   }

   #[derive(Component)]
   struct Player;

   fn move_player(mut q: Query<&mut Transform, With<Player>>, time: Res<Time>) {
       for mut t in &mut q {
           t.translation.x += 100.0 * time.delta_secs();
       }
   }
   ```

3. **Tổ chức code thành `Plugin`**: mỗi tính năng (ui, audio, enemy...) là một
   struct cài `Plugin` với `fn build(&self, app: &mut App)` đăng ký system/resource
   của nó; `main` chỉ `add_plugins(...)`. Đây là cách Bevy scale codebase.
4. **Lập lịch rõ ràng**: dùng `.chain()` cho thứ tự, `.in_set(...)` với
   `SystemSet` để nhóm, `.run_if(...)` cho điều kiện, và `States` cho trạng thái
   game (menu/playing/paused). Tránh phụ thuộc ngầm vào thứ tự chạy.
5. **Phản ứng sự kiện**: dùng observer (`app.add_observer(...)` / `commands...
   .observe(...)`) hoặc `Event` + `EventReader`/`EventWriter` thay vì poll thủ công.
6. **Dùng `Commands`** để spawn/despawn/chỉnh entity (áp dụng hoãn, an toàn), và
   `Query` với filter (`With`, `Without`, `Changed`) để chỉ lặp đúng tập cần.
7. **Dùng toán học của engine** (`Vec2`/`Vec3`/`Quat` từ `glam` qua prelude) thay
   vì tự viết.
8. Kiểm tra API theo đúng phiên bản Bevy của dự án — tên type và API hay đổi giữa
   các bản.
