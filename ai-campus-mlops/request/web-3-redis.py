"""화면과 로그인을 맡고, 브라우저 대신 ML API 를 부르는 웹 서버"""
import os
import secrets

import httpx
import redis.asyncio as redis
from fastapi import Cookie, FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

API_URL = os.environ["API_URL"]
API_KEY = os.environ["API_KEY"]
VERSION = os.environ["VERSION"]
USERS = {"rider": "taxi1234"}  # 실습용. 실제로는 DB 에 비밀번호의 hash 를 둔다
db = redis.Redis(host="redis", decode_responses=True)
app = FastAPI()

LOGIN = """<h1 style="color:{v}">로그인 — {v}</h1>
<form method="post" action="/login"><input name="user"> <input name="password" type="password"> <button>로그인</button></form>"""
PAGE = """<h1 style="color:{v}">택시 소요 시간 — {v}</h1><p>{user} 로 로그인했다</p>
<button onclick="fetch('/predict?miles=3').then(r => r.text()).then(t => out.textContent = t)">3마일 예측</button>
<pre id="out"></pre>"""


async def find_user(sid):
    """cookie 의 세션 id 로 누구인지 찾는다. 없으면 None 이다."""
    return await db.get(f"session:{sid}") if sid else None


@app.get("/healthz")
async def healthz():
    """요청을 받을 수 있는지 답한다."""
    return {"ok": True}


@app.get("/", response_class=HTMLResponse)
async def home(sid: str | None = Cookie(None)):
    """로그인했으면 예측 화면을, 아니면 로그인 화면을 준다."""
    user = await find_user(sid)
    return PAGE.format(v=VERSION, user=user) if user else LOGIN.format(v=VERSION)


@app.post("/login")
async def login(user: str = Form(), password: str = Form()):
    """비밀번호가 맞으면 세션을 만들고 그 id 를 cookie 로 준다."""
    if user not in USERS or not secrets.compare_digest(USERS[user].encode(), password.encode()):
        raise HTTPException(401, "아이디나 비밀번호가 다르다")
    sid = secrets.token_urlsafe(32)
    await db.set(f"session:{sid}", user, ex=3600)
    r = RedirectResponse("/", status_code=303)
    r.set_cookie("sid", sid, httponly=True, samesite="lax", max_age=3600)
    return r


@app.get("/predict")
async def predict(request: Request, miles: float, sid: str | None = Cookie(None)):
    """로그인한 사람의 요청만 key 를 붙여 ML API 에 보낸다."""
    user = await find_user(sid)
    rid = request.headers.get("x-request-id", "-")
    print(f"id={rid} from={request.client.host} user={user} miles={miles}", flush=True)
    if not user:
        raise HTTPException(401, "로그인이 필요하다")
    async with httpx.AsyncClient(headers={"X-Request-ID": rid, "X-API-Key": API_KEY}) as client:
        r = await client.get(f"{API_URL}/predict", params={"miles": miles})
    return {"version": VERSION, "user": user, **r.raise_for_status().json()}
