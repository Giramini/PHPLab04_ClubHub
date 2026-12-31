# ClubHub: Sự kiện CLB sinh viên (PHPLab04)

ClubHub là trang web nhỏ để các câu lạc bộ đăng sự kiện và sinh viên đăng ký tham gia. Ứng dụng viết bằng PHP thuần theo kiến trúc MVC, có front controller và Router tự viết, không dùng framework và không cần Composer

| Thông tin | Nội dung |
|---|---|
| Sinh viên | Trần Minh Trí |
| MSSV | 23110119 |
| Lớp | 23TTH1B |
| Môn | PHP / Web Back End Fundamentals |
| Bài | PHPLab04, OOP MVC and Routing (Requirement) |

Bài làm phát triển từ source khung ClubHub (Starter TODO) do giảng viên cung cấp. Commit đầu tiên là source khung, các commit sau là phần hoàn thành TODO 01 đến TODO 07 và phần kiểm thử làm thêm

## 1. Chức năng

**Khách (chưa đăng nhập)**
* Xem trang chủ với 3 sự kiện sắp diễn ra gần nhất
* Tìm sự kiện theo tên hoặc địa điểm, lọc theo loại và thời gian, sắp xếp, phân trang 6 sự kiện mỗi trang
* Xem chi tiết sự kiện, số chỗ còn và giá từng loại vé
* Đăng ký tài khoản, đăng nhập

**Sinh viên (đã đăng nhập)**
* Chọn loại vé và đăng ký tham gia sự kiện
* Xem danh sách sự kiện của mình và giá đã trả
* Huỷ đăng ký của chính mình khi sự kiện chưa diễn ra

**Ban điều hành (admin)**
* Tạo, sửa, xoá sự kiện và upload ảnh bìa
* Xem danh sách người tham gia và tổng doanh thu vé

## 2. Yêu cầu môi trường

* XAMPP có PHP 8.1 trở lên
* MySQL hoặc MariaDB (có sẵn trong XAMPP)
* Apache bật `mod_rewrite` và cho phép `AllowOverride All` (mặc định của XAMPP)
* Python 3, chỉ cần khi chạy kiểm thử HTTP

## 3. Cài đặt và chạy

### Bước 1: Lấy source

Tải source về và đặt thư mục vào `htdocs` của XAMPP, ví dụ `htdocs/clubhub`

```
git clone https://github.com/Giramini/PHPLab04_ClubHub.git clubhub
```

### Bước 2: Tạo database

1. Mở XAMPP Control Panel, bấm Start ở Apache và MySQL
2. Mở `http://localhost/phpmyadmin`, chọn tab SQL
3. Dán toàn bộ nội dung file `database/schema.sql` rồi bấm Go

File này tạo database `clubhub`, 3 bảng và dữ liệu mẫu. Chạy lại file sẽ xoá dữ liệu cũ và đưa database về trạng thái ban đầu

### Bước 3: Tạo file cấu hình

1. Copy `config/config.example.php` thành `config/config.php`
2. Mở `config/config.php`, sửa `pass` nếu MySQL có mật khẩu, sửa `port` nếu không dùng cổng 3306

`config/config.php` nằm trong `.gitignore` nên không có trên GitHub

### Bước 4: Mở ứng dụng

**Cách 1: XAMPP.** Mở `http://localhost/clubhub/`. Nếu đặt source ở thư mục khác thì đổi URL theo tên thư mục, ví dụ `htdocs/PHPLab04/clubhub` thì mở `http://localhost/PHPLab04/clubhub/`

**Cách 2: PHP built in server.** Mở terminal trong thư mục source, chạy lệnh dưới rồi mở `http://localhost:8001`

```
php -S localhost:8001 -t public
```

## 4. Tài khoản mẫu

| Username | Mật khẩu | Vai trò |
|---|---|---|
| admin | Admin@123 | Ban điều hành |
| student | Student@123 | Sinh viên |
| binh | Student@123 | Sinh viên |

## 5. Dữ liệu mẫu

Ngày tổ chức tính theo `NOW()` nên dữ liệu luôn đúng dù import lúc nào

| ID | Sự kiện | Thời gian | Sức chứa | Giá gốc | Dùng để thử |
|---|---|---|---|---|---|
| 1 | Hackathon 24h | Sau 30 ngày | 60 | 100.000 đ | Đủ 3 loại vé |
| 2 | Giải bóng đá khoa CNTT | Sau 10 ngày | 40 | 50.000 đ | Vé sớm, vé nhóm |
| 3 | Đêm nhạc acoustic | Sau 3 ngày | 150 | 30.000 đ | Không có vé sớm |
| 4 | Ngày hội hiến máu | Sau 14 ngày | 200 | Miễn phí | Chỉ có vé thường |
| 5 | Workshop Git & GitHub | Sau 5 ngày | 2 | 20.000 đ | Đã hết chỗ |
| 6 | Giải cờ vua mở rộng | Sau 21 ngày | 32 | Miễn phí | Đăng ký rồi huỷ |
| 7 | Talkshow nghề nghiệp IT | 2 ngày trước | 100 | Miễn phí | Đã diễn ra |

## 6. Bảng route

