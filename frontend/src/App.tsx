import { useCallback, useEffect, useState } from "react";
import { BASE_URL, fetchDashboard, fetchLoads } from "./api";
import type { DashboardData, Load } from "./types";
import LoadBoard from "./components/LoadBoard";
import SummaryCards from "./components/SummaryCards";
import OutcomePieChart from "./components/OutcomePieChart";
import SentimentBarChart from "./components/SentimentBarChart";
import CallsOverTimeChart from "./components/CallsOverTimeChart";
import RecentCallsTable from "./components/RecentCallsTable";

const REFRESH_MS = 15000;

export default function App() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loads, setLoads] = useState<Load[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [loadsError, setLoadsError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setError(null);
      setLoadsError(null);
      const [d, allLoads] = await Promise.all([
        fetchDashboard(),
        fetchLoads().catch((e) => {
          setLoadsError(e instanceof Error ? e.message : "Failed to load loads");
          return null;
        }),
      ]);
      setData(d);
      if (allLoads) setLoads(allLoads);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
    const id = setInterval(load, REFRESH_MS);
    return () => clearInterval(id);
  }, [load]);

  return (
    <div className="min-h-screen">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto max-w-7xl px-6 py-5">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-indigo-600 text-sm font-bold text-white">
              AL
            </div>
            <h1 className="text-lg font-semibold text-slate-900">
              Acme Logistics - Carrier Sales Console
            </h1>
          </div>
          <p className="mt-1 text-sm text-slate-500">
            Monitor carrier calls, negotiations, and bookings handled by the AI voice agent
          </p>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-6 py-8">
        {loading && !data ? (
          <div className="flex h-64 items-center justify-center text-slate-400">
            Loading dashboard...
          </div>
        ) : error && !data ? (
          <div className="rounded-xl border border-red-200 bg-red-50 p-6 text-center">
            <p className="font-medium text-red-700">Could not load the dashboard</p>
            <p className="mt-1 text-sm text-red-500">{error}</p>
            <p className="mt-1 text-xs text-red-400">
              Make sure the API is running at {BASE_URL} and the API key matches.
            </p>
            <button
              onClick={load}
              className="mt-4 rounded-lg bg-red-600 px-4 py-2 text-sm font-medium text-white hover:bg-red-700"
            >
              Retry
            </button>
          </div>
        ) : data ? (
          <div className="space-y-6">
            {error && (
              <div className="rounded-lg border border-amber-200 bg-amber-50 px-4 py-2 text-sm text-amber-700">
                Showing last loaded data - refresh failed: {error}
              </div>
            )}

            <SummaryCards data={data} />

            {loadsError ? (
              <div className="rounded-lg border border-amber-200 bg-amber-50 px-4 py-2 text-sm text-amber-700">
                Could not refresh shipment inventory: {loadsError}
              </div>
            ) : null}

            <LoadBoard loads={loads} />

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
              <OutcomePieChart data={data.outcomes} />
              <SentimentBarChart data={data.sentiment} />
            </div>

            <CallsOverTimeChart data={data.calls_over_time} />

            <RecentCallsTable calls={data.recent_calls} />
          </div>
        ) : null}
      </main>

      <footer className="mx-auto max-w-7xl px-6 pb-8 text-center text-xs text-slate-400">
        Acme Logistics carrier sales - demo dashboard
      </footer>
    </div>
  );
}
