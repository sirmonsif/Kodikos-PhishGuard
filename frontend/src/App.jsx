import { useState } from "react";
import { api, getToken, setToken } from "./api.js";
import Dashboard from "./pages/Dashboard.jsx";
import logo from "./assets/logo.png";
import Rules from "./pages/Rules.jsx";
import Logs from "./pages/Logs.jsx";
import Applications from "./pages/Applications.jsx";

const PAGES = { Dashboard, Applications, Rules, Logs };

function Login({ onLogin }) {
  const [error, setError] = useState("");
  async function submit(e) {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.target));
    try {
      const { token } = await api("login/", { method: "POST", body });
      setToken(token);
      onLogin();
    } catch (err) {
      setError(err.message);
    }
  }
  return (
    <form className="card login" onSubmit={submit}>
      <img src={logo} alt="PhishGuard" />
      <input name="username" placeholder="Username" required />
      <input name="password" type="password" placeholder="Password" required />
      <button>Log in</button>
      {error && <p className="error">{error}</p>}
    </form>
  );
}

export default function App() {
  const [logged, setLogged] = useState(Boolean(getToken()));
  const [page, setPage] = useState("Dashboard");
  if (!logged) return <Login onLogin={() => setLogged(true)} />;
  const Page = PAGES[page];
  return (
    <>
      <nav>
        <img src={logo} alt="PhishGuard" />
        {Object.keys(PAGES).map((name) => (
          <button key={name} className={name === page ? "active" : ""} onClick={() => setPage(name)}>
            {name}
          </button>
        ))}
        <button className="logout" onClick={() => { setToken(null); setLogged(false); }}>Log out</button>
      </nav>
      <main><Page /></main>
    </>
  );
}
