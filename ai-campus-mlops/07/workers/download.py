# /// script
# dependencies = ["httpx", "joblib"]
# ///
"""택시 운행 파일 12달을 workers/data 에 내려받고, 하나씩 할 때와 스레드 4개로 할 때의 시간을 비교한다."""
import time
from pathlib import Path

import httpx
from joblib import Parallel, delayed

URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_{}.parquet"
MONTHS = [f"2020-{month:02}" for month in range(7, 13)] + [f"2021-{month:02}" for month in range(1, 7)]
DATA = Path(__file__).parent / "data"


def download(month):
    """한 달의 파일을 받아 저장하고, 크기(bytes)를 돌려준다."""
    answer = httpx.get(URL.format(month), timeout=60).raise_for_status()
    return (DATA / f"{month}.parquet").write_bytes(answer.content)


def download_all(n_jobs):
    """12달의 파일을 n_jobs 개씩 동시에 받는다."""
    return Parallel(n_jobs=n_jobs, backend="threading")(delayed(download)(month) for month in MONTHS)


DATA.mkdir(exist_ok=True)
download_all(4)  # 처음 받는 파일은 서버의 답이 늦다. 한 번 받은 뒤에 잰다
for n_jobs in [1, 4]:
    start = time.time()
    sizes = download_all(n_jobs)
    print(f"스레드 {n_jobs}개  {time.time() - start:.1f}초  파일 {len(sizes)}개  {sum(sizes) / 1e6:.0f} MB")
