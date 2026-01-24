import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import type { VehicleDetail } from '@/lib/types';

interface CompareViewProps {
  vehicles: VehicleDetail[];
}

function CompareRow({ label, values }: { label: string; values: (string | number | null)[] }) {
  return (
    <tr className="border-b">
      <td className="py-2 font-medium text-muted-foreground">{label}</td>
      {values.map((value, i) => (
        <td key={i} className="py-2 text-center">{value ?? '—'}</td>
      ))}
    </tr>
  );
}

export function CompareView({ vehicles }: CompareViewProps) {
  if (vehicles.length === 0) {
    return <p className="text-muted-foreground">Select vehicles to compare (up to 4)</p>;
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Comparison</CardTitle>
      </CardHeader>
      <CardContent>
        <table className="w-full">
          <thead>
            <tr className="border-b">
              <th className="py-2 text-left"></th>
              {vehicles.map(v => (
                <th key={v.id} className="py-2 text-center">
                  {v.year} {v.make} {v.model}
                  <br />
                  <span className="text-sm font-normal text-muted-foreground">{v.trim}</span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            <CompareRow
              label="MSRP"
              values={vehicles.map(v => v.msrp ? `$${v.msrp.toLocaleString()}` : null)}
            />
            <CompareRow
              label="Powertrain"
              values={vehicles.map(v => v.powertrain.toUpperCase())}
            />
            <CompareRow
              label="MPG Combined"
              values={vehicles.map(v => v.fuel_economy?.mpg_combined ?? null)}
            />
            <CompareRow
              label="MPG City"
              values={vehicles.map(v => v.fuel_economy?.mpg_city ?? null)}
            />
            <CompareRow
              label="MPG Highway"
              values={vehicles.map(v => v.fuel_economy?.mpg_highway ?? null)}
            />
            <CompareRow
              label="NHTSA Overall"
              values={vehicles.map(v => v.safety_nhtsa?.overall_rating ? `${v.safety_nhtsa.overall_rating}★` : null)}
            />
            <CompareRow
              label="IIHS Top Safety Pick"
              values={vehicles.map(v => v.safety_iihs?.top_safety_pick ?? null)}
            />
            <CompareRow
              label="Cargo Volume (cu ft)"
              values={vehicles.map(v => v.dimensions?.cargo_volume ?? null)}
            />
            <CompareRow
              label="Cargo (seats down)"
              values={vehicles.map(v => v.dimensions?.cargo_volume_seats_down ?? null)}
            />
          </tbody>
        </table>
      </CardContent>
    </Card>
  );
}
