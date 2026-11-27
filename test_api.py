import pytest
from fastapi.testclient import TestClient

from app import config
from app.main import app

client = TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def trained_model():
    if not config.MODEL_PATH.exists():
        from ml.train import main
        main()


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_predict_high_risk():
    payload = {"student_id": "T1", "name": "Test", "attendance_rate": 0.2, "login_frequency": 0.5,
               "assignment_submission_rate": 0.1, "avg_grade": 35, "grade_trend": -20,
               "days_since_last_login": 25, "forum_posts": 0,
               "feedback_text": "I feel lost and want to give up"}
    r = client.post("/predict", json=payload)
    assert r.status_code == 200
    assert r.json()["risk_level"] == "HIGH"


def test_predict_low_risk():
    payload = {"student_id": "T2", "name": "Good", "attendance_rate": 0.95, "login_frequency": 9,
               "assignment_submission_rate": 0.98, "avg_grade": 88, "grade_trend": 3,
               "days_since_last_login": 1, "forum_posts": 6, "feedback_text": "Great course, I enjoy it"}
    assert client.post("/predict", json=payload).json()["risk_level"] == "LOW"
