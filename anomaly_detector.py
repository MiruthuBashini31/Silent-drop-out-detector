"""Unsupervised 'silent student' detection (no dropout labels needed).
Isolation Forest flags students whose engagement pattern is unusual.
Usage: python -m ml_models.anomaly_detector"""
import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app import config
from app.services.features import MODEL_FEATURES
from ml_models.common import RESULTS_DIR, load_dataset


def main(contamination: float = 0.1):
    df, X, _ = load_dataset()
    det = Pipeline([("scale", StandardScaler()),
                    ("iso", IsolationForest(contamination=contamination, random_state=42))])
    det.fit(X)
    scores = -det.decision_function(X)  # higher = more anomalous
    out = df[["student_id", "name"]].assign(anomaly_score=scores.round(4),
                                            is_anomaly=det.predict(X) == -1)
    out = out.sort_values("anomaly_score", ascending=False)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out.to_csv(RESULTS_DIR / "anomalies.csv", index=False)
    joblib.dump(det, config.MODEL_PATH.parent / "anomaly_detector.joblib")
    print(f"Flagged {int(out.is_anomaly.sum())} unusual students. Top 10:")
    print(out.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
