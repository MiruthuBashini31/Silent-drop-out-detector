import { classify, currentScore, STATUS } from "../utils/risk.js";

export default function Summary({ students }) {
  const counts = { silent: 0, drifting: 0, engaged: 0 };
  students.forEach((s) => counts[classify(currentScore(s))]++);
  const total = students.length || 1;

  return (
    <section className="summary" aria-label="Class overview">
      <div className="summary__row">
        {Object.keys(STATUS).map((key) => (
          <div key={key} className={`stat stat--${key}`}>
            <span className="stat__num">{counts[key]}</span>
            <span className="stat__label">
              {STATUS[key].label} <span className="stat__hint">{STATUS[key].hint}</span>
            </span>
          </div>
        ))}
      </div>
      <div className="split" role="img" aria-label="Share of students by engagement status">
        {Object.keys(STATUS).map((key) => (
          <span
            key={key}
            className={`split__part split__part--${key}`}
            style={{ width: `${(counts[key] / total) * 100}%` }}
          />
        ))}
      </div>
    </section>
  );
}
