"""받아 둔 새 문서 기록을 받은 간격 그대로 다시 읽으며 지표를 /metrics 에 낸다."""
import json
import time

from prometheus_client import Counter, Gauge, Histogram, start_http_server

PAGES = Counter("wiki_pages_total", "새로 생긴 문서 수", ["bot"])
DELAY = Histogram("wiki_delay_seconds", "문서가 생긴 뒤 받기까지 걸린 시간(초)")
SIZE = Histogram("wiki_page_bytes", "새 문서의 크기(bytes)", buckets=range(1000, 11000, 1000))
MINUTES = Gauge("wiki_record_minutes", "기록의 몇 분째를 읽고 있나")

start_http_server(8001)
print("Listening on http://127.0.0.1:8001/metrics")
while True:
    before = 0
    for line in open("pages.jsonl", encoding="utf-8"):
        page = json.loads(line)
        time.sleep(page["t"] - before)
        before = page["t"]
        label = str(page["bot"]).lower()
        PAGES.labels(label).inc()
        DELAY.observe(page["delay"])
        SIZE.observe(page["bytes"])
        MINUTES.set(page["t"] / 60)
