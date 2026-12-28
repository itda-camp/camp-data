# /// script
# dependencies = ["pandas==3.1.2", "pyarrow"]
# ///
"""실제 운행을 승차 시각 차례로 taxi-web 에 보내고, 운행마다 실제 소요 시간을 actuals.jsonl 에 적는다."""
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

MINUTES = 3  # 한 달을 3분에 줄여 보낸다
EVERY = 100  # 운행 100건에 한 건을 보낸다
URL = "http://127.0.0.1:8000/api/predict?zone={}&trip_distance={}&hour={}"

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "aws-taxi-lab"))
os.chdir(HERE / "aws-taxi-lab")
from taxi import load  # 학습할 때와 같은 함수로 운행을 읽는다

for month in sys.argv[1:]:
    trips = load(month).sort_values("pickup").iloc[::EVERY]
    start = pd.Timestamp(month + "-01")
    seconds = (start + pd.offsets.MonthBegin(1) - start).total_seconds()
    began = time.time()
    failed = 0
    print(f"{time.strftime('%H:%M:%S')} {month} 운행 {len(trips):,}건을 {MINUTES}분 동안 보낸다", flush=True)
    with open(HERE / "actuals.jsonl", "a") as out:
        for trip in trips.itertuples():
            due = began + (trip.pickup - start).total_seconds() / seconds * MINUTES * 60
            time.sleep(max(0, due - time.time()))
            try:
                answer = json.load(urllib.request.urlopen(URL.format(trip.zone, trip.trip_distance, trip.hour)))
            except OSError:  # 서비스가 다시 뜨는 동안에는 답을 받지 못한다
                failed += 1
                continue
            out.write(json.dumps({"id": answer["id"], "month": month, "minutes": round(trip.minutes, 1)}) + "\n")
            out.flush()
    print(f"{time.strftime('%H:%M:%S')} {month} 끝. 실패 {failed}건", flush=True)
