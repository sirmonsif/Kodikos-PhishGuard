import { useEffect, useState } from "react";
import { api, download } from "../api.js";
import PageTitle from "../components/PageTitle.jsx";

export default function Applications() {
  const [data, setData] = useState({ results: [], count: 0 });
  const [page, setPage] = useState(1);
  const [error, setError] = useState("");

  const load = () => api(`applications/?page=${page}`).then(setData);
  useEffect(() => {
    const refresh = () => load().catch((e) => setError(e.message));
    refresh();
    const id = setInterval(refresh, 5000);
    return () => clearInterval(id);
  }, [page]);

  async function run(action) {
    setError("");
    try { await action(); await load(); }
    catch (e) { setError(e.message); }
  }
  const block = (a) =>
    window.confirm(`Block the file ${a.cv_name}?`) &&
    run(() => api(`applications/${a.id}/block/`, { method: "POST" }));
  const remove = (a) =>
    window.confirm(`Delete the application from ${a.full_name}?`) &&
    run(() => api(`applications/${a.id}/`, { method: "DELETE" }));

  return (
    <>
      <PageTitle eyebrow="Applications" before="Every CV," accent="scanned" after="before you open it" />
      {error && <p className="error">{error}</p>}
      <div className="card">
        <h3>Applications ({data.count})</h3>
        <div className="scroll">
          <table>
            <thead><tr><th>Date</th><th>Applicant</th><th>Position</th><th>CV</th><th>Verdict</th><th /></tr></thead>
            <tbody>
              {data.results.map((a) => (
                <tr key={a.id}>
                  <td>{new Date(a.created_at).toLocaleString()}</td>
                  <td>{a.full_name}<br /><small>{a.email}<br />{a.phone}</small></td>
                  <td title={a.description}>{a.position}</td>
                  <td title={a.cv_sha256}>{a.cv_name}</td>
                  <td>
                    <span className={`badge ${a.verdict}`}>{a.verdict}</span>
                    {a.reasons.map((r) => <div key={r}><small>{r}</small></div>)}
                  </td>
                  <td className="actions">
                    {a.verdict === "safe" && (
                      <>
                        <button onClick={() => run(() => download(`applications/${a.id}/download/`, a.cv_name))}>Download</button>
                        <button onClick={() => block(a)}>Block</button>
                      </>
                    )}
                    <button className="danger" onClick={() => remove(a)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <button disabled={!data.previous} onClick={() => setPage(page - 1)}>Previous</button>
        <button disabled={!data.next} onClick={() => setPage(page + 1)}>Next</button>
      </div>
    </>
  );
}
