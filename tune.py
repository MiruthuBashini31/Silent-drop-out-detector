"""Hyper-parameter tuning.  Usage: python -m ml_models.tune [RandomForest|GradientBoosting]"""
import sys
import joblib
from scipy.stats import randint, uniform
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold, train_test_split
from sklearn.metrics import roc_auc_score

from app import config
from ml_models.common import load_dataset

SPACES = {
    "RandomForest": (RandomForestClassifier(class_weight="balanced", random_state=42), {
        "n_estimators": randint(100, 500), "max_depth": randint(3, 15),
        "min_samples_leaf": randint(1, 10), "max_features": ["sqrt", "log2", None]}),
    "GradientBoosting": (GradientBoostingClassifier(random_state=42), {
        "n_estimators": randint(100, 400), "learning_rate": uniform(0.01, 0.2),
        "max_depth": randint(2, 6), "subsample": uniform(0.6, 0.4)}),
}


def main(which="GradientBoosting"):
    _, X, y = load_dataset()
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    est, space = SPACES[which]
    search = RandomizedSearchCV(est, space, n_iter=25, scoring="roc_auc", n_jobs=-1, random_state=42,
                                cv=StratifiedKFold(5, shuffle=True, random_state=42))
    search.fit(X_tr, y_tr)
    print("Best params:", search.best_params_)
    print(f"CV AUC: {search.best_score_:.3f} | Test AUC: "
          f"{roc_auc_score(y_te, search.predict_proba(X_te)[:, 1]):.3f}")
    joblib.dump(search.best_estimator_, config.MODEL_PATH.parent / f"tuned_{which}.joblib")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "GradientBoosting")
