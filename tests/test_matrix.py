"""Chạy Test Data Matrix T01-T16 của ClubHub qua HTTP và in kết quả

Cách chạy (cần: pip install requests beautifulsoup4):
    python tests/test_matrix.py                         # mặc định http://localhost/clubhub
    python tests/test_matrix.py http://localhost:8001   # nếu chạy bằng php -S
Nên import lại database/schema.sql trước khi chạy để dữ liệu đúng như ban đầu
Biến môi trường MYSQL: đường dẫn mysql client (XAMPP: C:\\xampp\\mysql\\bin\\mysql.exe)
"""
import os, re, sys, subprocess
import requests
from bs4 import BeautifulSoup

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost/clubhub"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "sample-images")
UPLOADS = os.path.join(ROOT, "public", "uploads", "events")
MYSQL = os.environ.get("MYSQL", "mysql")
results = []


def _utf8(r, *a, **k):
    r.encoding = "utf-8"


def sess():
    s = requests.Session()
    s.hooks["response"].append(_utf8)
    return s


def token(s, path):
    r = s.get(BASE + path)
    m = re.search(r'name="csrf_token" value="([0-9a-f]+)"', r.text)
    return m.group(1) if m else ""


def login(user, pw):
    s = sess()
    t = token(s, "/login")
    s.post(BASE + "/login", data={"csrf_token": t, "username": user, "password": pw}, allow_redirects=False)
    return s


def sql(q):
    out = subprocess.run([MYSQL, "--default-character-set=utf8mb4", "-uroot", "clubhub", "-N", "-e", q], capture_output=True, text=True)
    return out.stdout.strip()


def titles(html):
    soup = BeautifulSoup(html, "html.parser")
    return [h.get_text(strip=True) for h in soup.select(".card h3, .card h2, article h3")]


def flash(html):
    soup = BeautifulSoup(html, "html.parser")
    return " | ".join(a.get_text(" ", strip=True) for a in soup.select(".alert"))


def errs(html):
    soup = BeautifulSoup(html, "html.parser")
    return [p.get_text(strip=True) for p in soup.select("p.err")]


def rec(tid, action, expected, actual, ok):
    results.append({"id": tid, "action": action, "expected": expected, "actual": actual, "status": "PASS" if ok else "FAIL"})
    print(f"[{'PASS' if ok else 'FAIL'}] {tid}: {actual}")


guest = sess()

# T01
r = guest.get(BASE + "/events")
t = titles(r.text)
rec("T01", "GET /events", "Chỉ sự kiện sắp diễn ra", f"200, {len(t)} sự kiện, không có Talkshow (đã qua)",
    r.status_code == 200 and len(t) == 6 and not any("Talkshow" in x for x in t))
r2 = guest.get(BASE + "/events?when=all")
print("   when=all:", len(titles(r2.text)), "sự kiện (6/trang) ; trang 2:", titles(guest.get(BASE + "/events?when=all&page=2").text))

# T02
r = guest.get(BASE + "/events", params={"category": "sport", "when": "all"})
t = titles(r.text)
rec("T02", "GET /events?category=sport&when=all", "Chỉ sự kiện thể thao", f"200, {len(t)} sự kiện: {', '.join(t)}",
    len(t) == 2 and all(("bóng" in x or "cờ" in x) for x in t))

# T03
r = guest.get(BASE + "/events", params={"category": "x' OR 1=1"})
t = titles(r.text)
rec("T03", "GET /events?category=x' OR 1=1", "Bỏ qua bộ lọc lạ, không lỗi SQL",
    f"{r.status_code}, bộ lọc bị bỏ qua, hiện {len(t)} sự kiện sắp diễn ra, không lỗi",
    r.status_code == 200 and len(t) == 6 and "SQL" not in r.text)

# T04
a = guest.get(BASE + "/events/abc").status_code
b = guest.get(BASE + "/events/999").status_code
c = guest.get(BASE + "/events/0").status_code
rec("T04", "GET /events/abc, /events/999", "404", f"/events/abc → {a}, /events/999 → {b}, /events/0 → {c}", a == b == c == 404)

