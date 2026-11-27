// Engagement score runs 0-100. These cut-offs mirror the model's output bands.
export const THRESHOLDS = { silent: 35, drifting: 60 };

export const STATUS = {
  silent: { label: "Silent", hint: "Needs outreach" },
  drifting: { label: "Drifting", hint: "Keep an eye on" },
  engaged: { label: "Engaged", hint: "On track" },
};

export function classify(score) {
  if (score < THRESHOLDS.silent) return "silent";
  if (score < THRESHOLDS.drifting) return "drifting";
  return "engaged";
}

const avg = (xs) => xs.reduce((a, b) => a + b, 0) / xs.length;

export const currentScore = (s) => s.weekly[s.weekly.length - 1];

// Change between the first three weeks and the latest week
export function drop(s) {
  return Math.round(currentScore(s) - avg(s.weekly.slice(0, 3)));
}

export function sentimentLabel(v) {
  if (v <= -0.35) return "Negative";
  if (v >= 0.25) return "Positive";
  return "Neutral";
}

export function nextStep(s) {
  const status = classify(currentScore(s));
  if (status === "silent" && s.sentiment <= -0.35)
    return "Reach out in person this week. Their messages suggest they are struggling, not just absent.";
  if (status === "silent")
    return "Send a short check-in and offer a catch-up plan for missed work.";
  if (status === "drifting")
    return "Watch for one more week and nudge them about the next upcoming deadline.";
  return "No action needed.";
}

export function timeLabel(date) {
  return new Date(date).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}
