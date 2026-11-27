import io
import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.schemas import StudentRecord, Prediction
from app.services import alerts as alert_svc
from app.services.risk_model import predict

app = FastAPI(title="Silent Dropout Detector API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_methods=["*"],
    allow_headers=["*"],
)


def _row_to_prediction(r) -> dict:
    return {
        "student_id": str(r["student_id"]), "name": r["name"],
        "dropout_probability": float(r["dropout_probability"]), "risk_level": r["risk_level"],
        "sentiment_score": round(float(r["sentiment_score"]), 3), "reasons": r["reasons"],
    }


async def _raise_alerts(result: pd.DataFrame) -> int:
    count = 0
    for _, r in result[result["risk_level"] == "HIGH"].iterrows():
        alert = alert_svc.save_alert(str(r["student_id"]), r["name"], float(r["dropout_probability"]),
                                     r["risk_level"], r["reasons"])
        await alert_svc.manager.broadcast(alert)  # real-time push to dashboards
        alert_svc.send_email(alert)
        count += 1
    return count


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict", response_model=Prediction)
async def predict_student(student: StudentRecord):
    try:
        result = predict(pd.DataFrame([student.model_dump()]))
    except FileNotFoundError as e:
        raise HTTPException(503, str(e))
    await _raise_alerts(result)
    return _row_to_prediction(result.iloc[0])


@app.post("/predict/batch")
async def predict_batch(file: UploadFile = File(...)):
    """Upload a CSV of students; returns risk for each and raises alerts for HIGH risk."""
    if not file.filename.endswith(".csv"):
        raise HTTPException(400, "Upload a .csv file")
    df = pd.read_csv(io.BytesIO(await file.read()))
    try:
        result = predict(df)
    except FileNotFoundError as e:
        raise HTTPException(503, str(e))
    alerts_raised = await _raise_alerts(result)
    summary = result["risk_level"].value_counts().to_dict()
    return {
        "total": len(result), "alerts_raised": alerts_raised, "summary": summary,
        "students": [_row_to_prediction(r) for _, r in result.sort_values(
            "dropout_probability", ascending=False).iterrows()],
    }


@app.get("/alerts")
def get_alerts(only_open: bool = True):
    return alert_svc.list_alerts(only_open)


@app.patch("/alerts/{alert_id}/resolve")
def resolve(alert_id: int):
    if not alert_svc.resolve_alert(alert_id):
        raise HTTPException(404, "Alert not found")
    return {"resolved": True}


@app.websocket("/ws/alerts")
async def alerts_ws(ws: WebSocket):
    await alert_svc.manager.connect(ws)
    try:
        while True:
            await ws.receive_text()  # keep-alive
    except WebSocketDisconnect:
        alert_svc.manager.disconnect(ws)
