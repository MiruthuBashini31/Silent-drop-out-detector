# Student Silent Detector: Frontend

React dashboard for the **Student Silent Detector**, an AI-based early warning system that spots disengaged students from behavioral data and alerts teachers in time to step in.

The Python side (Pandas, Scikit-learn, Transformers for NLP) scores each student's engagement. This frontend shows those scores to teachers and counselors.

## What it does

- Class overview: how many students are silent, drifting or engaged
- Student table with an 8-week engagement trend, score, change and last-active time
- Search, status and class filters, plus sorting by lowest score or biggest drop
- Live alerts when a student's score falls into the silent range
- Student detail panel: weekly signals (logins, on-time work, forum posts), tone of recent messages from the NLP model, and a suggested next step
- "Mark as contacted" so the team knows who has already been reached
- Keyboard accessible, responsive down to mobile, respects reduced motion

## Tech stack

React 18, Vite, plain CSS. No UI library and no chart library: the trend charts are hand-written SVG.

## Getting started

```bash
npm install
cp .env.example .env
npm run dev
```

Open http://localhost:5173. It runs on built-in sample data by default (`VITE_USE_MOCK=true`), and simulates a new alert every 15 seconds so you can see the live behavior.

## Connecting the Python backend

Set `VITE_USE_MOCK=false` in `.env` and point `VITE_API_URL` / `VITE_WS_URL` at your backend. The frontend expects:

| Endpoint | Purpose |
| --- | --- |
| `GET /api/students` | List of students (shape below) |
| `POST /api/students/:id/contacted` | Mark a student as contacted |
| `WS /ws/updates` | Pushes `{ "studentId": "s01", "score": 28 }` when a score changes |

```json
{
  "id": "s01",
  "name": "Student name",
  "className": "CSE-A",
  "weekly": [78, 74, 70, 61, 48, 39, 31, 24],
  "logins7d": 1,
  "onTime": 0.2,
  "forumPosts": 0,
  "sentiment": -0.52,
  "lastActiveDays": 6,
  "note": "Most recent message text",
  "contacted": false
}
```

`weekly` holds engagement scores from 0 to 100, oldest first. `sentiment` runs from -1 to 1 and comes from the Transformer model.

## Project structure

```
src/
  api/          API client with sample-data mode and WebSocket updates
  components/   Summary, Filters, StudentTable, AlertFeed, StudentDrawer, QuietBars
  data/         Sample students
  utils/        Status thresholds and next-step rules
  App.jsx       State, filtering, live updates
```

## Status bands

| Score | Status |
| --- | --- |
| Below 35 | Silent |
| 35 to 59 | Drifting |
| 60 and above | Engaged |

Change the cut-offs in `src/utils/risk.js` to match your model.
