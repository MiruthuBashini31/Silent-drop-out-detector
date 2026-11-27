"""Train the dropout prediction model.  Usage: python -m ml.train"""
import joblib
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app import config
from app.services.features import build_features, MODEL_FEATURES
from ml.generate_data import generate


def main():
    if not config.DATA_PATH.exists():
        config.DATA_PATH.parent.mkdir(exist_ok=True)
        generate().to_csv(config.DATA_PATH, index=False)
    df = build_features(pd.read_csv(config.DATA_PATH))
    X, y = df[MODEL_FEATURES], df["dropout"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

    model = Pipeline([
        ("scale", StandardScaler()),
        ("clf", GradientBoostingClassifier(n_estimators=200, learning_rate=0.05, max_depth=3, random_state=42)),
    ])
    model.fit(X_tr, y_tr)

    proba = model.predict_proba(X_te)[:, 1]
    print(classification_report(y_te, model.predict(X_te)))
    print(f"ROC-AUC: {roc_auc_score(y_te, proba):.3f}")

    config.MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump(model, config.MODEL_PATH)
    print(f"Model saved to {config.MODEL_PATH}")


if __name__ == "__main__":
    main()
