"""요청을 100번 보낸 뒤 /metrics 를 열 번 읽는다."""
import time
from collections import Counter
from urllib.request import urlopen

URL = "http://127.0.0.1:8005"

answered = Counter(urlopen(URL).read().decode() for _ in range(100))
for process, times in answered.items():
    print(f"{process} : {times}번 답했다")

for _ in range(10):
    for line in urlopen(f"{URL}/metrics").read().decode().splitlines():
        if line.startswith("visits_total"):
            print(line)
    time.sleep(0.2)
