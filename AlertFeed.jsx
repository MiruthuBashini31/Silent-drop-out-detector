import { timeLabel } from "../utils/risk.js";

export default function AlertFeed({ alerts, onSelect }) {
  return (
    <aside className="feed" aria-label="Alerts">
      <h2 className="feed__title">Alerts</h2>
      {alerts.length === 0 ? (
        <p className="muted">No alerts yet. New ones appear here as soon as a student goes quiet.</p>
      ) : (
        <ul className="feed__list" aria-live="polite">
          {alerts.map((a) => (
            <li key={a.id} className="alert">
              <button type="button" className="alert__btn" onClick={() => onSelect(a.studentId)}>
                <span className="alert__name">{a.name}</span>
                <span className="alert__text">{a.text}</span>
                <time className="alert__time">{timeLabel(a.at)}</time>
              </button>
            </li>
          ))}
        </ul>
      )}
    </aside>
  );
}
