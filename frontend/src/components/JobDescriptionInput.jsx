export default function JobDescriptionInput({ value, onChange, disabled }) {
  return (
    <div className="rounded-2xl bg-slate-900/60 border border-slate-800 p-6">
      <label className="block text-sm font-semibold text-slate-300 mb-2">
        Job description
      </label>
      <textarea
        className="w-full min-h-[200px] rounded-xl bg-slate-950/80 border border-slate-700 px-4 py-3 text-slate-200 placeholder-slate-600 focus:outline-none focus:ring-2 focus:ring-sky-500/50 font-mono text-sm"
        placeholder="Paste the full job description here…"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        disabled={disabled}
      />
      <p className="text-xs text-slate-500 mt-2">
        Matching uses sentence embeddings (MiniLM), TF‑IDF overlap, and skill coverage.
      </p>
    </div>
  );
}
