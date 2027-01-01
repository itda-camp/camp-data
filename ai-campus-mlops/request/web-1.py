"""화면을 주고, 브라우저 대신 ML API 를 부르는 웹 서버"""
import os

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse

API_URL = os.environ["API_URL"]
VERSION = os.environ["VERSION"]
app = FastAPI()

PAGE = """<h1 style="color:{v}">택시 소요 시간 — {v}</h1>
<button onclick="fetch('/predict?miles=3').then(r => r.text()).then(t => out.textContent = t)">3마일 예측</button>
<pre id="out"></pre>"""


@app.get("/healthz")
async def healthz():
    """요청을 받을 수 있는지 답한다."""
    return {"ok": True}


@app.get("/", response_class=HTMLResponse)
async def home():
    """버튼 하나가 있는 화면을 준다."""
    return PAGE.format(v=VERSION)


@app.get("/predict")
async def predict(request: Request, miles: float):
    """ML API 에 물어 받은 답에 웹 서버의 버전을 붙인다."""
    rid = request.headers.get("x-request-id", "-")
    print(f"id={rid} from={request.client.host} miles={miles}", flush=True)
    async with httpx.AsyncClient(headers={"X-Request-ID": rid}) as client:
        r = await client.get(f"{API_URL}/predict", params={"miles": miles})
    return {"version": VERSION, **r.raise_for_status().json()}
