import { useEffect, useState } from "react";
import { api } from "../api.js";

function RuleList({ title, path, field, placeholder, hexOption }) {
  const empty = { name: "", [field]: "", ...(hexOption && { is_hex: false }) };
  const [rules, setRules] = useState([]);
  const [form, setForm] = useState(empty);
  const [message, setMessage] = useState("");
  const load = () => api(`${path}/`).then(setRules);
  useEffect(() => { load().catch((e) => setMessage(e.message)); }, []);

  async function run(action, done) {
    try { await action(); setMessage(done); await load(); }
    catch (e) { setMessage(e.message); }
  }
  const save = (e) => {
    e.preventDefault();
    run(async () => {
      await api(form.id ? `${path}/${form.id}/` : `${path}/`,
        { method: form.id ? "PUT" : "POST", body: form });
      setForm(empty);
    }, "Rule saved.");
  };

  return (
    <div className="card">
      <h3>{title}</h3>
      <form onSubmit={save}>
        <input placeholder="Rule name" value={form.name} required
               onChange={(e) => setForm({ ...form, name: e.target.value })} />
        <input placeholder={placeholder} value={form[field]} required
               onChange={(e) => setForm({ ...form, [field]: e.target.value })} />
        {hexOption && (
          <label className="check">
            <input type="checkbox" checked={form.is_hex}
                   onChange={(e) => setForm({ ...form, is_hex: e.target.checked })} />
            Value is hexadecimal
          </label>
        )}
        <button>{form.id ? "Update" : "Add"}</button>
        {form.id && <button type="button" onClick={() => setForm(empty)}>Cancel</button>}
      </form>
      {message && <p>{message}</p>}
      <div className="scroll">
        <table><tbody>
          {rules.map((r) => (
            <tr key={r.id} className={r.active ? "" : "off"}>
              <td>{r.name}</td>
              <td><code>{r[field]}</code>{r.is_hex && " (hex)"}</td>
              <td className="actions">
                <button onClick={() => run(() => api(`${path}/${r.id}/`, { method: "PATCH", body: { active: !r.active } }), "Rule updated.")}>
                  {r.active ? "Disable" : "Enable"}
                </button>
                <button onClick={() => setForm(r)}>Edit</button>
                <button className="danger" onClick={() => window.confirm(`Delete ${r.name}?`) &&
                  run(() => api(`${path}/${r.id}/`, { method: "DELETE" }), "Rule deleted.")}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody></table>
      </div>
    </div>
  );
}

export default function FileRules() {
  return (
    <>
      <RuleList title="CV file header rules" path="headers" field="value" placeholder="MZ, or 4D5A as hex" hexOption />
      <RuleList title="CV hash rules (SHA-256)" path="hashes" field="sha256" placeholder="64-character SHA-256 hash" />
    </>
  );
}
