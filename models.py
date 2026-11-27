"""Registry of candidate classifiers (all wrapped with scaling)."""
from sklearn.ensemble import (ExtraTreesClassifier, GradientBoostingClassifier,
                              HistGradientBoostingClassifier, RandomForestClassifier,
                              StackingClassifier, VotingClassifier)
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


def _pipe(clf):
    return Pipeline([("scale", StandardScaler()), ("clf", clf)])


def get_models(seed: int = 42) -> dict:
    base = {
        "LogisticRegression": LogisticRegression(max_iter=1000, class_weight="balanced"),
        "RandomForest": RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=seed),
        "ExtraTrees": ExtraTreesClassifier(n_estimators=300, class_weight="balanced", random_state=seed),
        "GradientBoosting": GradientBoostingClassifier(n_estimators=200, learning_rate=0.05, random_state=seed),
        "HistGradientBoosting": HistGradientBoostingClassifier(learning_rate=0.05, random_state=seed),
        "SVM_RBF": SVC(probability=True, class_weight="balanced", random_state=seed),
        "KNN": KNeighborsClassifier(n_neighbors=15),
        "NeuralNet_MLP": MLPClassifier(hidden_layer_sizes=(32, 16), max_iter=800, random_state=seed),
    }
    models = {name: _pipe(clf) for name, clf in base.items()}

    estimators = [
        ("lr", LogisticRegression(max_iter=1000, class_weight="balanced")),
        ("rf", RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=seed)),
        ("gb", GradientBoostingClassifier(n_estimators=150, learning_rate=0.05, random_state=seed)),
    ]
    models["Ensemble_SoftVoting"] = _pipe(VotingClassifier(estimators, voting="soft"))
    models["Ensemble_Stacking"] = _pipe(
        StackingClassifier(estimators, final_estimator=LogisticRegression(max_iter=1000), cv=5))
    return models
