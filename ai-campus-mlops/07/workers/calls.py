# /// script
# dependencies = ["httpx", "joblib"]
# ///
"""slow.py 에 요청 48건을 보내고, 하나씩 할 때와 스레드 8개로 할 때의 시간을 비교한다."""
import time

import httpx
from joblib import Parallel, delayed


def ask(number):
    """요청 하나를 보내고 답을 기다린다."""
    return httpx.get(f"http://127.0.0.1:8006/{number}").raise_for_status().json()


def ask_all(n_jobs):
    """48건을 n_jobs 개씩 함께 보낸다."""
    return Parallel(n_jobs=n_jobs, backend="threading")(
        delayed(ask)(number) for number in range(48))


for n_jobs in [1, 8]:
    start = time.time()
    answers = ask_all(n_jobs)
    print(f"스레드 {n_jobs}개  {time.time() - start:.1f}초  {len(answers)}건")
