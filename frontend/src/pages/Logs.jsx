import { Fragment, useEffect, useState } from "react";
import { api } from "../api.js";
import PageTitle from "../components/PageTitle.jsx";

export default function Logs() {
  const [data, setData] = useState({ results: [], count: 0 });
  const [query, setQuery] = useState({ page: 1, verdict: "", search: "" });
  const [open, setOpen] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const id = setInterval(() => setQuery((q) => ({ ...q })), 5000);
    return () => clearInterval(id);
  }, []);

  useEffect(() => {
    let current = true;
    api(`logs/?${new URLSearchParams(query)}`)
      .then((d) => { if (current) { setData(d); setError(""); } })
      .catch((e) => current && setError(e.message));
    return () => { current = false; };
  }, [query]);

  const filter = (patch) => setQuery({ ...query, page: 1, ...patch });

  return (
    <>
    <PageTitle eyebrow="Logs" before="Every verdict," accent="on record" />
    <div className="card">
      <h3>Logs ({data.count})</h3>
      <input placeholder="Search address or subject" value={query.search}
             onChange={(e) => filter({ search: e.target.value })} />
      <select value={query.verdict} onChange={(e) => filter({ verdict: e.target.value })}>
        <option value="">All</option><option value="alert">Alert</option><option value="safe">Safe</option>
      </select>
      {error && <p className="error">{error}</p>}
      <div className="scroll">
        <table>
          <thead><tr><th>Date</th><th>Sender</th><th>Subject</th><th>Verdict</th><th>Closest</th><th>Score</th><th>Patterns</th></tr></thead>
          <tbody>
            {data.results.map((l) => (
              <Fragment key={l.id}>
                <tr onClick={() => setOpen(open === l.id ? null : l.id)}>
                  <td>{new Date(l.created_at).toLocaleString()}</td>
                  <td>{l.address}</td><td>{l.subject}</td>
                  <td><span className={`badge ${l.verdict}`}>{l.verdict}</span></td>
                  <td>{l.closest_domain}</td><td>{l.score.toFixed(2)}</td>
                  <td>{(l.matched_rules || []).join(", ")}</td>
                </tr>
                {open === l.id && <tr><td colSpan="7"><pre>{l.body || "(empty body)"}</pre></td></tr>}
              </Fragment>
            ))}
          </tbody>
        </table>
      </div>
      <button disabled={!data.previous} onClick={() => setQuery({ ...query, page: query.page - 1 })}>Previous</button>
      <button disabled={!data.next} onClick={() => setQuery({ ...query, page: query.page + 1 })}>Next</button>
    </div>
    </>
  );
}
