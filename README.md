# ClubHub — Sự kiện CLB sinh viên (PHPLab04)

Ứng dụng PHP thuần theo kiến trúc **MVC + Front controller + Router tự viết** (không framework, không Composer)
Khách xem sự kiện; sinh viên đăng ký tài khoản, chọn loại vé và đăng ký / huỷ; admin tạo, sửa, xoá sự kiện
và xem người tham gia kèm doanh thu vé. Giá vé tính bằng đa hình qua interface `TicketPricing`

- Sinh viên: Trần Minh Trí — MSSV 23110119 — Lớp 23TTH1B
- Môn: PHP / Web Back-end Fundamentals — PHPLab04 (Requirement)

## Yêu cầu
PHP ≥ 8.1 (dùng `readonly`, `match`, `str_starts_with`) và MySQL/MariaDB (XAMPP 8.1+)

## Cách chạy
1. Tạo database: phpMyAdmin → tab SQL → dán toàn bộ `database/schema.sql` → Go
   (hoặc `mysql -u root --default-character-set=utf8mb4 < database/schema.sql`). File tạo database `clubhub` và dữ liệu mẫu theo `NOW()`
2. Cấu hình: copy `config/config.example.php` thành `config/config.php`, sửa phần `db` nếu MySQL có mật khẩu
   hoặc khác cổng 3306. `config/config.php` nằm trong `.gitignore`, không có trên GitHub
3. Chạy một trong hai cách:
   - `php -S localhost:8001 -t public` → http://localhost:8001
   - copy cả thư mục vào `htdocs/clubhub` → http://localhost/clubhub/ (file `.htaccess` gốc chuyển mọi request vào `public/`)

Tài khoản mẫu: `admin / Admin@123` (admin), `student / Student@123` và `binh / Student@123` (user)

## Kiểm thử trên terminal
```
php tests/event_entity_check.php      # encapsulation + validation của entity Event
php tests/ticket_pricing_check.php    # 3 class TicketPricing và đa hình
```

Kiểm thử qua HTTP (cần Python, `pip install requests beautifulsoup4`, import lại schema.sql trước khi chạy):
```
python tests/test_matrix.py     # 16 ca Test Data Matrix, mặc định http://localhost/clubhub
python tests/race_check.py      # hai người cùng đăng ký chỗ cuối cùng
```
Nếu lệnh `mysql` không có trong PATH thì đặt biến môi trường `MYSQL=C:\xampp\mysql\bin\mysql.exe`

## Cấu trúc
```
public/            web root duy nhất: index.php (front controller), .htaccess, assets/, uploads/events/
config/            routes.php (bảng route), config.example.php
app/core/          Router, View, Controller, Model, Database, Auth, Csrf, Flash, helpers
app/models/        Event, User (entity) + EventModel, RegistrationModel, UserModel
app/controllers/   Home, Event, Registration, Auth
app/services/      ImageUploader, tickets/ (TicketPricing + Standard/EarlyBird/Group + Tickets)
app/views/         layouts, home, events, registrations, auth, errors
database/          schema.sql
tests/             kiểm thử entity và loại vé
```

## Thêm loại vé mới
Viết một class `implements TicketPricing` trong `app/services/tickets/` và thêm `new TenClass()` vào
`Tickets::all()`. Không cần sửa controller, model hay view
