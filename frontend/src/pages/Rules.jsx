import { useEffect, useState } from "react";
import { api } from "../api.js";
import PageTitle from "../components/PageTitle.jsx";
import Patterns from "./Patterns.jsx";
import FileRules from "./FileRules.jsx";

export default function Rules() {
  const [domains, setDomains] = useState([]);
  const [threshold, setThreshold] = useState("");
  const [name, setName] = useState("");
  const [editing, setEditing] = useState(null);
  const [message, setMessage] = useState("");

  const load = () => api("domains/").then(setDomains);
  useEffect(() => {
    load().catch((e) => setMessage(e.message));
    api("settings/").then((s) => setThreshold(s.threshold)).catch((e) => setMessage(e.message));
  }, []);

  async function run(action, done) {
    try { await action(); setMessage(done); await load(); }
    catch (e) { setMessage(e.message); }
  }
  const saveThreshold = (e) => {
    e.preventDefault();
    run(() => api("settings/", { method: "PUT", body: { threshold: Number(threshold) } }), "Threshold saved.");
  };
  const saveDomain = (e) => {
    e.preventDefault();
    run(async () => {
      await api(editing ? `domains/${editing}/` : "domains/",
        { method: editing ? "PUT" : "POST", body: { domain: name } });
      setName(""); setEditing(null);
    }, "Domain saved.");
  };
  const remove = (d) =>
    window.confirm(`Delete ${d.domain}?`) &&
    run(() => api(`domains/${d.id}/`, { method: "DELETE" }), "Domain deleted.");

  return (
    <>
      <PageTitle eyebrow="Rules" before="Decide what gets" accent="flagged" />
      {message && <p>{message}</p>}
      <form className="card" onSubmit={saveThreshold}>
        <h3>Alert threshold</h3>
        <input type="number" min="0" max="1" step="0.01" value={threshold}
               onChange={(e) => setThreshold(e.target.value)} required />
        <button>Save</button>
      </form>
      <form className="card" onSubmit={saveDomain}>
        <h3>{editing ? "Edit domain" : "Add trusted domain"}</h3>
        <input value={name} onChange={(e) => setName(e.target.value)} placeholder="example.com" required />
        <button>{editing ? "Update" : "Add"}</button>
        {editing && <button type="button" onClick={() => { setEditing(null); setName(""); }}>Cancel</button>}
      </form>
      <div className="card">
        <table><tbody>
          {domains.map((d) => (
            <tr key={d.id}>
              <td>{d.domain}</td>
              <td className="actions">
                <button onClick={() => { setEditing(d.id); setName(d.domain); }}>Edit</button>
                <button className="danger" onClick={() => remove(d)}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody></table>
      </div>
      <Patterns />
      <FileRules />
    </>
  );
}
