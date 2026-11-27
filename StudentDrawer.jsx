import { useEffect, useRef, useState } from "react";
import QuietBars from "./QuietBars.jsx";
import StatusBadge from "./StatusBadge.jsx";
import { classify, currentScore, drop, nextStep, sentimentLabel } from "../utils/risk.js";

export default function StudentDrawer({ student, onClose, onContacted }) {
  const closeRef = useRef(null);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    closeRef.current?.focus();
    const onKey = (e) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [student.id, onClose]);

  const score = currentScore(student);
  const status = classify(score);

  async function handleContacted() {
    setSaving(true);
    setError("");
    try {
      await onContacted(student.id);
    } catch (e) {
      setError("Could not save. Check your connection and try again.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <div className="scrim" onClick={onClose} />
      <section className="drawer" role="dialog" aria-modal="true" aria-label={`${student.name} details`}>
        <header className="drawer__head">
          <div>
            <h2>{student.name}</h2>
            <p className="muted">{student.className}</p>
          </div>
          <button ref={closeRef} type="button" className="btn btn--ghost" onClick={onClose}>
            Close
          </button>
        </header>

        <div className="drawer__score">
          <div>
            <span className="drawer__num">{score}</span>
            <span className="muted"> / 100 engagement</span>
          </div>
          <StatusBadge status={status} />
        </div>

        <QuietBars weekly={student.weekly} height={72} width={22} gap={8} />
        <p className="muted drawer__caption">
          {drop(student) < 0
            ? `Down ${Math.abs(drop(student))} points since the first three weeks.`
            : "Steady since the first three weeks."}
        </p>

        <h3>Signals this week</h3>
        <dl className="signals">
          <div><dt>Logins</dt><dd>{student.logins7d}</dd></div>
          <div><dt>Work submitted on time</dt><dd>{Math.round(student.onTime * 100)}%</dd></div>
          <div><dt>Forum posts</dt><dd>{student.forumPosts}</dd></div>
          <div><dt>Last active</dt><dd>{student.lastActiveDays === 0 ? "Today" : `${student.lastActiveDays} days ago`}</dd></div>
        </dl>

        <h3>What their messages say</h3>
        <p className="quote">“{student.note}”</p>
        <p className="muted">Tone of recent messages: {sentimentLabel(student.sentiment)}</p>

        <h3>Suggested next step</h3>
        <p>{nextStep(student)}</p>

        {status !== "engaged" && (
          <div className="drawer__actions">
            <button
              type="button"
              className="btn"
              onClick={handleContacted}
              disabled={saving || student.contacted}
            >
              {student.contacted ? "Marked as contacted" : saving ? "Saving…" : "Mark as contacted"}
            </button>
            {error && <p className="error" role="alert">{error}</p>}
          </div>
        )}
      </section>
    </>
  );
}
