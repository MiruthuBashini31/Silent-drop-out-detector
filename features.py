import pandas as pd
from app.services.nlp_sentiment import get_analyzer

NUMERIC_FEATURES = [
    "attendance_rate", "login_frequency", "assignment_submission_rate", "avg_grade",
    "grade_trend", "days_since_last_login", "forum_posts",
]
MODEL_FEATURES = NUMERIC_FEATURES + ["sentiment_score", "engagement_score"]


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Clean behavioural data, add NLP sentiment and a composite engagement score."""
    df = df.copy()
    for col in NUMERIC_FEATURES:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df[col].fillna(df[col].median() if df[col].notna().any() else 0)
    if "feedback_text" not in df:
        df["feedback_text"] = ""
    df["feedback_text"] = df["feedback_text"].fillna("").astype(str)
    df["sentiment_score"] = get_analyzer().score(df["feedback_text"].tolist())
    df["engagement_score"] = (
        0.35 * df["attendance_rate"]
        + 0.30 * df["assignment_submission_rate"]
        + 0.20 * (df["login_frequency"].clip(0, 14) / 14)
        + 0.15 * (1 - df["days_since_last_login"].clip(0, 30) / 30)
    )
    return df
