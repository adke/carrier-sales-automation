import type { DashboardData } from "../types";
import { pct, usd, usdSigned } from "../format";

interface Props {
  data: DashboardData;
}

interface Stat {
  label: string;
  value: string;
  sub: string;
  accent: string;
}

export default function SummaryCards({ data }: Props) {
  const stats: Stat[] = [
    {
      label: "Inbound Carrier Calls",
      value: String(data.total_calls),
      sub: `Across ${data.calls_over_time.length} days with call activity`,
      accent: "#6366f1",
    },
    {
      label: "Successful Bookings",
      value: String(data.calls_booked),
      sub: `${pct(data.booking_rate)} of calls ended in a booking`,
      accent: "#16a34a",
    },
    {
      label: "Average Agreed Rate",
      value: usd(data.avg_negotiated_rate),
      sub:
        data.avg_loadboard_rate != null
          ? `Compared to ${usd(data.avg_loadboard_rate)} average listed rate`
          : "Final rate carriers agree to on calls",
      accent: "#0ea5e9",
    },
    {
      label: "Average Rate Difference",
      value: usdSigned(data.avg_rate_delta),
      sub: "How much calls close above or below the listed rate",
      accent: "#d97706",
    },
    {
      label: "Carriers Verified",
      value: String(data.carriers_verified),
      sub: `${data.eligible_carriers} eligible to haul freight`,
      accent: "#7c3aed",
    },
    {
      label: "Open Shipments",
      value: String(data.available_loads),
      sub: `${data.total_loads} shipments in inventory`,
      accent: "#0d9488",
    },
  ];

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
      {stats.map((s) => (
        <div key={s.label} className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="mb-3 h-1 w-8 rounded-full" style={{ backgroundColor: s.accent }} />
          <p className="text-sm font-medium text-slate-500">{s.label}</p>
          <p className="mt-1 text-2xl font-semibold text-slate-900">{s.value}</p>
          <p className="mt-1 text-xs text-slate-400">{s.sub}</p>
        </div>
      ))}
    </div>
  );
}
