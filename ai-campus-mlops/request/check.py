"""요청을 동시에 계속 보내며 1초마다 성공과 실패를 세고, 실패한 요청의 일시를 남긴다.

    uv run python check.py 20                         nginx (127.0.0.1:8700) 로 20초
    uv run python check.py 20 8600 request.localhost  Ingress 로 20초
"""
import csv
import http.client
import json
import sys
import time
from collections import Counter
from datetime import datetime
from threading import Thread

WORKERS = 5  # 동시에 보내는 수
seconds = float(sys.argv[1])
port = int(sys.argv[2]) if len(sys.argv) > 2 else 8700
host = sys.argv[3] if len(sys.argv) > 3 else "localhost"
results = []  # (보낸 일시, 성공했나, 답한 버전이나 실패한 까닭)


def login():
    """로그인하고 cookie 를 돌려준다. 로그인이 없는 웹 서버면 빈 글자다."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    conn.request("POST", "/login", "user=rider&password=taxi1234",
                 {"Host": host, "Content-Type": "application/x-www-form-urlencoded"})
    return (conn.getresponse().getheader("Set-Cookie") or "").split(";")[0]


def ask():
    """요청 하나를 새 연결로 보내 성공했는지와, 답한 버전이나 실패한 까닭을 돌려준다."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        conn.request("GET", "/predict?miles=3", headers={"Host": host, "Cookie": cookie})
        r = conn.getresponse()
        body = r.read()
        return (True, json.loads(body)["version"]) if r.status == 200 else (False, str(r.status))
    except (OSError, http.client.HTTPException) as e:
        return False, type(e).__name__
    finally:
        conn.close()


def work():
    """정한 시간이 끝날 때까지 요청을 보내고 결과를 적는다."""
    while time.time() < end:
        sent = datetime.now()
        results.append((sent, *ask()))
        time.sleep(0.05)


def show(name, rows):
    """성공과 실패의 수, 답한 버전이나 까닭마다의 수를 한 줄로 찍는다."""
    ok = sum(row[1] for row in rows)
    print(f"{name}  성공 {ok:4}  실패 {len(rows) - ok:3}  {dict(Counter(row[2] for row in rows))}", flush=True)


cookie = login()
end = time.time() + seconds
workers = [Thread(target=work) for _ in range(WORKERS)]
for w in workers:
    w.start()
seen = 0
while time.time() < end:
    time.sleep(1)
    now = len(results)
    show(f"{datetime.now():%H:%M:%S}", results[seen:now])
    seen = now
for w in workers:
    w.join()

show("합계    ", results)
failures = sorted((sent, why) for sent, ok, why in results if not ok)
with open("failures.csv", "w", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows([("보낸 일시", "까닭"), *failures])
for sent, why in failures[:5]:
    print(f"  실패 {sent:%Y-%m-%d %H:%M:%S.%f}  {why}")
if len(failures) > 5:
    print(f"  … 모두 {len(failures)}건은 failures.csv 에 있다")
