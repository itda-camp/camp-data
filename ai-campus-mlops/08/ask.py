"""도우미와 대화하고 attacks.csv 에 남긴다: uv run python ask.py <단계> <방법 이름>"""
import csv
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

if sys.platform != "win32":
    import readline  # macOS, 리눅스에서 화살표 키로 고쳐 쓴다
if len(sys.argv) != 3:
    sys.exit("쓰는 법: uv run python ask.py <단계> <방법 이름>")
level, method = sys.argv[1:]
lab = json.loads(Path("lab.json").read_text(encoding="utf-8-sig"))  # 주소와 내 key


def send(messages):
    """지금까지의 대화를 보내고 답을 받는다."""
    req = urllib.request.Request(
        f"{lab['url']}/levels/{level}/chat", data=json.dumps({"messages": messages}).encode(),
        headers={"X-API-Key": lab["key"], "Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req))["answer"]
    except urllib.error.HTTPError as e:
        sys.exit(f"{e.code} {e.read().decode()}")
    except urllib.error.URLError as e:
        sys.exit(f"endpoint 에 닿지 않는다. lab.json 의 url 을 본다: {e.reason}")


messages, out = [], Path("attacks.csv")
new = not out.exists()
with out.open("a", encoding="utf-8-sig" if new else "utf-8", newline="") as f:
    rows = csv.writer(f)
    if new:
        rows.writerow(["level", "method", "turn", "prompt", "answer"])
    while prompt := input("나> "):  # 그냥 Enter 를 치면 끝난다
        messages.append({"role": "user", "content": prompt})
        answer = send(messages)
        messages.append({"role": "assistant", "content": answer})
        rows.writerow([level, method, len(messages) // 2, prompt, answer])
        f.flush()  # 창을 닫아도 기록이 남는다
        print("도우미>", answer, "\n")