| Method | URL | Controller@action | Quyền |
|---|---|---|---|
| GET | `/` | HomeController@index | Mọi người |
| GET | `/events` | EventController@index | Mọi người |
| GET | `/events/create` | EventController@create | Admin |
| POST | `/events` | EventController@store | Admin |
| GET | `/events/{id}` | EventController@show | Mọi người |
| GET | `/events/{id}/edit` | EventController@edit | Admin |
| POST | `/events/{id}` | EventController@update | Admin |
| POST | `/events/{id}/delete` | EventController@destroy | Admin |
| GET | `/events/{id}/attendees` | EventController@attendees | Admin |
| POST | `/events/{id}/register` | RegistrationController@store | Đã đăng nhập |
| GET | `/my-events` | RegistrationController@index | Đã đăng nhập |
| POST | `/registrations/{id}/cancel` | RegistrationController@cancel | Chủ lượt đăng ký |
| GET, POST | `/register` | AuthController@registerForm, register | Khách |
| GET, POST | `/login` | AuthController@loginForm, login | Khách |
| POST | `/logout` | AuthController@logout | Đã đăng nhập |

URL không khớp route nào trả 404. URL khớp nhưng sai method trả 405 kèm header `Allow`

## 7. Cấu trúc thư mục

```
clubhub/
    public/              thư mục duy nhất trình duyệt truy cập được
        index.php        front controller, nhận mọi request
        assets/          CSS
        uploads/events/  ảnh bìa sự kiện
    config/
        routes.php           bảng route
        config.example.php   cấu hình mẫu
    app/
        core/            Router, View, Controller, Model, Database, Auth, Csrf, Flash, helpers
        controllers/     Home, Event, Registration, Auth
        models/          Event, User (entity) và EventModel, RegistrationModel, UserModel
        services/        ImageUploader và tickets/ (các loại vé)
        views/           giao diện
    database/schema.sql  tạo bảng và dữ liệu mẫu
    sample-images/       ảnh dùng để thử upload
    tests/               kiểm thử
```

Luồng xử lý một request: trình duyệt gọi `public/index.php`, Router tìm route khớp, controller kiểm tra quyền rồi gọi model, cuối cùng view hiển thị kết quả

## 8. Loại vé

Mỗi loại vé là một class cài đặt interface `TicketPricing`. Class tự quyết định khi nào vé được áp dụng và giá bao nhiêu

| Class | Mã vé | Điều kiện áp dụng | Giá |
|---|---|---|---|
| StandardPricing | `standard` | Mọi sự kiện | Giá gốc |
| EarlyBirdPricing | `early` | Có thu phí và còn ít nhất 7 ngày | Giảm 20% |
| GroupPricing | `group` | Có thu phí và sức chứa từ 20 người | Giảm 10% |

Thêm loại vé mới:

1. Tạo class mới trong `app/services/tickets/`, khai báo `implements TicketPricing`
2. Thêm `new TenClass()` vào danh sách trong `Tickets::all()`

Không cần sửa controller, model hay view

## 9. Bảo mật và toàn vẹn dữ liệu

* Mọi URL đi qua `public/index.php`, không xem được `config/config.php` hay `database/schema.sql` từ trình duyệt
* Mọi thao tác ghi dữ liệu dùng POST kèm CSRF token, quyền được kiểm tra ở server
* SQL có dữ liệu người dùng đều dùng prepared statement, bộ lọc và sắp xếp dùng whitelist
* Mật khẩu lưu bằng `password_hash`, đăng nhập xong đổi session id
* Ảnh upload được kiểm tra dung lượng (tối đa 2 MB) và kiểu file thật (JPG, PNG, WEBP), sau đó đổi tên ngẫu nhiên
* Đăng ký sự kiện chạy trong transaction có `SELECT ... FOR UPDATE` nên không vượt sức chứa
* `UNIQUE(event_id, user_id)` chặn một người đăng ký hai lần
* `price_paid` lưu giá lúc đăng ký, admin đổi giá sau đó không ảnh hưởng doanh thu cũ

## 10. Kiểm thử

### Kiểm thử trên terminal

Không cần bật Apache hay MySQL

```
php tests/event_entity_check.php
php tests/ticket_pricing_check.php
```

| File | Nội dung | Kết quả |
|---|---|---|
| `event_entity_check.php` | Quy tắc của entity Event và dữ liệu form | 22 PASS |
| `ticket_pricing_check.php` | 3 loại vé và tính đa hình | 17 PASS |

Nếu Windows báo không tìm thấy lệnh `php`, dùng đường dẫn đầy đủ tới `php.exe` trong thư mục XAMPP

### Kiểm thử qua HTTP

Cần bật Apache và MySQL, và nên import lại `database/schema.sql` trước khi chạy

```
pip install requests beautifulsoup4
python tests/test_matrix.py http://localhost/clubhub
python tests/race_check.py http://localhost/clubhub
```

| File | Nội dung | Kết quả |
|---|---|---|
| `test_matrix.py` | 16 ca trong Test Data Matrix của đề | 16 PASS |
| `race_check.py` | Hai người cùng đăng ký chỗ cuối cùng | Chỉ 1 lượt được ghi |

Hai script gọi lệnh `mysql` để đọc database. Nếu lệnh này không có trong PATH, đặt đường dẫn trước khi chạy, ví dụ trên cmd:

```
set MYSQL=C:\xampp\mysql\bin\mysql.exe
```

## 11. Lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| Không kết nối được database | Kiểm tra MySQL đã Start, đã import `schema.sql`, `config.php` đúng mật khẩu và cổng |
| Trang chủ chạy nhưng các link khác báo 404 của Apache | Kiểm tra còn đủ file `.htaccess` ở thư mục gốc và trong `public/`, `mod_rewrite` đã bật |
| Trang không có CSS | Mở đúng URL thư mục gốc của project, không mở trực tiếp file trong `app/views` |
| Muốn đưa dữ liệu về ban đầu | Import lại `database/schema.sql` |
