import type { VehicleSummary, VehicleDetail, FilterRanges, VehicleFilters, Distributions } from './types';

const API_BASE = 'http://localhost:8000';

export async function getVehicles(filters: VehicleFilters = {}): Promise<VehicleSummary[]> {
  const params = new URLSearchParams();

  if (filters.year) params.set('year', String(filters.year));
  if (filters.make) params.set('make', filters.make);
  if (filters.model) params.set('model', filters.model);
  if (filters.body_style) params.set('body_style', filters.body_style);
  if (filters.powertrain?.length) params.set('powertrain', filters.powertrain.join(','));
  if (filters.msrp_gte) params.set('msrp_gte', String(filters.msrp_gte));
  if (filters.msrp_lte) params.set('msrp_lte', String(filters.msrp_lte));
  if (filters.mpg_combined_gte) params.set('mpg_combined_gte', String(filters.mpg_combined_gte));
  if (filters.nhtsa_overall_gte) params.set('nhtsa_overall_gte', String(filters.nhtsa_overall_gte));

  const url = `${API_BASE}/vehicles${params.toString() ? '?' + params.toString() : ''}`;
  const response = await fetch(url);
  return response.json();
}

export async function getVehicle(id: number): Promise<VehicleDetail> {
  const response = await fetch(`${API_BASE}/vehicles/${id}`);
  return response.json();
}

export async function compareVehicles(ids: number[]): Promise<VehicleDetail[]> {
  const response = await fetch(`${API_BASE}/vehicles/compare?ids=${ids.join(',')}`);
  return response.json();
}

export async function getFilterRanges(): Promise<FilterRanges> {
  const response = await fetch(`${API_BASE}/stats/ranges`);
  return response.json();
}

export async function getDistributions(): Promise<Distributions> {
  const response = await fetch(`${API_BASE}/stats/distributions`);
  return response.json();
}
