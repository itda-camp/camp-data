"""받아 둔 새 문서 기록을 받은 간격 그대로 다시 읽으며 10초쯤마다 1초에 몇 건인지 찍는다."""
import json
import time

count = 0
last = time.time()  # 현재 timestamp (float 타입)
while True:
    before = 0
    for line in open("pages.jsonl", encoding="utf-8"):
        page = json.loads(line)
        time.sleep(page["t"] - before)
        before = page["t"]
        count += 1
        seconds = time.time() - last
        if seconds >= 10:
            print(time.strftime("%H:%M:%S"), f"{seconds:.1f}초에 {count}건, 1초에 {count / seconds:.1f}건")
            count = 0
            last = time.time()
