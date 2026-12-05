import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import Apply from "./pages/Apply.jsx";
import "./styles.css";

createRoot(document.getElementById("root")).render(
  window.location.pathname.startsWith("/apply") ? <Apply /> : <App />,
);
