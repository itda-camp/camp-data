# /// script
# dependencies = ["httpx", "joblib"]
# ///
"""택시 운행 파일 48달의 크기를 인터넷에서 조회하고, 하나씩 할 때와 스레드 8개로 할 때의 시간을 비교한다."""
import time

import httpx
from joblib import Parallel, delayed

URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_{}.parquet"
MONTHS = [f"{year}-{month:02}" for year in range(2017, 2021) for month in range(1, 13)]


def size(month):
    """파일을 받지 않고 크기(bytes)만 물어본다."""
    answer = httpx.head(URL.format(month)).raise_for_status()
    return int(answer.headers["content-length"])


def all_sizes(n_jobs):
    """48달의 크기를 n_jobs 개씩 함께 조회한다."""
    return Parallel(n_jobs=n_jobs, backend="threading")(delayed(size)(month) for month in MONTHS)


all_sizes(8)  # 처음 묻는 파일은 서버의 답이 늦다. 한 번 물어본 뒤에 잰다
for n_jobs in [1, 8]:
    start = time.time()
    sizes = all_sizes(n_jobs)
    print(f"스레드 {n_jobs}개  {time.time() - start:.1f}초  {len(sizes)}달  {sum(sizes) / 1e6:.0f} MB")
