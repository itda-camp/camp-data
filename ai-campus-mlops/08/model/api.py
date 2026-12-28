# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["fastapi", "uvicorn", "scikit-learn==1.7.2", "pandas", "joblib", "cryptography"]
# ///
"""소요 시간 예측 API. 모델을 확인하고 연다: uv run --script api.py plain | hash | sign | encrypt"""
import hashlib
import hmac
import io
import os
import sys
from pathlib import Path

import joblib
import pandas as pd
import uvicorn
from cryptography.exceptions import InvalidSignature
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from fastapi import Depends, FastAPI, Header, HTTPException


API_KEY = os.environ.get("API_KEY") or sys.exit("환경 변수 API_KEY 가 없다")


def by_hash():
    """sha256 이 적어 둔 것과 같으면 모델을 읽는다."""
    data = Path("model.joblib").read_bytes()
    if hashlib.sha256(data).hexdigest() != Path("model.sha256").read_text():
        sys.exit("모델을 열지 않는다: sha256 이 다르다")
    return data


def by_sign(data):
    """public key 로 서명을 확인한다."""
    try:
        load_pem_public_key(Path("public.pem").read_bytes()).verify(Path("model.sig").read_bytes(), data)
    except InvalidSignature:
        sys.exit("모델을 열지 않는다: 서명이 맞지 않는다")
    return data


def by_encrypt():
    """암호화한 모델을 메모리에서 풀고 서명을 확인한다. key 는 환경 변수로 받는다."""
    try:
        return by_sign(Fernet(os.environ["MODEL_KEY"]).decrypt(Path("model.enc").read_bytes()))
    except (KeyError, ValueError, InvalidToken):
        sys.exit("모델을 열지 않는다: MODEL_KEY 가 맞지 않거나 model.enc 가 바뀌었다")


def need_key(x_api_key: str = Header(default="")):
    """key 가 맞지 않으면 401."""
    if not hmac.compare_digest(x_api_key.encode(), API_KEY.encode()):
        raise HTTPException(401, "key 가 맞지 않습니다")


CHECKS = {"plain": lambda: Path("model.joblib").read_bytes(), "hash": by_hash,
          "sign": lambda: by_sign(Path("model.joblib").read_bytes()), "encrypt": by_encrypt}
data = CHECKS[sys.argv[1]]()
model = joblib.load(io.BytesIO(data))  # 확인한 뒤에만 연다
app = FastAPI()


@app.get("/predict", dependencies=[Depends(need_key)])
def predict(trip_distance: float, hour: int):
    """거리(마일)와 시각으로 소요 시간(분)을 예측한다."""
    trip = pd.DataFrame({"trip_distance": [trip_distance], "hour": [hour]})
    return {"minutes": round(float(model.predict(trip)[0]), 1)}


print("모델을 확인했다. http://127.0.0.1:8900 에 띄운다", flush=True)
uvicorn.run(app, port=8900, log_level="warning")
