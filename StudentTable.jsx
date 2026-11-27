import QuietBars from "./QuietBars.jsx";
import StatusBadge from "./StatusBadge.jsx";
import { classify, currentScore, drop } from "../utils/risk.js";

export default function StudentTable({ students, onSelect, selectedId }) {
  if (!students.length) {
    return (
      <div className="empty">
        <p className="empty__title">No students match these filters</p>
        <p>Clear the search or choose another status to see more of the class.</p>
      </div>
    );
  }

  return (
    <div className="table-wrap">
      <table className="table">
        <thead>
          <tr>
            <th scope="col">Student</th>
            <th scope="col">Last 8 weeks</th>
            <th scope="col" className="num">Score</th>
            <th scope="col" className="num">Change</th>
            <th scope="col">Status</th>
            <th scope="col" className="num">Last active</th>
          </tr>
        </thead>
        <tbody>
          {students.map((s) => {
            const score = currentScore(s);
            const d = drop(s);
            return (
              <tr key={s.id} className={s.id === selectedId ? "is-selected" : ""}>
                <th scope="row">
                  <button type="button" className="link" onClick={() => onSelect(s.id)}>
                    {s.name}
                  </button>
                  <span className="muted">{s.className}{s.contacted ? " · Contacted" : ""}</span>
                </th>
                <td><QuietBars weekly={s.weekly} /></td>
                <td className="num">{score}</td>
                <td className={`num ${d < 0 ? "neg" : ""}`}>{d > 0 ? `+${d}` : d}</td>
                <td><StatusBadge status={classify(score)} /></td>
                <td className="num">{s.lastActiveDays === 0 ? "Today" : `${s.lastActiveDays}d ago`}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
