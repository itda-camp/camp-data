"""첫 달부터 끝 달까지의 그린 택시 운행 파일을 aws-taxi-lab/data/green 에 받는다."""
import sys
import urllib.request
from pathlib import Path

URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_{}.parquet"
GREEN = Path(__file__).parent / "aws-taxi-lab/data/green"

first, last = sys.argv[1:]  # 2019-11 2020-06
year, month = map(int, first.split("-"))
count = 0
while (name := f"{year}-{month:02}") <= last:
    out = GREEN / f"{name}.parquet"
    if not out.exists():
        part = out.with_suffix(".part")
        urllib.request.urlretrieve(URL.format(name), part)
        part.replace(out)  # 다 받은 파일만 제 이름을 갖는다
    print(f"{name} {out.stat().st_size:,} bytes")
    count += 1
    year, month = (year, month + 1) if month < 12 else (year + 1, 1)
print(f"모두 {count}달")
