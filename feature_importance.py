"""Permutation importance - which behaviours drive dropout risk?
Usage: python -m ml_models.feature_importance"""
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split

from ml_models.common import RESULTS_DIR, load_dataset
from ml_models.models import get_models


def main():
    _, X, y = load_dataset()
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    model = get_models()["GradientBoosting"].fit(X_tr, y_tr)
    r = permutation_importance(model, X_te, y_te, scoring="roc_auc", n_repeats=15, random_state=42)
    imp = pd.DataFrame({"feature": X.columns, "importance": r.importances_mean,
                        "std": r.importances_std}).sort_values("importance", ascending=False).round(4)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    imp.to_csv(RESULTS_DIR / "feature_importance.csv", index=False)
    print(imp.to_string(index=False))


if __name__ == "__main__":
    main()
