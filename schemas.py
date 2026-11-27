from typing import List, Optional
from pydantic import BaseModel, Field


class StudentRecord(BaseModel):
    student_id: str
    name: str = "Unknown"
    attendance_rate: float = Field(..., ge=0, le=1)
    login_frequency: float = Field(..., ge=0, description="Logins per week")
    assignment_submission_rate: float = Field(..., ge=0, le=1)
    avg_grade: float = Field(..., ge=0, le=100)
    grade_trend: float = Field(0.0, description="Change in grade over last term")
    days_since_last_login: int = Field(..., ge=0)
    forum_posts: int = Field(0, ge=0)
    feedback_text: Optional[str] = ""


class Prediction(BaseModel):
    student_id: str
    name: str
    dropout_probability: float
    risk_level: str
    sentiment_score: float
    reasons: List[str]
