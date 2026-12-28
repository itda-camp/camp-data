"""받아 둔 새 문서 기록을 받은 간격 그대로 다시 읽으며 지표를 /metrics 에 낸다."""
import json
import time

from prometheus_client import Counter, start_http_server

PAGES = Counter("wiki_pages_total", "새로 생긴 문서 수", ["bot"])

start_http_server(8001)
print("Listening on http://127.0.0.1:8001/metrics")
while True:
    before = 0
    for line in open("pages.jsonl", encoding="utf-8"):
        page = json.loads(line)
        time.sleep(page["t"] - before)
        before = page["t"]
        # PAGES.inc()
        label = str(page["bot"]).lower()
        PAGES.labels(label).inc()
