export function usd(value: number | null | undefined): string {
  if (value == null) return "\u2014";
  return value.toLocaleString("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  });
}

export function usdSigned(value: number | null | undefined): string {
  if (value == null) return "\u2014";
  const sign = value > 0 ? "+" : "";
  return sign + usd(value);
}

export function pct(value: number): string {
  return `${(value * 100).toFixed(1)}%`;
}

export function weightLbs(value: number): string {
  return `${value.toLocaleString("en-US")} lbs`;
}

export const EQUIPMENT_COLORS: Record<string, string> = {
  "Dry Van": "#6366f1",
  Reefer: "#0ea5e9",
  Flatbed: "#d97706",
  "Power Only": "#7c3aed",
  "Step Deck": "#0d9488",
};

export function equipmentColor(type: string): string {
  return EQUIPMENT_COLORS[type] ?? "#64748b";
}

export function dateTime(iso: string): string {
  const d = new Date(iso);
  return d.toLocaleString("en-US", {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}

const MONTHS = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

export function dayLabel(iso: string): string {
  const [, m, d] = iso.split("-");
  return `${MONTHS[Number(m)]} ${Number(d)}`;
}

export const OUTCOME_COLORS: Record<string, string> = {
  Booked: "#16a34a",
  Transferred: "#0d9488",
  "Negotiation Failed": "#d97706",
  "No Loads Found": "#64748b",
  "Not Eligible": "#dc2626",
  Abandoned: "#9ca3af",
};

export const SENTIMENT_COLORS: Record<string, string> = {
  Positive: "#16a34a",
  Neutral: "#64748b",
  Frustrated: "#d97706",
  Negative: "#dc2626",
};

export function outcomeColor(outcome: string | null): string {
  if (!outcome) return "#94a3b8";
  return OUTCOME_COLORS[outcome] ?? "#6366f1";
}

export function sentimentColor(sentiment: string | null): string {
  if (!sentiment) return "#94a3b8";
  return SENTIMENT_COLORS[sentiment] ?? "#6366f1";
}
