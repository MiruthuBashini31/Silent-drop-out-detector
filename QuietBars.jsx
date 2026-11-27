import { classify } from "../utils/risk.js";

// Eight weekly bars. Silent students' bars visibly thin out toward the right.
export default function QuietBars({ weekly, height = 28, width = 8, gap = 3 }) {
  const status = classify(weekly[weekly.length - 1]);
  const total = weekly.length * (width + gap) - gap;
  return (
    <svg
      className={`bars bars--${status}`}
      width={total}
      height={height}
      viewBox={`0 0 ${total} ${height}`}
      role="img"
      aria-label={`Engagement over the last ${weekly.length} weeks, now ${weekly[weekly.length - 1]} out of 100`}
    >
      {weekly.map((v, i) => {
        const h = Math.max(2, (v / 100) * height);
        return (
          <rect
            key={i}
            x={i * (width + gap)}
            y={height - h}
            width={width}
            height={h}
            rx="2"
            opacity={0.35 + 0.65 * (i / (weekly.length - 1))}
          />
        );
      })}
    </svg>
  );
}