# T05
r = guest.get(BASE + "/events/1/delete")
rec("T05", "GET /events/1/delete", "405, Allow: POST", f"{r.status_code}, Allow: {r.headers.get('Allow')}",
    r.status_code == 405 and r.headers.get("Allow") == "POST")

student = login("student", "Student@123")
binh = login("binh", "Student@123")
admin = login("admin", "Admin@123")

# T06
a = student.get(BASE + "/events/create", allow_redirects=False).status_code
b = student.get(BASE + "/events/1/attendees", allow_redirects=False).status_code
g = guest.get(BASE + "/events/create", allow_redirects=False)
rec("T06", "Sinh viên GET /events/create, /events/1/attendees", "403",
    f"{a}, {b} (khách chưa đăng nhập → {g.status_code} về {g.headers.get('Location')})", a == b == 403 and g.status_code == 303)

# T07
t = token(admin, "/events/create")
r = admin.post(BASE + "/events", data={"csrf_token": t, "title": "Sự kiện thử", "description": "Mô tả thử đủ dài.",
                                        "category": "academic", "location": "Phòng A1", "start_at": "2025-01-01T08:00",
                                        "capacity": "0", "price": "-5"}, allow_redirects=False)
e = errs(r.text)
rec("T07", "Admin tạo sự kiện ngày quá khứ, sức chứa 0, giá -5", "422, lỗi dưới từng trường",
    f"{r.status_code}; lỗi: {' / '.join(e)}", r.status_code == 422 and len(e) == 3)

# T08
before = sql("SELECT COUNT(*) FROM events")
files_before = set(os.listdir(UPLOADS))
t = token(admin, "/events/create")
with open(os.path.join(IMG, "fake-image.jpg"), "rb") as f:
    r = admin.post(BASE + "/events", data={"csrf_token": t, "title": "Workshop ảnh giả", "description": "Thử upload file văn bản đổi đuôi.",
                                            "category": "art", "location": "Phòng B2", "start_at": "2027-03-01T08:00",
                                            "capacity": "30", "price": "0"},
                   files={"image": ("fake-image.jpg", f, "image/jpeg")}, allow_redirects=False)
files_after = set(os.listdir(UPLOADS))
rec("T08", "Upload fake-image.jpg", "Bị từ chối, không lưu file",
    f"{r.status_code}; lỗi: {' / '.join(errs(r.text))}; số sự kiện {before}→{sql('SELECT COUNT(*) FROM events')}; file mới: {len(files_after - files_before)}",
    r.status_code == 422 and before == sql("SELECT COUNT(*) FROM events") and files_after == files_before)

# T09
t = token(student, "/events/1")
r = student.post(BASE + "/events/1/register", data={"csrf_token": t, "ticket": "early"}, allow_redirects=False)
paid = sql("SELECT price_paid FROM registrations WHERE event_id=1 AND user_id=2")
rec("T09", "Student đăng ký vé sớm #1 (còn 30 ngày, 100.000 đ)", "Thành công, price_paid = 80.000",
    f"{r.status_code} → {r.headers.get('Location')}; price_paid = {paid}", r.status_code == 303 and paid == "80000")

# T10
t = token(student, "/events/3")
r = student.post(BASE + "/events/3/register", data={"csrf_token": t, "ticket": "early"})
cnt = sql("SELECT COUNT(*) FROM registrations WHERE event_id=3")
rec("T10", "POST ticket=early cho #3 (còn 3 ngày)", "Từ chối 'không áp dụng'", f"Flash: {flash(r.text)}; số đăng ký #3 = {cnt}",
    "không áp dụng" in flash(r.text) and cnt == "0")

# T11
t = token(student, "/events/1")
r = student.post(BASE + "/events/1/register", data={"csrf_token": t, "ticket": "standard"})
cnt = sql("SELECT COUNT(*) FROM registrations WHERE event_id=1 AND user_id=2")
rec("T11", "Đăng ký lần 2 cùng sự kiện #1", "Báo đã đăng ký, không có dòng mới", f"Flash: {flash(r.text)}; số dòng = {cnt}",
    "đã đăng ký" in flash(r.text) and cnt == "1")

