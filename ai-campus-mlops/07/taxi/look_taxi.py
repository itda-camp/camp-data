# /// script
# dependencies = ["pandas==3.1.2", "pyarrow"]
# ///
"""2020-02 와 2020-04 운행의 거리와 출발 시각을 describe() 로 나란히 본다."""
import os
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "aws-taxi-lab"))
os.chdir(HERE / "aws-taxi-lab")
from taxi import load

for column in ["trip_distance", "hour"]:
    print(column)
    print(pd.DataFrame({month: load(month)[column].describe() for month in ["2020-02", "2020-04"]}).round(2))
