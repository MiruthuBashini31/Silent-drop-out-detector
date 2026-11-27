import { STATUS } from "../utils/risk.js";

export default function Filters({ filters, setFilters, classes }) {
  const set = (patch) => setFilters((f) => ({ ...f, ...patch }));
  return (
    <div className="filters">
      <label className="field field--grow">
        <span className="sr-only">Search students</span>
        <input
          type="search"
          placeholder="Search by name"
          value={filters.query}
          onChange={(e) => set({ query: e.target.value })}
        />
      </label>

      <div className="seg" role="group" aria-label="Filter by status">
        {["all", ...Object.keys(STATUS)].map((key) => (
          <button
            key={key}
            type="button"
            className={filters.status === key ? "seg__btn is-on" : "seg__btn"}
            aria-pressed={filters.status === key}
            onClick={() => set({ status: key })}
          >
            {key === "all" ? "All" : STATUS[key].label}
          </button>
        ))}
      </div>

      <label className="field">
        <span className="sr-only">Class</span>
        <select value={filters.className} onChange={(e) => set({ className: e.target.value })}>
          <option value="all">All classes</option>
          {classes.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
      </label>

      <label className="field">
        <span className="sr-only">Sort by</span>
        <select value={filters.sort} onChange={(e) => set({ sort: e.target.value })}>
          <option value="lowest">Lowest engagement</option>
          <option value="drop">Biggest drop</option>
          <option value="name">Name</option>
        </select>
      </label>
    </div>
  );
}
