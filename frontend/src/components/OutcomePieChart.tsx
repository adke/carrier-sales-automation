import { Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { outcomeColor } from "../format";

interface Props {
  data: Record<string, number>;
}

export default function OutcomePieChart({ data }: Props) {
  const entries = Object.entries(data).map(([name, value]) => ({ name, value }));
  const total = entries.reduce((acc, e) => acc + e.value, 0);

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="text-sm font-semibold text-slate-700">How Calls Ended</h2>
      <p className="mt-0.5 text-xs text-slate-400">Share of calls by final outcome</p>
      {total === 0 ? (
        <div className="flex h-[280px] items-center justify-center text-sm text-slate-400">
          No carrier calls logged yet
        </div>
      ) : (
        <ResponsiveContainer width="100%" height={280}>
          <PieChart>
            <Pie
              data={entries}
              dataKey="value"
              nameKey="name"
              innerRadius={60}
              outerRadius={100}
              paddingAngle={2}
            >
              {entries.map((e) => (
                <Cell key={e.name} fill={outcomeColor(e.name)} />
              ))}
            </Pie>
            <Tooltip />
            <Legend iconType="circle" />
          </PieChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}
