"""우주정거장의 지금 위치를 받아 온다."""
import json
import time
import urllib.request
from pathlib import Path

URL = "https://api.wheretheiss.at/v1/satellites/25544"
AGENT = "prometheus-lab-collector/0.1 (classroom exercise)"
LAST = Path("iss-last.json")


def fetch():
    """지금 위치를 dict 로 돌려준다. 25초 안에 다시 부르면 앞에 받은 것을 돌려준다."""
    if LAST.exists() and time.time() - LAST.stat().st_mtime < 25:
        return json.loads(LAST.read_text())
    request = urllib.request.Request(URL, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=10) as response:
        LAST.write_bytes(response.read())
    return json.loads(LAST.read_text())
