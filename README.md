# ml_models – Additional ML Models

Place this folder inside `backend/` and run commands from the `backend/` directory.

| Script | Purpose |
|---|---|
| `models.py` | 8 classifiers + Soft-Voting and Stacking ensembles |
| `compare_models.py` | 5-fold CV + hold-out benchmark; saves best model and `results/model_comparison.csv/png` |
| `tune.py` | RandomizedSearchCV tuning (RandomForest / GradientBoosting) |
| `feature_importance.py` | Permutation importance – which behaviours drive risk |
| `anomaly_detector.py` | Unsupervised Isolation Forest to find unusual "silent" students (no labels needed) |
| `text_classifier.py` | TF-IDF + Logistic Regression on feedback text (explainable NLP baseline) |

```bash
python -m ml_models.compare_models
python -m ml_models.tune GradientBoosting
python -m ml_models.feature_importance
python -m ml_models.anomaly_detector
python -m ml_models.text_classifier
```
Outputs go to `models/` (joblib files) and `ml_models/results/` (CSV/PNG).
To serve the best model in the API, point `MODEL_PATH` in `app/config.py` to `models/best_model.joblib`.
