import { useState } from "react";
import type { Load } from "../types";
import LoadsTable from "./LoadsTable";

interface Props {
  loads: Load[];
}

type Tab = "open" | "booked";

export default function LoadBoard({ loads }: Props) {
  const [tab, setTab] = useState<Tab>("open");
  const open = loads.filter((l) => !l.booked);
  const booked = loads.filter((l) => l.booked);
  const activeLoads = tab === "open" ? open : booked;

  const tabs: { id: Tab; label: string; count: number }[] = [
    { id: "open", label: "Open for Booking", count: open.length },
    { id: "booked", label: "Booked Shipments", count: booked.length },
  ];

  return (
    <section className="space-y-4">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h2 className="text-base font-semibold text-slate-800">Shipment Inventory</h2>
          <p className="mt-0.5 text-xs text-slate-400">
            Shipments waiting for a carrier or already covered
          </p>
        </div>
        <div className="flex flex-wrap gap-3 text-sm">
          <span className="rounded-lg border border-teal-200 bg-teal-50 px-3 py-1.5 text-teal-800">
            <span className="font-semibold">{open.length}</span> open for booking
          </span>
          <span className="rounded-lg border border-green-200 bg-green-50 px-3 py-1.5 text-green-800">
            <span className="font-semibold">{booked.length}</span> booked
          </span>
          <span className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-slate-600">
            <span className="font-semibold">{loads.length}</span> total shipments
          </span>
        </div>
      </div>

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="flex border-b border-slate-200">
          {tabs.map((t) => {
            const active = tab === t.id;
            return (
              <button
                key={t.id}
                type="button"
                onClick={() => setTab(t.id)}
                className={`flex-1 px-5 py-3.5 text-sm font-medium transition sm:flex-none sm:px-6 ${
                  active
                    ? "border-b-2 border-indigo-600 bg-indigo-50/50 text-indigo-700"
                    : "text-slate-500 hover:bg-slate-50 hover:text-slate-700"
                }`}
              >
                {t.label}
                <span
                  className={`ml-2 rounded-full px-2 py-0.5 text-xs ${
                    active ? "bg-indigo-100 text-indigo-700" : "bg-slate-100 text-slate-500"
                  }`}
                >
                  {t.count}
                </span>
              </button>
            );
          })}
        </div>

        <LoadsTable loads={activeLoads} variant={tab === "open" ? "available" : "booked"} embedded />
      </div>
    </section>
  );
}
