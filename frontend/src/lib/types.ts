export interface VehicleSummary {
  id: number;
  year: number;
  make: string;
  model: string;
  trim: string;
  body_style: string;
  powertrain: string;
  msrp: number | null;
  mpg_combined: number | null;
  nhtsa_overall: number | null;
  iihs_top_safety_pick: string | null;
}

export interface Dimensions {
  length: number | null;
  width: number | null;
  height: number | null;
  wheelbase: number | null;
  curb_weight: number | null;
  cargo_volume: number | null;
  cargo_volume_seats_down: number | null;
  passenger_volume: number | null;
  ground_clearance: number | null;
}

export interface FuelEconomy {
  mpg_city: number | null;
  mpg_highway: number | null;
  mpg_combined: number | null;
  mpge_city: number | null;
  mpge_highway: number | null;
  mpge_combined: number | null;
  ev_range_miles: number | null;
  fuel_type: string | null;
  battery_capacity_kwh: number | null;
}

export interface SafetyNHTSA {
  overall_rating: number | null;
  frontal_rating: number | null;
  side_rating: number | null;
  rollover_rating: number | null;
}

export interface SafetyIIHS {
  overall_rating: string | null;
  top_safety_pick: string | null;
}

export interface VehicleDetail extends VehicleSummary {
  dimensions: Dimensions | null;
  fuel_economy: FuelEconomy | null;
  safety_nhtsa: SafetyNHTSA | null;
  safety_iihs: SafetyIIHS | null;
}

export interface FilterRanges {
  years: number[];
  makes: string[];
  models: string[];
  body_styles: string[];
  powertrains: string[];
  msrp_min: number | null;
  msrp_max: number | null;
  mpg_min: number | null;
  mpg_max: number | null;
}

export interface VehicleFilters {
  year?: number;
  make?: string;
  model?: string;
  body_style?: string;
  powertrain?: string[];
  msrp_gte?: number;
  msrp_lte?: number;
  mpg_combined_gte?: number;
  nhtsa_overall_gte?: number;
}

export interface Distributions {
  mpg_by_powertrain: { powertrain: string; avg_mpg: number; count: number }[];
  count_by_make: { make: string; count: number }[];
}
