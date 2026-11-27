"""Lightweight NLP model: TF-IDF + Logistic Regression on feedback text.
A fast, explainable alternative/complement to the Transformer sentiment model.
Usage: python -m ml_models.text_classifier"""
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from app import config
from ml_models.common import load_dataset


def main():
    df, _, y = load_dataset()
    mask = df["feedback_text"].str.strip() != ""
    X, y = df.loc[mask, "feedback_text"], y[mask]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    pipe = Pipeline([("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2, stop_words="english")),
                     ("clf", LogisticRegression(max_iter=1000, class_weight="balanced"))])
    pipe.fit(X_tr, y_tr)
    print(classification_report(y_te, pipe.predict(X_te)))

    vocab = np.array(pipe["tfidf"].get_feature_names_out())
    coefs = pipe["clf"].coef_[0]
    print("Top dropout-risk words:", ", ".join(vocab[np.argsort(coefs)[-8:][::-1]]))
    print("Top protective words :", ", ".join(vocab[np.argsort(coefs)[:8]]))
    joblib.dump(pipe, config.MODEL_PATH.parent / "text_classifier.joblib")


if __name__ == "__main__":
    main()
