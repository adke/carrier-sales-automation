import { useEffect, useState } from "react";
import type { Load } from "../types";
import { dateTime, equipmentColor, usd, usdSigned, weightLbs } from "../format";
import Badge from "./Badge";

const PAGE_SIZE = 5;

type Variant = "available" | "booked";

interface Props {
  loads: Load[];
  variant: Variant;
  embedded?: boolean;
}

const DASH = "\u2014";

const CONFIG: Record<Variant, { empty: string }> = {
  available: {
    empty: "No shipments are open for booking right now",
  },
  booked: {
    empty: "No shipments have been booked yet",
  },
};

function ratePerMile(rate: number, miles: number): string {
  if (miles <= 0) return DASH;
  return `$${(rate / miles).toFixed(2)} per mile`;
}

export default function LoadsTable({ loads, variant, embedded = false }: Props) {
  const { empty } = CONFIG[variant];
  const isBooked = variant === "booked";
  const [page, setPage] = useState(1);

  const totalPages = Math.max(1, Math.ceil(loads.length / PAGE_SIZE));
  const safePage = Math.min(page, totalPages);
  const start = (safePage - 1) * PAGE_SIZE;
  const pageLoads = loads.slice(start, start + PAGE_SIZE);

  useEffect(() => {
    setPage(1);
  }, [loads.length, variant]);

  const wrapperClass = embedded
    ? ""
    : "overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm";

  return (
    <div className={wrapperClass}>
      {loads.length === 0 ? (
        <div className="px-5 py-10 text-center text-sm text-slate-400">{empty}</div>
      ) : (
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead className="bg-slate-50 text-left text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-5 py-3 font-medium">Shipment</th>
                <th className="px-5 py-3 font-medium">Route</th>
                <th className="px-5 py-3 font-medium">Pickup and Delivery</th>
                <th className="px-5 py-3 font-medium">
                  {isBooked ? "Listed and Agreed Rate" : "Listed Rate"}
                </th>
                {isBooked ? (
                  <th className="px-5 py-3 font-medium">Carrier and Booking</th>
                ) : null}
                <th className="px-5 py-3 font-medium">Cargo</th>
                <th className="px-5 py-3 font-medium">Notes</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {pageLoads.map((load) => {
                const delta =
                  load.agreed_rate != null
                    ? load.agreed_rate - load.loadboard_rate
                    : null;

                return (
                  <tr key={load.load_id} className="align-top hover:bg-slate-50">
                    <td className="px-5 py-4">
                      <div className="font-medium text-slate-800">{load.load_id}</div>
                      <div className="mt-1.5">
                        <Badge
                          label={load.equipment_type}
                          color={equipmentColor(load.equipment_type)}
                        />
                      </div>
                      <div className="mt-1.5 text-xs text-slate-400">
                        {load.miles.toLocaleString()} miles
                      </div>
                    </td>
                    <td className="px-5 py-4">
                      <div className="font-medium text-slate-700">{load.origin}</div>
                      <div className="my-1 text-xs text-slate-300">&darr;</div>
                      <div className="font-medium text-slate-700">{load.destination}</div>
                    </td>
                    <td className="px-5 py-4 text-slate-600">
                      <div>
                        <span className="text-xs uppercase text-slate-400">Pickup</span>
                        <div>{dateTime(load.pickup_datetime)}</div>
                      </div>
                      <div className="mt-2">
                        <span className="text-xs uppercase text-slate-400">Delivery</span>
                        <div>{dateTime(load.delivery_datetime)}</div>
                      </div>
                    </td>
                    <td className="px-5 py-4">
                      {isBooked ? (
                        <>
                          <div className="text-xs text-slate-400">Listed rate</div>
                          <div className="text-slate-600">{usd(load.loadboard_rate)}</div>
                          <div className="mt-2 text-xs text-slate-400">Agreed rate</div>
                          <div className="font-semibold text-slate-900">
                            {usd(load.agreed_rate)}
                          </div>
                          {delta != null ? (
                            <div className="mt-1 text-xs text-slate-500">
                              {usdSigned(delta)} from listed rate
                            </div>
                          ) : null}
                        </>
                      ) : (
                        <>
                          <div className="font-semibold text-slate-900">
                            {usd(load.loadboard_rate)}
                          </div>
                          <div className="mt-1 text-xs text-slate-400">
                            {ratePerMile(load.loadboard_rate, load.miles)}
                          </div>
                        </>
                      )}
                    </td>
                    {isBooked ? (
                      <td className="px-5 py-4 text-slate-600">
                        <div>
                          <span className="text-xs uppercase text-slate-400">Carrier</span>
                          <div className="font-medium text-slate-700">
                            MC {load.booked_by_mc ?? DASH}
                          </div>
                        </div>
                        <div className="mt-2">
                          <span className="text-xs uppercase text-slate-400">Booked at</span>
                          <div className="text-xs">
                            {load.booked_at ? dateTime(load.booked_at) : DASH}
                          </div>
                        </div>
                      </td>
                    ) : null}
                    <td className="px-5 py-4 text-slate-600">
                      <div className="font-medium text-slate-700">{load.commodity_type}</div>
                      <div className="mt-1 text-xs text-slate-500">{weightLbs(load.weight)}</div>
                      <div className="mt-1 text-xs text-slate-400">
                        {load.num_of_pieces} pieces
                        {load.dimensions ? ` · ${load.dimensions}` : ""}
                      </div>
                    </td>
                    <td className="max-w-xs px-5 py-4 text-xs leading-relaxed text-slate-500">
                      {load.notes ?? DASH}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {loads.length > PAGE_SIZE ? (
        <div className="flex flex-col gap-3 border-t border-slate-200 px-5 py-3 sm:flex-row sm:items-center sm:justify-between">
          <p className="text-xs text-slate-500">
            Showing {start + 1}&ndash;{Math.min(start + PAGE_SIZE, loads.length)} of{" "}
            {loads.length}
          </p>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={safePage <= 1}
              className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
            >
              Previous
            </button>
            <span className="text-xs text-slate-500">
              Page {safePage} of {totalPages}
            </span>
            <button
              type="button"
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              disabled={safePage >= totalPages}
              className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-600 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
            >
              Next
            </button>
          </div>
        </div>
      ) : null}
    </div>
  );
}
