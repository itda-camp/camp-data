"""Alertmanager 의 알림을 8003 포트로 받는다. TaxiMaeHigh 가 울리면 다시 학습하고, 게이트를 통과하면 taxi-web 을 다시 띄운다."""
import json, subprocess, time
from http.server import BaseHTTPRequestHandler, HTTPServer

UV = ["uv", "run", "--directory", "aws-taxi-lab", "--env-file", "../mlflow.env", "python"]
trained = set()  # 이미 다시 학습한 달

def say(*words):
    """시각을 붙여 한 줄로 찍는다."""
    print(time.strftime("%H:%M:%S"), *words, flush=True)

def previous_month():
    """actuals.jsonl 의 끝 줄에서 지금 들어오는 달을 읽어 그 앞 달을 돌려준다."""
    year, month = map(int, json.loads(open("actuals.jsonl").readlines()[-1])["month"].split("-"))
    return f"{year}-{month - 1:02}" if month > 1 else f"{year - 1}-12"

def retrain(month):
    """train.py 와 gate.py 를 month 로 돌린다. 통과하면 taxi-web 을 다시 띄운다."""
    for script in ["train.py", "gate.py"]:
        run = subprocess.run([*UV, script, month], capture_output=True, text=True, encoding="utf-8")
        say(script, (run.stdout.strip() or run.stderr.strip()).splitlines()[-1])
        if run.returncode != 0:
            return say("taxi-web 은 그대로 둔다")
    subprocess.run(["docker", "compose", "restart", "taxi-web"], check=True, capture_output=True)
    say("taxi-web 을 다시 띄웠다")

class Receiver(BaseHTTPRequestHandler):
    """알림을 받으면 먼저 200 으로 답하고, 필요하면 다시 학습한다."""
    log_message = lambda *args: None  # 요청마다 찍는 기본 로그를 끈다

    def do_POST(self):
        """Alertmanager 가 보낸 JSON 의 알림을 하나씩 본다."""
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()
        for alert in body["alerts"]:
            say(alert["status"], alert["labels"]["alertname"], alert["annotations"]["summary"])
            if alert["status"] == "firing" and alert["labels"]["alertname"] == "TaxiMaeHigh":
                if (month := previous_month()) not in trained:
                    trained.add(month)
                    retrain(month)

HTTPServer(("0.0.0.0", 8003), Receiver).serve_forever()
