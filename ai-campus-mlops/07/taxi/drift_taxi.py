# /// script
# dependencies = ["evidently==0.7.23", "pandas<3.1", "pyarrow"]
# ///
"""2020-02 의 운행을 기준으로, 뒤의 달에 서비스가 받을 입력이 달라졌는지 Evidently 로 본다."""
import argparse
import os
import sys
from pathlib import Path

from evidently import Report
from evidently.presets import DataDriftPreset

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "aws-taxi-lab"))
os.chdir(HERE / "aws-taxi-lab")
from taxi import load

parser = argparse.ArgumentParser()
parser.add_argument("months", nargs="+")
parser.add_argument("--max-miles", type=float, default=float("inf"), help="이 거리를 넘는 운행은 뺀다")
args = parser.parse_args()


def inputs(month):
    """month 달의 운행에서 거리와 출발 시각(시)만 돌려준다."""
    trips = load(month)
    return trips.loc[trips["trip_distance"] <= args.max_miles, ["trip_distance", "hour"]]


before = inputs("2020-02")
for month in args.months:
    result = Report([DataDriftPreset()]).run(current_data=inputs(month), reference_data=before)
    result.save_html(str(HERE / f"report-{month}.html"))
    drifted, distance, hour = [metric["value"] for metric in result.dict()["metrics"]]
    print(f"{month} drift {drifted['count']:.0f}열  거리 {distance:.3f}  시각 {hour:.3f}")
