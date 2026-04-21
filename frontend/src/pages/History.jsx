import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { fetchHistory, formatApiError } from "../services/api.js";
import SkillTags from "../components/SkillTags.jsx";

export default function History() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState(null);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const data = await fetchHistory(40);
        if (!cancelled) setItems(data.items || []);
      } catch (e) {
        if (!cancelled) setErr(formatApiError(e) || "Failed to load history");
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  if (loading) {
    return (
      <div className="text-center py-24 text-slate-400 animate-pulse">Loading history…</div>
    );
  }

  if (err) {
    return (
      <div className="rounded-xl border border-red-500/40 bg-red-950/30 px-4 py-3 text-red-300">
        {err}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-white">Analysis history</h2>
        <p className="text-slate-400 mt-1">Recently uploaded resumes stored in MongoDB.</p>
      </div>
      {!items.length ? (
        <p className="text-slate-500">
          No uploads yet.{" "}
          <Link to="/" className="text-sky-400 hover:underline">
            Analyze a resume
          </Link>
        </p>
      ) : (
        <ul className="space-y-4">
          {items.map((doc) => (
            <li
              key={doc._id}
              className="rounded-2xl border border-slate-800 bg-slate-900/50 p-5 flex flex-col lg:flex-row lg:items-start gap-4"
            >
              <div className="flex-1 min-w-0">
                <p className="font-mono text-xs text-slate-500 mb-1">{doc._id}</p>
                <h3 className="text-white font-medium truncate">{doc.filename || "Resume"}</h3>
                <p className="text-slate-500 text-sm mt-1">
                  {doc.created_at
                    ? new Date(doc.created_at).toLocaleString()
                    : ""}
                </p>
                {doc.parsed?.skills?.length > 0 && (
                  <div className="mt-3">
                    <SkillTags skills={doc.parsed.skills.slice(0, 12)} />
                  </div>
                )}
              </div>
              {doc.last_analysis && (
                <div className="shrink-0 text-right">
                  <div className="text-3xl font-bold text-sky-400 tabular-nums">
                    {doc.last_analysis.match_score}%
                  </div>
                  <div className="text-xs text-slate-500">last match</div>
                </div>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
