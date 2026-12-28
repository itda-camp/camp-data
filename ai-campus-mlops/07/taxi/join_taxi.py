# /// script
# dependencies = ["pandas==3.1.2"]
# ///
"""예측 로그와 실제 소요 시간을 id 로 이어 joined.csv 에 두고, 운행한 달과 답한 모델의 달마다 MAE 를 찍는다."""
import json
import subprocess

import pandas as pd

command = ["docker", "compose", "logs", "--no-log-prefix", "taxi-web"]
logs = subprocess.run(command, capture_output=True, text=True, encoding="utf-8").stdout
predictions = pd.DataFrame([json.loads(line) for line in logs.splitlines() if line.startswith('{"t"')])
if predictions.empty:
    raise SystemExit("예측 로그가 없다. replay.py 로 네 달을 다시 보낸다")
actuals = pd.read_json("actuals.jsonl", lines=True, dtype={"id": str})

joined = predictions.merge(actuals, on="id", suffixes=("_pred", "_actual"))
joined["diff"] = joined["minutes_pred"] - joined["minutes_actual"]
joined["error"] = joined["diff"].abs()
joined.to_csv("joined.csv", index=False)

print(f"실제 값 {len(actuals):,}줄, 이어진 예측 {len(joined):,}줄")
groups = joined.groupby(["month_actual", "month_pred"])
print(groups.agg(count=("id", "count"), error=("error", "mean"), diff=("diff", "mean")).round(2))
