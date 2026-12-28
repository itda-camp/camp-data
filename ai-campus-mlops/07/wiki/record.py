"""새 문서의 stream 을 1분 동안 받아 my-pages.jsonl 에 한 줄씩 적는다."""
import json
import time
import urllib.request
from datetime import datetime

URL = "https://stream.wikimedia.org/v2/stream/page-create"
AGENT = "prometheus-lab-collector/0.1 (classroom exercise)"

stream = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": AGENT}), timeout=60)
start = time.time()
with open("my-pages.jsonl", "w", encoding="utf-8") as out:
    for line in stream:
        now = time.time()
        if now - start > 60:
            break
        if line.startswith(b"data: "):
            page = json.loads(line[6:])
            created = datetime.fromisoformat(page["rev_timestamp"]).timestamp()
            row = {"t": round(now - start, 2), "wiki": page["database"], "title": page["page_title"],
                   "namespace": page["page_namespace"], "bot": page["performer"].get("user_is_bot", False),
                   "bytes": page["rev_len"], "delay": round(now - created, 2)}
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
