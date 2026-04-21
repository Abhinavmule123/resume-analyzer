import { useEffect, useState } from "react";
import { Routes, Route, NavLink } from "react-router-dom";
import Dashboard from "./pages/Dashboard.jsx";
import History from "./pages/History.jsx";

function BackendBanner() {
  const [apiOk, setApiOk] = useState(null);

  useEffect(() => {
    const base = import.meta.env.VITE_API_URL?.trim()
      ? import.meta.env.VITE_API_URL.replace(/\/$/, "").replace(/\/api$/i, "")
      : "";
    const healthPath = base ? `${base}/health` : "/api/health";

    const ping = () => {
      fetch(healthPath)
        .then((r) => setApiOk(r.ok))
        .catch(() => setApiOk(false));
    };
    ping();
    const id = setInterval(ping, 8000);
    return () => clearInterval(id);
  }, []);

  if (apiOk !== false) return null;

  return (
    <div
      className="bg-amber-950/60 border-b border-amber-500/40 px-4 py-3 text-center text-sm text-amber-100"
      role="status"
    >
      <strong className="text-amber-50">Backend not reachable</strong> — the UI cannot talk to the
      API on port <code className="mx-1 rounded bg-black/30 px-1">8000</code>. Open a terminal,
      <code className="mx-1 rounded bg-black/30 px-1">cd backend</code>, run{" "}
      <code className="rounded bg-black/30 px-1 text-xs">
        .venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
      </code>
      , or double-click <code className="rounded bg-black/30 px-1">start-dev.bat</code> at the
      project root. Remove <code className="rounded bg-black/30 px-1">VITE_API_URL</code> from{" "}
      <code className="rounded bg-black/30 px-1">frontend/.env</code> for local dev.
    </div>
  );
}

function Nav() {
  return (
    <header className="border-b border-slate-800/80 bg-slate-900/40 backdrop-blur-md sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 flex items-center justify-between h-16">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-sky-500 to-indigo-600 flex items-center justify-center shadow-glow">
            <span className="text-white font-bold text-sm">RA</span>
          </div>
          <div>
            <h1 className="text-lg font-semibold tracking-tight text-white">
              Resume Analyzer
            </h1>
            <p className="text-xs text-slate-500 hidden sm:block">
              NLP-powered job match intelligence
            </p>
          </div>
        </div>
        <nav className="flex gap-1">
          <NavLink
            to="/"
            className={({ isActive }) =>
              `px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? "bg-sky-500/20 text-sky-300"
                  : "text-slate-400 hover:text-white hover:bg-slate-800"
              }`
            }
            end
          >
            Analyze
          </NavLink>
          <NavLink
            to="/history"
            className={({ isActive }) =>
              `px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? "bg-sky-500/20 text-sky-300"
                  : "text-slate-400 hover:text-white hover:bg-slate-800"
              }`
            }
          >
            History
          </NavLink>
        </nav>
      </div>
    </header>
  );
}

export default function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <BackendBanner />
      <Nav />
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-8">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/history" element={<History />} />
        </Routes>
      </main>
      <footer className="border-t border-slate-800/60 py-6 text-center text-slate-600 text-sm">
        Automated Resume Analyzer — FastAPI · spaCy · Transformers
      </footer>
    </div>
  );
}
