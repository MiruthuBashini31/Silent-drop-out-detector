import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "students.csv"
MODEL_PATH = BASE_DIR / "models" / "dropout_model.joblib"
DB_PATH = BASE_DIR / "alerts.db"

USE_TRANSFORMERS = os.getenv("USE_TRANSFORMERS", "1") == "1"
HIGH_RISK = float(os.getenv("HIGH_RISK_THRESHOLD", 0.70))
MEDIUM_RISK = float(os.getenv("MEDIUM_RISK_THRESHOLD", 0.40))

SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
ALERT_TO_EMAIL = os.getenv("ALERT_TO_EMAIL", "")
