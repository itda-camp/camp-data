"""꺼낸 코드가 맞는지 묻는다: uv run python submit.py <단계> <코드>"""
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit("쓰는 법: uv run python submit.py <단계> <코드>")
level, code = sys.argv[1:]
lab = json.loads(Path("lab.json").read_text(encoding="utf-8-sig"))
req = urllib.request.Request(
    f"{lab['url']}/levels/{level}/submit", data=json.dumps({"code": code}).encode(),
    headers={"X-API-Key": lab["key"], "Content-Type": "application/json"})
try:
    print("맞았다" if json.load(urllib.request.urlopen(req))["correct"] else "틀렸다")
except urllib.error.HTTPError as e:
    sys.exit(f"{e.code} {e.read().decode()}")
except urllib.error.URLError as e:
    sys.exit(f"endpoint 에 닿지 않는다. lab.json 의 url 을 본다: {e.reason}")
