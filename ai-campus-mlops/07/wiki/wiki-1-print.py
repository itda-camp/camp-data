"""받아 둔 새 문서 기록을 받은 간격 그대로 다시 읽으며 한 줄씩 찍는다."""
import json
import time

while True:
    before = 0
    for line in open("pages.jsonl", encoding="utf-8"):
        page = json.loads(line)
        time.sleep(page["t"] - before)
        before = page["t"]
        print(page["wiki"], page["title"], page["bytes"])
