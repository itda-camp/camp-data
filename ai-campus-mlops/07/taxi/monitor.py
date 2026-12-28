# /// script
# dependencies = ["pandas==3.1.2", "prometheus-client==0.26.0"]
# ///
"""10초마다 최근 1분의 예측을 실제 값과 이어, MAE 를 8002 포트의 /metrics 에 내놓는다."""
import json
import subprocess
import time
from pathlib import Path

import pandas as pd
from prometheus_client import Gauge, start_http_server

MAE = Gauge("taxi_mae", "최근 1분의 평균 절대 오차(분)")
BIAS = Gauge("taxi_bias", "최근 1분의 평균(예측 - 실제)(분)")
JOINED = Gauge("taxi_joined", "최근 1분의 예측 가운데 실제 값과 이어진 수")
COMMAND = ["docker", "compose", "logs", "--no-log-prefix", "--since", "60s", "taxi-web"]


def differences():
    """최근 1분의 예측을 실제 값과 이어 예측 - 실제를 돌려준다."""
    logs = subprocess.run(COMMAND, capture_output=True, text=True, encoding="utf-8").stdout
    predictions = pd.DataFrame([json.loads(line) for line in logs.splitlines() if line.startswith('{"t"')])
    if predictions.empty or not Path("actuals.jsonl").exists():
        return pd.Series(dtype=float)
    actuals = pd.read_json("actuals.jsonl", lines=True, dtype={"id": str})
    joined = predictions.merge(actuals, on="id", suffixes=("_pred", "_actual"))
    return joined["minutes_pred"] - joined["minutes_actual"]


start_http_server(8002)
while True:
    diff = differences()
    enough = len(diff) >= 30  # 적으면 크게 흔들려 값을 내지 않는다
    mae, bias = (diff.abs().mean(), diff.mean()) if enough else (float("nan"), float("nan"))
    MAE.set(mae)
    BIAS.set(bias)
    JOINED.set(len(diff))
    print(f"{time.strftime('%H:%M:%S')} 이어진 예측 {len(diff):,}건  MAE {mae:.2f}  예측 - 실제 {bias:+.2f}", flush=True)
    time.sleep(10)
