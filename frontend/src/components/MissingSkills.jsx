export default function MissingSkills({
  missing,
  recommendations,
  jdTermsMissing,
}) {
  const tech = missing?.length > 0;
  const words = jdTermsMissing?.length > 0;

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <div className="rounded-2xl border border-amber-500/30 bg-amber-950/20 p-6 space-y-6">
        <div>
          <h3 className="text-sm font-semibold text-amber-400 uppercase tracking-wider mb-3">
            Tech / glossary gaps
          </h3>
          {tech ? (
            <ul className="flex flex-wrap gap-2">
              {missing.map((s) => (
                <li
                  key={s}
                  className="px-2.5 py-1 rounded-lg bg-amber-500/15 border border-amber-500/40 text-amber-200 text-sm"
                >
                  {s}
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-slate-500 text-sm">
              No extra tech terms detected from our glossary in this JD (or you already match
              them).
            </p>
          )}
        </div>
        <div>
          <h3 className="text-sm font-semibold text-orange-400 uppercase tracking-wider mb-3">
            JD vocabulary not echoed in your resume
          </h3>
          {words ? (
            <ul className="flex flex-wrap gap-2">
              {jdTermsMissing.slice(0, 28).map((s) => (
                <li
                  key={s}
                  className="px-2.5 py-1 rounded-lg bg-orange-500/10 border border-orange-500/35 text-orange-200 text-sm"
                >
                  {s}
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-slate-500 text-sm">
              Strong overlap between JD wording and your resume text.
            </p>
          )}
        </div>
      </div>
      <div className="rounded-2xl border border-sky-500/30 bg-sky-950/20 p-6">
        <h3 className="text-sm font-semibold text-sky-400 uppercase tracking-wider mb-3">
          Suggestions
        </h3>
        <ul className="space-y-2 text-slate-300 text-sm">
          {(recommendations || []).map((r, i) => (
            <li key={i} className="flex gap-2">
              <span className="text-sky-500 shrink-0">→</span>
              <span>{r}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
