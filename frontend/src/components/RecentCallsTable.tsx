import type { CallLog } from "../types";
import { dateTime, outcomeColor, sentimentColor, usd } from "../format";
import Badge from "./Badge";

interface Props {
  calls: CallLog[];
}

const DASH = "\u2014";

export default function RecentCallsTable({ calls }: Props) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white shadow-sm">
      <div className="border-b border-slate-200 px-5 py-4">
        <h2 className="text-sm font-semibold text-slate-700">Recent Carrier Calls</h2>
        <p className="mt-0.5 text-xs text-slate-400">
          Latest inbound carrier calls handled by the AI voice agent
        </p>
      </div>
      {calls.length === 0 ? (
        <div className="px-5 py-10 text-center text-sm text-slate-400">
          No carrier calls have been logged yet
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead className="bg-slate-50 text-left text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-5 py-3 font-medium">Carrier</th>
                <th className="px-5 py-3 font-medium">Shipment</th>
                <th className="px-5 py-3 font-medium">Listed Rate</th>
                <th className="px-5 py-3 font-medium">Agreed Rate</th>
                <th className="px-5 py-3 font-medium">Negotiation Rounds</th>
                <th className="px-5 py-3 font-medium">Outcome</th>
                <th className="px-5 py-3 font-medium">Sentiment</th>
                <th className="px-5 py-3 font-medium">Call Time</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {calls.map((c) => (
                <tr key={c.id} className="hover:bg-slate-50">
                  <td className="px-5 py-3">
                    <div className="font-medium text-slate-700">{c.carrier_name ?? "Unknown"}</div>
                    <div className="text-xs text-slate-400">MC {c.carrier_mc_number ?? DASH}</div>
                  </td>
                  <td className="px-5 py-3 text-slate-600">{c.load_id ?? DASH}</td>
                  <td className="px-5 py-3 text-slate-600">{usd(c.loadboard_rate)}</td>
                  <td className="px-5 py-3 font-medium text-slate-800">{usd(c.negotiated_rate)}</td>
                  <td className="px-5 py-3 text-slate-600">{c.negotiation_rounds}</td>
                  <td className="px-5 py-3">
                    {c.call_outcome ? (
                      <Badge label={c.call_outcome} color={outcomeColor(c.call_outcome)} />
                    ) : (
                      DASH
                    )}
                  </td>
                  <td className="px-5 py-3">
                    {c.sentiment ? (
                      <Badge label={c.sentiment} color={sentimentColor(c.sentiment)} />
                    ) : (
                      DASH
                    )}
                  </td>
                  <td className="px-5 py-3 text-xs text-slate-400">{dateTime(c.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
