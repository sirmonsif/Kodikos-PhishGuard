import { useState } from "react";
import { api } from "../api.js";
import PageTitle from "../components/PageTitle.jsx";
import logo from "../assets/logo.png";

export default function Apply() {
  const [sent, setSent] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    const body = new FormData(e.target);
    setBusy(true); setError("");
    try {
      await api("apply/", { method: "POST", body });
      setSent(true);
    } catch (err) {
      setError(err.message);
    }
    setBusy(false);
  }

  return (
    <>
      <nav><img src={logo} alt="PhishGuard" /></nav>
      <main className="narrow">
        <PageTitle eyebrow="Careers (simulation)" before="Send us your" accent="application" />
        {sent ? (
          <div className="card">
            <h3>Application received</h3>
            <button onClick={() => setSent(false)}>Send another</button>
          </div>
        ) : (
          <form className="card" onSubmit={submit}>
            <div className="fields">
              <input name="full_name" placeholder="Full name" maxLength="150" required />
              <input name="email" type="email" placeholder="Email" required />
              <input name="phone" type="tel" placeholder="Phone" required />
              <input name="position" placeholder="Position applied for" maxLength="150" required />
            </div>
            <textarea name="description" placeholder="Description" rows="5" />
            <label>CV (PDF, DOC or DOCX, 5 MB max)<input name="cv" type="file" required /></label>
            <button disabled={busy}>{busy ? "Sending…" : "Submit application"}</button>
            {error && <p className="error">{error}</p>}
          </form>
        )}
      </main>
    </>
  );
}
