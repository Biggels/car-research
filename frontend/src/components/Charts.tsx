import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ScatterChart, Scatter } from 'recharts';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import type { VehicleSummary, Distributions } from '@/lib/types';

interface ChartsProps {
  vehicles: VehicleSummary[];
  distributions: Distributions | null;
}

const POWERTRAIN_COLORS: Record<string, string> = {
  ice: '#6b7280',
  hybrid: '#22c55e',
  phev: '#3b82f6',
  ev: '#a855f7',
};

export function Charts({ vehicles, distributions }: ChartsProps) {
  // Prepare scatter plot data: price vs MPG
  const scatterData = vehicles
    .filter(v => v.msrp && v.mpg_combined)
    .map(v => ({
      x: v.msrp!,
      y: v.mpg_combined!,
      name: `${v.year} ${v.make} ${v.model}`,
      powertrain: v.powertrain,
    }));

  // Group by powertrain for scatter plot
  const scatterByPowertrain = Object.keys(POWERTRAIN_COLORS).map(pt => ({
    powertrain: pt,
    data: scatterData.filter(d => d.powertrain === pt),
  })).filter(group => group.data.length > 0);

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Price vs. Fuel Economy</CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={400}>
            <ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 60 }}>
              <CartesianGrid />
              <XAxis
                type="number"
                dataKey="x"
                name="MSRP"
                tickFormatter={(v) => `$${(v/1000).toFixed(0)}k`}
              />
              <YAxis type="number" dataKey="y" name="MPG" />
              <Tooltip
                formatter={(value, name) => {
                  if (name === 'x') return [`$${Number(value).toLocaleString()}`, 'MSRP'];
                  if (name === 'y') return [value, 'MPG'];
                  return [value, name];
                }}
                labelFormatter={(_, payload) => {
                  if (payload && payload[0]) {
                    return payload[0].payload.name;
                  }
                  return '';
                }}
              />
              <Legend />
              {scatterByPowertrain.map(({ powertrain, data }) => (
                <Scatter
                  key={powertrain}
                  name={powertrain.toUpperCase()}
                  data={data}
                  fill={POWERTRAIN_COLORS[powertrain]}
                />
              ))}
            </ScatterChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      {distributions && (
        <>
          <Card>
            <CardHeader>
              <CardTitle>Average MPG by Powertrain</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={distributions.mpg_by_powertrain}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="powertrain" tickFormatter={(v) => v.toUpperCase()} />
                  <YAxis />
                  <Tooltip />
                  <Bar
                    dataKey="avg_mpg"
                    fill="#3b82f6"
                    label={{ position: 'top' }}
                  />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Vehicles by Make</CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={distributions.count_by_make} layout="vertical">
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis type="number" />
                  <YAxis dataKey="make" type="category" width={80} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#22c55e" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}
