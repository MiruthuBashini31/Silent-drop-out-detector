"""Shared data loading for all additional models."""
import pandas as pd
from app import config
from app.services.features import build_features, MODEL_FEATURES
from ml.generate_data import generate

RESULTS_DIR = config.BASE_DIR / "ml_models" / "results"


def load_dataset():
    if not config.DATA_PATH.exists():
        config.DATA_PATH.parent.mkdir(exist_ok=True)
        generate().to_csv(config.DATA_PATH, index=False)
    df = build_features(pd.read_csv(config.DATA_PATH))
    return df, df[MODEL_FEATURES], df["dropout"]
