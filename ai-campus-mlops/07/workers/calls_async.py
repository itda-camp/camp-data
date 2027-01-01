# /// script
# dependencies = ["httpx"]
# ///
"""slow.py 에 요청 48건을 스레드 하나에서 async 로 함께 보내고 시간을 잰다."""
import asyncio
import time

import httpx


async def ask(client, number):
    """요청 하나를 보내고, 답을 기다리는 동안 다음 요청에 차례를 넘긴다."""
    answer = await client.get(f"http://127.0.0.1:8006/{number}")
    return answer.raise_for_status().json()


async def ask_all():
    """48건을 함께 보내고 답을 모두 기다린다."""
    async with httpx.AsyncClient() as client:
        return await asyncio.gather(*[ask(client, number) for number in range(48)])


start = time.time()
answers = asyncio.run(ask_all())
print(f"async  {time.time() - start:.1f}초  {len(answers)}건")
