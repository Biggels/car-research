import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Checkbox } from '@/components/ui/checkbox';
import { Slider } from '@/components/ui/slider';
import type { FilterRanges, VehicleFilters } from '@/lib/types';

interface FilterPanelProps {
  ranges: FilterRanges;
  filters: VehicleFilters;
  onFiltersChange: (filters: VehicleFilters) => void;
}

export function FilterPanel({ ranges, filters, onFiltersChange }: FilterPanelProps) {
  const powertrains = ['ice', 'hybrid', 'phev', 'ev'];

  return (
    <div className="space-y-6 p-4">
      <div>
        <Label>Year</Label>
        <Select
          value={filters.year?.toString() ?? 'all'}
          onValueChange={(v) => onFiltersChange({ ...filters, year: v !== 'all' ? Number(v) : undefined })}
        >
          <SelectTrigger>
            <SelectValue placeholder="All years" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All years</SelectItem>
            {ranges.years.map(year => (
              <SelectItem key={year} value={year.toString()}>{year}</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div>
        <Label>Make</Label>
        <Select
          value={filters.make ?? 'all'}
          onValueChange={(v) => onFiltersChange({ ...filters, make: v !== 'all' ? v : undefined })}
        >
          <SelectTrigger>
            <SelectValue placeholder="All makes" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All makes</SelectItem>
            {ranges.makes.map(make => (
              <SelectItem key={make} value={make}>{make}</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <div>
        <Label>Powertrain</Label>
        <div className="space-y-2 mt-2">
          {powertrains.map(pt => (
            <div key={pt} className="flex items-center gap-2">
              <Checkbox
                id={pt}
                checked={filters.powertrain?.includes(pt) ?? false}
                onCheckedChange={(checked) => {
                  const current = filters.powertrain ?? [];
                  const updated = checked
                    ? [...current, pt]
                    : current.filter(p => p !== pt);
                  onFiltersChange({ ...filters, powertrain: updated.length ? updated : undefined });
                }}
              />
              <label htmlFor={pt} className="text-sm">{pt.toUpperCase()}</label>
            </div>
          ))}
        </div>
      </div>

      {ranges.mpg_min && ranges.mpg_max && (
        <div>
          <Label>Min MPG: {filters.mpg_combined_gte ?? ranges.mpg_min}</Label>
          <Slider
            min={ranges.mpg_min}
            max={ranges.mpg_max}
            step={1}
            value={[filters.mpg_combined_gte ?? ranges.mpg_min]}
            onValueChange={([v]) => onFiltersChange({ ...filters, mpg_combined_gte: v })}
            className="mt-2"
          />
        </div>
      )}

      <div>
        <Label>Min Safety Rating</Label>
        <Select
          value={filters.nhtsa_overall_gte?.toString() ?? 'all'}
          onValueChange={(v) => onFiltersChange({ ...filters, nhtsa_overall_gte: v !== 'all' ? Number(v) : undefined })}
        >
          <SelectTrigger>
            <SelectValue placeholder="Any rating" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">Any rating</SelectItem>
            {[5, 4, 3].map(rating => (
              <SelectItem key={rating} value={rating.toString()}>{rating}+ stars</SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>
    </div>
  );
}
