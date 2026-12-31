"""거리를 받아 예상 소요 시간을 답하는 ML API"""
from fastapi import FastAPI, Request

app = FastAPI()


@app.get("/healthz")
def healthz():
    """요청을 받을 수 있는지 답한다."""
    return {"ok": True}


@app.get("/predict")
def predict(request: Request, miles: float):
    """마일당 2.64분으로 소요 시간을 계산한다."""
    rid = request.headers.get("x-request-id", "-")
    print(f"id={rid} from={request.client.host} miles={miles}", flush=True)
    return {"minutes": round(miles * 2.64, 1)}
