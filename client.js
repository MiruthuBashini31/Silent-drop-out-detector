import { MOCK_STUDENTS } from "../data/mockStudents.js";

const USE_MOCK = import.meta.env.VITE_USE_MOCK !== "false";
const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const WS = import.meta.env.VITE_WS_URL || "ws://localhost:8000";

const delay = (ms) => new Promise((r) => setTimeout(r, ms));

/** GET /api/students -> Student[] */
export async function fetchStudents() {
  if (USE_MOCK) {
    await delay(500);
    return structuredClone(MOCK_STUDENTS);
  }
  const res = await fetch(`${API}/api/students`);
  if (!res.ok) throw new Error(`Could not load students (${res.status})`);
  return res.json();
}

/** POST /api/students/:id/contacted */
export async function markContacted(id) {
  if (USE_MOCK) {
    await delay(300);
    return { ok: true };
  }
  const res = await fetch(`${API}/api/students/${id}/contacted`, { method: "POST" });
  if (!res.ok) throw new Error(`Could not update student (${res.status})`);
  return res.json();
}

/**
 * Live engagement updates.
 * Backend event shape: { studentId: string, score: number }
 * Returns a function that stops the subscription.
 */
export function subscribeToUpdates(onEvent, getStudents) {
  if (USE_MOCK) {
    // Simulates the model scoring a new week of activity every few seconds.
    const timer = setInterval(() => {
      const candidates = getStudents().filter((s) => s.weekly[s.weekly.length - 1] >= 36);
      if (!candidates.length) return;
      const pick = candidates[Math.floor(Math.random() * candidates.length)];
      const score = Math.max(8, pick.weekly[pick.weekly.length - 1] - (6 + Math.floor(Math.random() * 10)));
      onEvent({ studentId: pick.id, score });
    }, 15000);
    return () => clearInterval(timer);
  }

  let socket;
  let closed = false;
  const connect = () => {
    socket = new WebSocket(`${WS}/ws/updates`);
    socket.onmessage = (msg) => onEvent(JSON.parse(msg.data));
    socket.onclose = () => {
      if (!closed) setTimeout(connect, 3000);
    };
  };
  connect();
  return () => {
    closed = true;
    socket?.close();
  };
}
