import { useEffect, useState } from "react";
import { api } from "../api.js";

const EMPTY = { name: "", pattern: "", is_regex: false, active: true };

export default function Patterns() {
  const [rules, setRules] = useState([]);
  const [form, setForm] = useState(EMPTY);
  const [message, setMessage] = useState("");

  const load = () => api("patterns/").then(setRules);
  useEffect(() => { load().catch((e) => setMessage(e.message)); }, []);

  async function run(action, done) {
    try { await action(); setMessage(done); await load(); }
    catch (e) { setMessage(e.message); }
  }
  const save = (e) => {
    e.preventDefault();
    run(async () => {
      await api(form.id ? `patterns/${form.id}/` : "patterns/",
        { method: form.id ? "PUT" : "POST", body: form });
      setForm(EMPTY);
    }, "Rule saved.");
  };
  const toggle = (r) =>
    run(() => api(`patterns/${r.id}/`, { method: "PATCH", body: { active: !r.active } }), "Rule updated.");
  const remove = (r) =>
    window.confirm(`Delete ${r.name}?`) &&
    run(() => api(`patterns/${r.id}/`, { method: "DELETE" }), "Rule deleted.");
  const set = (patch) => setForm({ ...form, ...patch });

  return (
    <>
      <form className="card" onSubmit={save}>
        <h3>{form.id ? "Edit pattern rule" : "Add pattern rule"}</h3>
        <input placeholder="Rule name" value={form.name} onChange={(e) => set({ name: e.target.value })} required />
        <input placeholder="Word, phrase or regex" value={form.pattern}
               onChange={(e) => set({ pattern: e.target.value })} required />
        <label className="check">
          <input type="checkbox" checked={form.is_regex} onChange={(e) => set({ is_regex: e.target.checked })} />
          Regular expression
        </label>
        <button>{form.id ? "Update" : "Add"}</button>
        {form.id && <button type="button" onClick={() => setForm(EMPTY)}>Cancel</button>}
        {message && <p>{message}</p>}
      </form>
      <div className="card scroll">
        <h3>Body and subject patterns</h3>
        <table><tbody>
          {rules.map((r) => (
            <tr key={r.id} className={r.active ? "" : "off"}>
              <td>{r.name}</td>
              <td><code>{r.pattern}</code></td>
              <td>{r.is_regex ? "regex" : "text"}</td>
              <td className="actions">
                <button onClick={() => toggle(r)}>{r.active ? "Disable" : "Enable"}</button>
                <button onClick={() => setForm(r)}>Edit</button>
                <button className="danger" onClick={() => remove(r)}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody></table>
      </div>
    </>
  );
}