# T12
t = token(student, "/events/5")
r1 = student.post(BASE + "/events/5/register", data={"csrf_token": t, "ticket": "standard"})
r2 = student.post(BASE + "/events/7/register", data={"csrf_token": t, "ticket": "standard"})
rec("T12", "Đăng ký #5 (đủ chỗ) / #7 (đã diễn ra)", "Báo hết chỗ / đã diễn ra",
    f"#5: {flash(r1.text)}; #7: {flash(r2.text)}",
    "hết chỗ" in flash(r1.text) and "đã diễn ra" in flash(r2.text))

# extra: group ticket for binh on football
t = token(binh, "/events/2")
binh.post(BASE + "/events/2/register", data={"csrf_token": t, "ticket": "group"})
t = token(student, "/events/2")
student.post(BASE + "/events/2/register", data={"csrf_token": t, "ticket": "group"})
print("   student vé nhóm #2:", sql("SELECT price_paid FROM registrations WHERE event_id=2 AND user_id=2"))

# T13
reg_a = sql("SELECT id FROM registrations WHERE event_id=1 AND user_id=2")
t = token(binh, "/my-events")
r = binh.post(BASE + f"/registrations/{reg_a}/cancel", data={"csrf_token": t}, allow_redirects=False)
still = sql(f"SELECT COUNT(*) FROM registrations WHERE id={reg_a}")
r404 = binh.post(BASE + "/registrations/9999/cancel", data={"csrf_token": t}, allow_redirects=False).status_code
rnocsrf = binh.post(BASE + f"/registrations/{reg_a}/cancel", data={}, allow_redirects=False).status_code
rec("T13", f"Bình POST /registrations/{reg_a}/cancel (của student)", "403",
    f"{r.status_code}; lượt đăng ký còn nguyên ({still}); id 9999 → {r404}; thiếu CSRF → {rnocsrf}",
    r.status_code == 403 and still == "1" and r404 == 404 and rnocsrf == 403)

# T14
t = token(admin, "/events/5/edit")
form = {"csrf_token": t, "title": "Workshop Git & GitHub cho người mới", "description": "Thực hành branch, pull request và giải quyết conflict.",
        "category": "academic", "location": "Phòng Lab 3",
        "start_at": sql("SELECT DATE_FORMAT(start_at,'%Y-%m-%dT%H:%i') FROM events WHERE id=5"), "capacity": "1", "price": "20000"}
r = admin.post(BASE + "/events/5", data=form, allow_redirects=False)
rec("T14", "Admin giảm capacity #5 xuống 1 (đã có 2)", "422 'không được nhỏ hơn…'",
    f"{r.status_code}; lỗi: {' / '.join(errs(r.text))}; capacity DB = {sql('SELECT capacity FROM events WHERE id=5')}",
    r.status_code == 422 and any("không được nhỏ hơn" in x for x in errs(r.text)))

# T15
t = token(admin, "/events/5")
r = admin.post(BASE + "/events/5/delete", data={"csrf_token": t})
rec("T15", "Admin xoá #5 (đã có 2 người)", "Từ chối, sự kiện còn nguyên",
    f"Flash: {flash(r.text)}; events #5 còn: {sql('SELECT COUNT(*) FROM events WHERE id=5')}",
    "Không thể xoá" in flash(r.text) and sql("SELECT COUNT(*) FROM events WHERE id=5") == "1")

# T16
r = guest.get(BASE + "/config/config.php")
r2 = guest.get(BASE + "/database/schema.sql")
rec("T16", "GET /config/config.php, /database/schema.sql ", "Không thấy nội dung file",
    f"{r.status_code}, {r2.status_code}; chứa 'pass' = {'pass' in r.text and 'db' in r.text and '=>' in r.text}",
    r.status_code == 404 and r2.status_code == 404 and "=>" not in r.text and "CREATE TABLE" not in r2.text)

print(sum(x["status"] == "PASS" for x in results), "/", len(results), "PASS")
