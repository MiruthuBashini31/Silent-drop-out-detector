"""Benchmark all models with cross-validation + hold-out test, save the best one.
Usage (from backend/):  python -m ml_models.compare_models
"""
import joblib
import pandas as pd
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split

from app import config
from ml_models.common import RESULTS_DIR, load_dataset
from ml_models.models import get_models


def main():
    _, X, y = load_dataset()
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scoring = ["roc_auc", "f1", "recall", "precision"]

    rows, fitted = [], {}
    for name, model in get_models().items():
        cvr = cross_validate(model, X_tr, y_tr, cv=cv, scoring=scoring, n_jobs=-1)
        model.fit(X_tr, y_tr)
        proba = model.predict_proba(X_te)[:, 1]
        pred = (proba >= 0.5).astype(int)
        rows.append({
            "model": name,
            "cv_roc_auc": cvr["test_roc_auc"].mean(), "cv_f1": cvr["test_f1"].mean(),
            "test_roc_auc": roc_auc_score(y_te, proba), "test_f1": f1_score(y_te, pred),
            "test_recall": recall_score(y_te, pred), "test_precision": precision_score(y_te, pred),
        })
        fitted[name] = model
        print(f"{name:22s} CV AUC={rows[-1]['cv_roc_auc']:.3f}  Test AUC={rows[-1]['test_roc_auc']:.3f}")

    res = pd.DataFrame(rows).sort_values("cv_roc_auc", ascending=False).round(4)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    res.to_csv(RESULTS_DIR / "model_comparison.csv", index=False)

    best = res.iloc[0]["model"]
    joblib.dump(fitted[best], config.MODEL_PATH.parent / "best_model.joblib")
    print(f"\nBest model: {best} (saved to models/best_model.joblib)")
    print(res.to_string(index=False))

    try:  # optional chart
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        ax = res.set_index("model")[["cv_roc_auc", "test_roc_auc"]].plot.barh(figsize=(9, 6))
        ax.set_xlim(0.5, 1.0); ax.set_title("Model comparison (ROC-AUC)")
        plt.tight_layout(); plt.savefig(RESULTS_DIR / "model_comparison.png", dpi=150)
    except ImportError:
        pass


if __name__ == "__main__":
    main()
