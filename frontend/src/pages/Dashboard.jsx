import { useEffect, useState } from "react";
import { api } from "../api.js";
import PageTitle from "../components/PageTitle.jsx";

const shortDate = (iso) =>
  new Date(`${iso}T00:00`).toLocaleDateString("en-US", { month: "short", day: "numeric" });

function Hook() {
  return (
    <svg width="18" height="22" viewBox="0 0 18 22" fill="none" stroke="currentColor"
         strokeWidth="2" strokeLinecap="round" aria-hidden="true">
      <circle cx="12" cy="4" r="2.5" />
      <path d="M12 7v8a5 5 0 0 1-10 0v-2l3 2" />
    </svg>
  );
}

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    const load = () =>
      api("stats/").then((s) => { setStats(s); setError(""); }).catch((e) => setError(e.message));
    load();
    const id = setInterval(load, 10000);
    return () => clearInterval(id);
  }, []);

  if (!stats) return <p className={error ? "error" : ""}>{error || "Loading…"}</p>;
  const max = Math.max(1, ...stats.days.map((d) => d.total));
  const topMax = Math.max(1, stats.total);
  const rate = stats.total ? Math.round((100 * stats.alerts) / stats.total) : 0;
  const tiles = [["Analyzed", stats.total], ["Alerts", stats.alerts], ["Safe", stats.safe], ["Alert rate", `${rate}%`]];

  return (
    <>
      <PageTitle eyebrow="Overview" before="Every email," accent="checked" after="before it reaches you" />
      {error && <p className="error">{error}</p>}
      <div className="tiles">
        {tiles.map(([label, value]) => (
          <div className="card tile" key={label}><span>{label}</span><strong>{value}</strong></div>
        ))}
      </div>
      <div className="panels">
        <section className="card">
          <h3>Last 7 days</h3>
          <div className="chart">
            {stats.days.map((d) => (
              <div className="day" key={d.date} title={`${d.alerts} alerts, ${d.total - d.alerts} safe`}>
                <b>{d.alerts}/{d.total}</b>
                <div className="column">
                  {d.total > 0 && (
                    <div className="stack" style={{ height: `${(100 * d.total) / max}%` }}>
                      <div className="safe-part" style={{ flex: d.total - d.alerts }} />
                      <div className="alert-part" style={{ flex: d.alerts }} />
                    </div>
                  )}
                </div>
                <small>{shortDate(d.date)}</small>
              </div>
            ))}
          </div>
          <div className="legend"><span className="alert-key">Alerts</span><span className="safe-key">Safe</span></div>
        </section>
        <section className="card">
          <h3>Most imitated domains</h3>
          {stats.top_targets.length === 0 && <p>No alerts yet.</p>}
          {stats.top_targets.map((t) => (
            <div className="target" key={t.closest_domain}>
              <Hook />
              <div>
                <span>{t.closest_domain}</span>
                <div className="meter"><i style={{ width: `${(100 * t.count) / topMax}%` }} /></div>
              </div>
              <strong>{t.count}</strong>
            </div>
          ))}
        </section>
      </div>
    </>
  );
}
