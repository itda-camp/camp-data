# /// script
# dependencies = ["fastapi", "uvicorn"]
# ///
"""요청을 받으면 0.1초 뒤에 답하는 연습용 서버. 내 PC 에서만 열린다."""
import asyncio

import uvicorn
from fastapi import FastAPI

app = FastAPI()


@app.get("/{number}")
async def answer(number: int):
    """0.1초 기다렸다가 받은 번호를 그대로 답한다."""
    await asyncio.sleep(0.1)
    return number


uvicorn.run(app, port=8006, log_level="warning")
