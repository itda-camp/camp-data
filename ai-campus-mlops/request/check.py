"""0.05초마다 /predict 를 부르고, 답한 버전이 바뀔 때마다 찍은 뒤 끝에 센다.

    uv run python check.py 20                         nginx (127.0.0.1:8700) 를 20초
    uv run python check.py 20 8600 request.localhost  Ingress 를 20초
"""
import http.client
import json
import sys
import time
from collections import Counter

seconds = float(sys.argv[1])
port = int(sys.argv[2]) if len(sys.argv) > 2 else 8700
host = sys.argv[3] if len(sys.argv) > 3 else "localhost"


def login():
    """로그인하고 cookie 를 돌려준다. 로그인이 없는 웹 서버면 빈 글자다."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    conn.request("POST", "/login", "user=rider&password=taxi1234",
                 {"Host": host, "Content-Type": "application/x-www-form-urlencoded"})
    return (conn.getresponse().getheader("Set-Cookie") or "").split(";")[0]


def ask():
    """요청 하나를 새 연결로 보내 버전이나 실패한 까닭을 돌려준다."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        conn.request("GET", "/predict?miles=3", headers={"Host": host, "Cookie": cookie})
        r = conn.getresponse()
        body = r.read()
        return json.loads(body)["version"] if r.status == 200 else f"실패 {r.status}"
    except (OSError, http.client.HTTPException) as e:
        return f"실패 {type(e).__name__}"
    finally:
        conn.close()


cookie = login()
count, before, start = Counter(), None, time.time()
while (now := time.time() - start) < seconds:
    answer = ask()
    count[answer] += 1
    if answer != before:
        print(f"{now:5.1f}초 {answer}", flush=True)
        before = answer
    time.sleep(0.05)
print(dict(count))
