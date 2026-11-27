"""Generate a realistic synthetic student engagement dataset."""
import numpy as np
import pandas as pd
from app import config

POS_TEXT = ["I enjoy the course and the lectures are clear", "Great content, feeling motivated",
            "The material is interesting and helpful", "I am learning a lot and feel confident"]
NEG_TEXT = ["I feel lost and confused in class", "The course is boring and I am falling behind",
            "I am stressed and thinking of giving up", "Too difficult, I feel alone and overwhelmed"]
NEU_TEXT = ["", "", "Okay overall", "No comments"]


def generate(n: int = 1000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    risk = rng.beta(2, 3, n)  # latent disengagement
    df = pd.DataFrame({
        "student_id": [f"S{i:04d}" for i in range(n)],
        "name": [f"Student {i}" for i in range(n)],
        "attendance_rate": np.clip(1 - risk * 0.9 + rng.normal(0, 0.08, n), 0, 1),
        "login_frequency": np.clip(10 - risk * 9 + rng.normal(0, 1.5, n), 0, 14),
        "assignment_submission_rate": np.clip(1 - risk * 0.95 + rng.normal(0, 0.1, n), 0, 1),
        "avg_grade": np.clip(85 - risk * 40 + rng.normal(0, 7, n), 0, 100),
        "grade_trend": rng.normal(-risk * 15 + 3, 4, n),
        "days_since_last_login": np.clip(rng.poisson(1 + risk * 14), 0, 30),
        "forum_posts": rng.poisson(np.clip(6 - risk * 7, 0.1, None)),
    })
    texts = []
    for r in risk:
        pool = NEG_TEXT if r > 0.55 else POS_TEXT if r < 0.25 else NEU_TEXT
        texts.append(str(rng.choice(pool)))
    df["feedback_text"] = texts
    p = 1 / (1 + np.exp(-(risk - 0.45) * 9))
    df["dropout"] = (rng.random(n) < p).astype(int)
    return df.round(3)


if __name__ == "__main__":
    config.DATA_PATH.parent.mkdir(exist_ok=True)
    generate().to_csv(config.DATA_PATH, index=False)
    print(f"Saved dataset to {config.DATA_PATH}")
