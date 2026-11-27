import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { fetchStudents, markContacted, subscribeToUpdates } from "./api/client.js";
import { classify, currentScore, drop } from "./utils/risk.js";
import Summary from "./components/Summary.jsx";
import Filters from "./components/Filters.jsx";
import StudentTable from "./components/StudentTable.jsx";
import AlertFeed from "./components/AlertFeed.jsx";
import StudentDrawer from "./components/StudentDrawer.jsx";

let alertCounter = 0;
const makeAlert = (student, score) => ({
  id: ++alertCounter,
  studentId: student.id,
  name: student.name,
  text: `Engagement fell to ${score} and is now in the silent range.`,
  at: new Date(),
});

export default function App() {
  const [students, setStudents] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [status, setStatus] = useState("loading"); // loading | ready | error
  const [selectedId, setSelectedId] = useState(null);
  const [filters, setFilters] = useState({ query: "", status: "all", className: "all", sort: "lowest" });

  const studentsRef = useRef([]);
  useEffect(() => {
    studentsRef.current = students;
  }, [students]);

  const load = useCallback(async () => {
    setStatus("loading");
    try {
      const data = await fetchStudents();
      setStudents(data);
      setAlerts(
        data
          .filter((s) => classify(currentScore(s)) === "silent")
          .map((s) => makeAlert(s, currentScore(s)))
      );
      setStatus("ready");
    } catch {
      setStatus("error");
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  // Live updates from the model
  useEffect(() => {
    if (status !== "ready") return;
    return subscribeToUpdates(
      ({ studentId, score }) => {
        const before = studentsRef.current.find((s) => s.id === studentId);
        if (!before) return;
        const wasSilent = classify(currentScore(before)) === "silent";
        setStudents((prev) =>
          prev.map((s) =>
            s.id === studentId ? { ...s, weekly: [...s.weekly.slice(0, -1), score] } : s
          )
        );
        if (!wasSilent && classify(score) === "silent") {
          setAlerts((prev) => [makeAlert(before, score), ...prev]);
        }
      },
      () => studentsRef.current
    );
  }, [status]);

  const handleContacted = useCallback(async (id) => {
    await markContacted(id);
    setStudents((prev) => prev.map((s) => (s.id === id ? { ...s, contacted: true } : s)));
  }, []);

  const classes = useMemo(() => [...new Set(students.map((s) => s.className))].sort(), [students]);

  const visible = useMemo(() => {
    const q = filters.query.trim().toLowerCase();
    const list = students.filter(
      (s) =>
        (!q || s.name.toLowerCase().includes(q)) &&
        (filters.status === "all" || classify(currentScore(s)) === filters.status) &&
        (filters.className === "all" || s.className === filters.className)
    );
    const sorters = {
      lowest: (a, b) => currentScore(a) - currentScore(b),
      drop: (a, b) => drop(a) - drop(b),
      name: (a, b) => a.name.localeCompare(b.name),
    };
    return list.sort(sorters[filters.sort]);
  }, [students, filters]);

  const selected = students.find((s) => s.id === selectedId);
  const closeDrawer = useCallback(() => setSelectedId(null), []);

  return (
    <div className="app">
      <header className="top">
        <h1>Student Silent Detector</h1>
        <p className="muted">
          Students who have gone quiet, ranked so you can reach out before they fall behind.
        </p>
      </header>

      {status === "loading" && <p className="state">Loading students…</p>}

      {status === "error" && (
        <div className="state">
          <p className="empty__title">Could not load students</p>
          <p>Make sure the backend is running at the address in your .env file, then try again.</p>
          <button type="button" className="btn" onClick={load}>Try again</button>
        </div>
      )}

      {status === "ready" && (
        <>
          <Summary students={students} />
          <main className="layout">
            <div>
              <Filters filters={filters} setFilters={setFilters} classes={classes} />
              <StudentTable students={visible} onSelect={setSelectedId} selectedId={selectedId} />
            </div>
            <AlertFeed alerts={alerts} onSelect={setSelectedId} />
          </main>
        </>
      )}

      {selected && (
        <StudentDrawer student={selected} onClose={closeDrawer} onContacted={handleContacted} />
      )}
    </div>
  );
}
