import { STATUS } from "../utils/risk.js";

export default function StatusBadge({ status }) {
  return <span className={`badge badge--${status}`}>{STATUS[status].label}</span>;
}
