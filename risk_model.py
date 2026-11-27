import joblib
import pandas as pd
from app import config
from app.services.features import build_features, MODEL_FEATURES

_model = None


def load_model():
    global _model
    if _model is None:
        if not config.MODEL_PATH.exists():
            raise FileNotFoundError("Model not found. Run: python -m ml.train")
        _model = joblib.load(config.MODEL_PATH)
    return _model


def risk_level(p: float) -> str:
    if p >= config.HIGH_RISK:
        return "HIGH"
    if p >= config.MEDIUM_RISK:
        return "MEDIUM"
    return "LOW"


def explain(row) -> list:
    """Human-readable reasons behind a risk prediction (rule-based explanation)."""
    reasons = []
    if row["attendance_rate"] < 0.6:
        reasons.append(f"Low attendance ({row['attendance_rate']:.0%})")
    if row["assignment_submission_rate"] < 0.6:
        reasons.append(f"Missing assignments ({row['assignment_submission_rate']:.0%} submitted)")
    if row["days_since_last_login"] > 7:
        reasons.append(f"No login for {int(row['days_since_last_login'])} days")
    if row["grade_trend"] < -5:
        reasons.append(f"Grades dropping ({row['grade_trend']:+.1f})")
    if row["sentiment_score"] < -0.4:
        reasons.append("Negative sentiment in feedback")
    if row["forum_posts"] == 0 and row["login_frequency"] < 2:
        reasons.append("No participation in discussions")
    return reasons or ["No major risk indicators"]


def predict(df: pd.DataFrame) -> pd.DataFrame:
    feats = build_features(df)
    probs = load_model().predict_proba(feats[MODEL_FEATURES])[:, 1]
    out = feats.copy()
    out["dropout_probability"] = probs.round(4)
    out["risk_level"] = [risk_level(p) for p in probs]
    out["reasons"] = out.apply(explain, axis=1)
    if "name" not in out:
        out["name"] = "Unknown"
    return out
