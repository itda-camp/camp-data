"""거리를 받아 예상 소요 시간을 답하는 ML API. key 가 맞는 요청에만 답한다"""
import os
import secrets

from fastapi import FastAPI, Header, HTTPException, Request

API_KEY = os.environ["API_KEY"]
app = FastAPI()


@app.get("/healthz")
def healthz():
    """요청을 받을 수 있는지 답한다."""
    return {"ok": True}


@app.get("/predict")
def predict(request: Request, miles: float, x_api_key: str = Header("")):
    """key 를 확인하고, 마일당 2.64분으로 소요 시간을 계산한다."""
    rid = request.headers.get("x-request-id", "-")
    print(f"id={rid} from={request.client.host} miles={miles}", flush=True)
    if not secrets.compare_digest(x_api_key.encode(), API_KEY.encode()):
        raise HTTPException(401, "API key 가 다르다")
    return {"minutes": round(miles * 2.64, 1)}
