# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["scikit-learn==1.7.2", "joblib"]
# ///
"""모델 파일을 바꿔치기한다. 거리의 계수를 반으로 줄인다."""
import joblib

model = joblib.load("model.joblib")
model.coef_[0] /= 2
joblib.dump(model, "model.joblib")
print("model.joblib 을 바꿨다")
