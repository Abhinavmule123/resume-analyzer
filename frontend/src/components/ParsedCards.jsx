import SkillTags from "./SkillTags.jsx";

export default function ParsedCards({ parsed, matchedSkills }) {
  if (!parsed) return null;

  const fields = [
    { label: "Name", value: parsed.name },
    { label: "Email", value: parsed.email },
    { label: "Phone", value: parsed.phone },
  ];

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <div className="rounded-2xl bg-slate-900/60 border border-slate-800 p-6 shadow-xl">
        <h3 className="text-sm font-semibold text-sky-400 uppercase tracking-wider mb-4">
          Contact
        </h3>
        <dl className="space-y-3">
          {fields.map(({ label, value }) => (
            <div key={label}>
              <dt className="text-xs text-slate-500">{label}</dt>
              <dd className="text-white font-medium mt-0.5 break-all">
                {value || "—"}
              </dd>
            </div>
          ))}
        </dl>
      </div>

      <div className="rounded-2xl bg-slate-900/60 border border-slate-800 p-6 shadow-xl">
        <h3 className="text-sm font-semibold text-sky-400 uppercase tracking-wider mb-4">
          Skills
        </h3>
        <SkillTags skills={parsed.skills} highlightSet={matchedSkills} />
      </div>

      <div className="rounded-2xl bg-slate-900/60 border border-slate-800 p-6 shadow-xl lg:col-span-2">
        <h3 className="text-sm font-semibold text-sky-400 uppercase tracking-wider mb-4">
          Education
        </h3>
        <ul className="space-y-2 text-slate-300 text-sm">
          {(parsed.education || []).length ? (
            parsed.education.map((line, i) => (
              <li key={i} className="flex gap-2">
                <span className="text-sky-500 shrink-0">▸</span>
                <span>{line}</span>
              </li>
            ))
          ) : (
            <li className="text-slate-500">—</li>
          )}
        </ul>
      </div>

      <div className="rounded-2xl bg-slate-900/60 border border-slate-800 p-6 shadow-xl lg:col-span-2">
        <h3 className="text-sm font-semibold text-sky-400 uppercase tracking-wider mb-4">
          Experience highlights
        </h3>
        <ul className="space-y-2 text-slate-300 text-sm max-h-64 overflow-y-auto pr-2">
          {(parsed.experience || []).length ? (
            parsed.experience.map((line, i) => (
              <li key={i} className="flex gap-2">
                <span className="text-indigo-400 shrink-0">•</span>
                <span>{line}</span>
              </li>
            ))
          ) : (
            <li className="text-slate-500">—</li>
          )}
        </ul>
      </div>
    </div>
  );
}
