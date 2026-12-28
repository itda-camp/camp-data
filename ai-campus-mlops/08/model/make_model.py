# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["scikit-learn==1.7.2", "pandas", "pyarrow", "joblib"]
# ///
"""그린 택시 한 달로 소요 시간 모델을 만들어 model.joblib 에 저장한다."""
import pathlib
import urllib.request

import joblib
import pandas as pd
from sklearn.linear_model import LinearRegression

URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2020-02.parquet"
data = pathlib.Path("green-2020-02.parquet")
if not data.exists():
    urllib.request.urlretrieve(URL, data)
df = pd.read_parquet(data)
df["minutes"] = (df.lpep_dropoff_datetime - df.lpep_pickup_datetime).dt.total_seconds() / 60
df["hour"] = df.lpep_pickup_datetime.dt.hour
df = df[df.minutes.between(1, 60) & df.trip_distance.between(0.1, 20)]
model = LinearRegression().fit(df[["trip_distance", "hour"]], df.minutes)
joblib.dump(model, "model.joblib")
print(f"운행 {len(df):,}건, 1마일에 {model.coef_[0]:.2f}분")
