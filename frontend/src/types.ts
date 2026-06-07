export interface Load {
  load_id: string;
  origin: string;
  destination: string;
  pickup_datetime: string;
  delivery_datetime: string;
  equipment_type: string;
  loadboard_rate: number;
  notes: string | null;
  weight: number;
  commodity_type: string;
  num_of_pieces: number;
  miles: number;
  dimensions: string | null;
  booked: boolean;
  booked_at: string | null;
  booked_by_mc: string | null;
  agreed_rate: number | null;
}

export interface CallLog {
  id: number;
  call_id: string;
  carrier_mc_number: string | null;
  carrier_name: string | null;
  load_id: string | null;
  loadboard_rate: number | null;
  negotiated_rate: number | null;
  negotiation_rounds: number;
  sentiment: string | null;
  call_outcome: string | null;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface TimePoint {
  date: string;
  count: number;
}

export interface DashboardData {
  total_calls: number;
  calls_booked: number;
  booking_rate: number;
  total_loads: number;
  available_loads: number;
  loads_booked: number;
  avg_loadboard_rate: number | null;
  avg_negotiated_rate: number | null;
  avg_rate_delta: number | null;
  carriers_verified: number;
  eligible_carriers: number;
  outcomes: Record<string, number>;
  sentiment: Record<string, number>;
  calls_over_time: TimePoint[];
  recent_calls: CallLog[];
}
