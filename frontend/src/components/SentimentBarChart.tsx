import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { sentimentColor } from "../format";

interface Props {
  data: Record<string, number>;
}

const ORDER = ["Positive", "Neutral", "Frustrated", "Negative"];

export default function SentimentBarChart({ data }: Props) {
  const keys = [...ORDER.filter((k) => k in data), ...Object.keys(data).filter((k) => !ORDER.includes(k))];
  const entries = keys.map((name) => ({ name, value: data[name] }));
  const total = entries.reduce((acc, e) => acc + e.value, 0);

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="text-sm font-semibold text-slate-700">Carrier Mood on Calls</h2>
      <p className="mt-0.5 text-xs text-slate-400">How carriers felt during conversations</p>
      {total === 0 ? (
        <div className="flex h-[280px] items-center justify-center text-sm text-slate-400">
          No carrier calls logged yet
        </div>
      ) : (
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={entries} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
            <XAxis dataKey="name" tick={{ fontSize: 12 }} />
            <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
            <Tooltip />
            <Bar dataKey="value" radius={[6, 6, 0, 0]}>
              {entries.map((e) => (
                <Cell key={e.name} fill={sentimentColor(e.name)} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}
