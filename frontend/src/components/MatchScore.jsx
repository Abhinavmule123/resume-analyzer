import {
  RadialBarChart,
  RadialBar,
  PolarAngleAxis,
  ResponsiveContainer,
} from "recharts";

export default function MatchScore({ score, components }) {
  const data = [{ name: "match", value: Math.min(100, Math.max(0, score || 0)), fill: "#0ea5e9" }];

  const tech =
    components?.tech_skill_coverage_pct ??
    components?.skill_coverage_pct ??
    null;
  const vocab = components?.jd_vocabulary_overlap_pct ?? null;
  const blended = components?.blended_alignment_pct ?? null;

  return (
    <div className="rounded-2xl bg-gradient-to-br from-slate-900 to-slate-800 border border-slate-700 p-6 flex flex-col sm:flex-row items-center gap-8">
      <div className="relative w-44 h-44 shrink-0">
        <ResponsiveContainer width="100%" height="100%">
          <RadialBarChart
            innerRadius="68%"
            outerRadius="100%"
            data={data}
            startAngle={90}
            endAngle={-270}
          >
            <PolarAngleAxis type="number" domain={[0, 100]} tick={false} />
            <RadialBar
              background={{ fill: "#1e293b" }}
              dataKey="value"
              cornerRadius={8}
            />
          </RadialBarChart>
        </ResponsiveContainer>
        <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
          <span className="text-4xl font-bold text-white tabular-nums leading-none">
            {score ?? "—"}
          </span>
          <span className="text-slate-400 text-lg">%</span>
        </div>
      </div>
      <div className="flex-1 space-y-3 w-full">
        <p className="text-sm text-slate-400">
          Overall match blends <strong className="text-slate-300">semantic similarity</strong> to
          your pasted JD, <strong className="text-slate-300">TF‑IDF</strong> overlap, and how well
          your resume covers <strong className="text-slate-300">JD vocabulary + tech terms</strong>.
        </p>
        {components && (
          <div className="grid grid-cols-2 gap-2 text-sm">
            <div className="rounded-lg bg-slate-800/80 px-3 py-2 border border-slate-700">
              <div className="text-slate-500 text-xs">Semantic (full text)</div>
              <div className="text-sky-300 font-mono">
                {components.semantic_or_primary ?? "—"}%
              </div>
            </div>
            <div className="rounded-lg bg-slate-800/80 px-3 py-2 border border-slate-700">
              <div className="text-slate-500 text-xs">TF‑IDF (full text)</div>
              <div className="text-indigo-300 font-mono">{components.tfidf_overlap ?? "—"}%</div>
            </div>
            <div className="rounded-lg bg-slate-800/80 px-3 py-2 border border-slate-700">
              <div className="text-slate-500 text-xs">Tech terms in JD vs resume</div>
              <div className="text-emerald-300 font-mono">{tech !== null ? `${tech}%` : "—"}</div>
            </div>
            <div className="rounded-lg bg-slate-800/80 px-3 py-2 border border-slate-700">
              <div className="text-slate-500 text-xs">JD words found in resume</div>
              <div className="text-amber-300 font-mono">{vocab !== null ? `${vocab}%` : "—"}</div>
            </div>
            {blended !== null && (
              <div className="rounded-lg bg-slate-800/80 px-3 py-2 border border-violet-700/50 col-span-2">
                <div className="text-slate-500 text-xs">Blended alignment (feeds final score)</div>
                <div className="text-violet-300 font-mono">{blended}%</div>
              </div>
            )}
          </div>
        )}
        <div className="h-3 rounded-full bg-slate-800 overflow-hidden border border-slate-700">
          <div
            className="h-full rounded-full bg-gradient-to-r from-sky-500 to-indigo-500 transition-all duration-700"
            style={{ width: `${Math.min(100, Math.max(0, score || 0))}%` }}
          />
        </div>
      </div>
    </div>
  );
}
