import type { DashboardData, Load } from "./types";

export const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";
const API_KEY = import.meta.env.VITE_API_KEY ?? "dev-secret-key";

export async function fetchDashboard(): Promise<DashboardData> {
  const res = await fetch(`${BASE_URL}/metrics/dashboard`, {
    headers: { "x-api-key": API_KEY },
  });
  if (!res.ok) {
    throw new Error(`Failed to load dashboard (HTTP ${res.status})`);
  }
  return (await res.json()) as DashboardData;
}

export async function fetchLoads(): Promise<Load[]> {
  const res = await fetch(`${BASE_URL}/loads/search?available_only=false`, {
    headers: { "x-api-key": API_KEY },
  });
  if (!res.ok) {
    throw new Error(`Failed to load loads (HTTP ${res.status})`);
  }
  return (await res.json()) as Load[];
}
