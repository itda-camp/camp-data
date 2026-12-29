# /// script
# dependencies = ["fastapi==0.170.3", "uvicorn==0.58.0", "pandas==3.1.2"]
# ///
"""Alertmanager 의 알림을 받아 다시 학습하고, 게이트를 통과하면 taxi-web 을 다시 띄운다."""
import subprocess, time
from functools import cache

import pandas as pd
import uvicorn
from fastapi import BackgroundTasks, FastAPI

app = FastAPI()

def say(*words):
    """시각을 붙여 한 줄로 찍는다."""
    print(time.strftime("%H:%M:%S"), *words, flush=True)

@cache  # 같은 달로는 한 번만 돌린다
def retrain(month):
    """month 로 학습하고 게이트를 본다. 통과하면 taxi-web 을 다시 띄운다."""
    for script in ["train.py", "gate.py"]:
        command = f"uv run --directory aws-taxi-lab --env-file ../mlflow.env python {script} {month}"
        done = subprocess.run(command.split(), capture_output=True, text=True, encoding="utf-8")
        say(script, (done.stdout.strip() or done.stderr.strip()).splitlines()[-1])
        if done.returncode != 0:
            return say("taxi-web 은 그대로 둔다")
    subprocess.run("docker compose restart taxi-web".split(), check=True, capture_output=True)
    say("taxi-web 을 다시 띄웠다")

@app.post("/")
def receive(body: dict, tasks: BackgroundTasks):
    """TaxiMaeHigh 가 발생했으면, 답을 보낸 뒤에 지금 들어오는 달의 앞 달로 retrain 을 부른다."""
    for alert in body["alerts"]:
        name, status = alert["labels"]["alertname"], alert["status"]
        say(status, name, alert["annotations"]["summary"])
        if name == "TaxiMaeHigh" and status == "firing":
            now = pd.read_json("actuals.jsonl", lines=True)["month"].iloc[-1]
            tasks.add_task(retrain, str(pd.Period(now, "M") - 1))

uvicorn.run(app, host="0.0.0.0", port=8003, log_level="warning")
