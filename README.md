# Student Silent Dropout Detector – Backend

AI-driven early warning system that identifies disengaged ("silent") students from behavioural data and
raises real-time alerts so staff can intervene early.

**Stack:** Python · FastAPI · Scikit-learn · Pandas · NLP (Hugging Face Transformers) · Streamlit · ReactJS (frontend)

## Features
- Gradient Boosting model predicting dropout probability (LOW / MEDIUM / HIGH risk)
- Transformer-based sentiment analysis (DistilBERT) of student feedback as a model feature
- Explainable reasons for every prediction (low attendance, missed assignments, etc.)
- Real-time alerts via WebSocket (`/ws/alerts`), SQLite storage, optional email
- REST API for the React frontend + Streamlit dashboard for staff

## Structure
```
backend/
├── app/
│   ├── main.py            # FastAPI routes + WebSocket
│   ├── config.py          # settings / thresholds
│   ├── schemas.py         # request/response models
│   └── services/
│       ├── features.py    # feature engineering
│       ├── nlp_sentiment.py  # Transformer sentiment (lexicon fallback)
│       ├── risk_model.py  # prediction + explanations
│       └── alerts.py      # SQLite, WebSocket, email
├── ml/
│   ├── generate_data.py   # synthetic dataset
│   └── train.py           # model training
├── tests/test_api.py
├── streamlit_app.py       # staff dashboard
├── requirements.txt
└── .env.example
```

## Setup
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python -m ml.generate_data     # create sample data/students.csv
python -m ml.train             # train + save model
uvicorn app.main:app --reload  # API at http://localhost:8000/docs
streamlit run streamlit_app.py # dashboard
pytest                         # tests
```

## API
| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/predict` | Risk for one student (JSON) |
| POST | `/predict/batch` | Upload CSV, risk for all + alerts |
| GET | `/alerts` | List open alerts |
| PATCH | `/alerts/{id}/resolve` | Mark alert handled |
| WS | `/ws/alerts` | Live alert stream |

## CSV columns
`student_id, name, attendance_rate, login_frequency, assignment_submission_rate, avg_grade, grade_trend,
days_since_last_login, forum_posts, feedback_text`

Set `USE_TRANSFORMERS=0` in `.env` for a lightweight lexicon sentiment fallback (keep it the same for
training and serving).
