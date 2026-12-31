"""Hai sinh viên cùng đăng ký chỗ cuối cùng của một sự kiện (tình huống 2.4)

Cách chạy: python tests/race_check.py [base_url]   (mặc định http://localhost/clubhub)
Script tạo tạm một sự kiện sức chứa 1, gửi 2 request đăng ký cùng lúc, đếm số lượt được ghi rồi xoá sự kiện
"""
import os, sys, threading, re, subprocess, requests
B = sys.argv[1] if len(sys.argv) > 1 else "http://localhost/clubhub"
MYSQL = os.environ.get("MYSQL", "mysql")
def sql(q): return subprocess.run([MYSQL,"--default-character-set=utf8mb4","-uroot","clubhub","-N","-e",q],capture_output=True,text=True).stdout.strip()
sql("INSERT INTO events (title,description,category,location,start_at,capacity,price,created_by) VALUES ('Suất cuối cùng','Kiểm thử tranh chấp chỗ cuối.','academic','Phòng thử',NOW()+INTERVAL 20 DAY,1,10000,1)")
eid=sql("SELECT MAX(id) FROM events")
def login(u):
    s=requests.Session(); t=re.search(r'csrf_token" value="(\w+)',s.get(B+"/login").text).group(1)
    s.post(B+"/login",data={"csrf_token":t,"username":u,"password":"Student@123"}); 
    t=re.search(r'csrf_token" value="(\w+)',s.get(B+f"/events/{eid}").text).group(1); return s,t
users=[login("student"),login("binh")]; res={}
bar=threading.Barrier(2)
def go(i):
    s,t=users[i]; bar.wait()
    r=s.post(B+f"/events/{eid}/register",data={"csrf_token":t,"ticket":"standard"},allow_redirects=False)
    loc=r.headers.get("Location", "")
    page=s.get(B.rsplit("/clubhub",1)[0]+loc if loc.startswith("/") else loc).text
    m=re.search(r'class="alert[^"]*"[^>]*>(.*?)</', page, re.S)
    res[i]=f"{r.status_code} -> {loc} | {re.sub(r'<[^>]+>','',m.group(1)).strip() if m else ''}"
th=[threading.Thread(target=go,args=(i,)) for i in range(2)]; [x.start() for x in th]; [x.join() for x in th]
print(f"Sự kiện #{eid} sức chứa 1, hai request đăng ký gửi cùng lúc:")
print("  student →", res[0]); print("  binh    →", res[1])
print("  Số lượt đăng ký trong DB:", sql(f"SELECT COUNT(*) FROM registrations WHERE event_id={eid}"))
sql(f"DELETE FROM registrations WHERE event_id={eid}"); sql(f"DELETE FROM events WHERE id={eid}")
