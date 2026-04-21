import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";

export default function KeywordDensityChart({ title, data, accent = "#38bdf8" }) {
  if (!data?.length) return null;

  const short = data.slice(0, 12).map((d) => ({
    term: d.term.length > 12 ? d.term.slice(0, 11) + "…" : d.term,
    density: d.density,
    count: d.count,
  }));

  return (
    <div className="rounded-2xl bg-slate-900/60 border border-slate-800 p-6">
      <h3 className="text-sm font-semibold text-slate-300 mb-4">{title}</h3>
      <div className="h-56 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={short} layout="vertical" margin={{ left: 8, right: 16 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis type="number" tick={{ fill: "#94a3b8", fontSize: 11 }} />
            <YAxis
              type="category"
              dataKey="term"
              width={88}
              tick={{ fill: "#cbd5e1", fontSize: 11 }}
            />
            <Tooltip
              contentStyle={{
                background: "#1e293b",
                border: "1px solid #334155",
                borderRadius: "8px",
              }}
              formatter={(v, _n, p) => [`${v}%`, `count: ${p.payload.count}`]}
            />
            <Bar dataKey="density" fill={accent} radius={[0, 4, 4, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
