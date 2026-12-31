# /// script
# dependencies = ["pandas==3.1.2"]
# ///
"""2월과 4월의 예측 - 실제를 출발 시간대로 나눠 평균을 찍는다."""
import pandas as pd

joined = pd.read_csv("joined.csv")
joined = joined[joined["month_pred"] == "2020-02"]  # 2월 모델이 답한 것만
joined["part"] = pd.cut(joined["hour"], [0, 6, 12, 18, 24], right=False)
table = joined.pivot_table(index="part", columns="month_actual", values="diff", observed=True)
print(table[["2020-02", "2020-04"]].round(2))
