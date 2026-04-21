export default function SkillTags({ skills, highlightSet }) {
  if (!skills?.length) {
    return <p className="text-slate-500 text-sm">No skills detected yet.</p>;
  }
  const hl = highlightSet ? new Set([...highlightSet].map((s) => s.toLowerCase())) : null;

  return (
    <div className="flex flex-wrap gap-2">
      {skills.map((s) => {
        const isHl = hl && hl.has(String(s).toLowerCase());
        return (
          <span
            key={s}
            className={`inline-flex items-center px-2.5 py-1 rounded-lg text-xs font-medium border ${
              isHl
                ? "bg-emerald-500/20 border-emerald-500/40 text-emerald-300"
                : "bg-slate-800/80 border-slate-600 text-slate-300"
            }`}
          >
            {s}
          </span>
        );
      })}
    </div>
  );
}
