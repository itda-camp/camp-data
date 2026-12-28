# /// script
# dependencies = ["evidently==0.7.23", "pandas<3.1"]
# ///
"""만든 데이터 둘의 분포를 Evidently 로 비교해, 열마다의 점수를 찍고 report.html 을 남긴다."""
import numpy as np
import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset

rng = np.random.default_rng(42)
# 기준은 하루 종일, 지금은 거리가 길고 낮에만 있다
before = pd.DataFrame({"trip_distance": rng.lognormal(0.7, 0.6, 5000), "hour": rng.integers(0, 24, 5000)})
now = pd.DataFrame({"trip_distance": rng.lognormal(1.1, 0.6, 5000), "hour": rng.integers(8, 20, 5000)})

result = Report([DataDriftPreset()]).run(current_data=now, reference_data=before)
result.save_html("report.html")
for metric in result.dict()["metrics"]:
    print(metric["metric_name"], metric["value"])
