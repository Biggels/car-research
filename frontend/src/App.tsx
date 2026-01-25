import { useState, useEffect } from 'react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { VehicleTable } from '@/components/VehicleTable';
import { FilterPanel } from '@/components/FilterPanel';
import { CompareView } from '@/components/CompareView';
import { Charts } from '@/components/Charts';
import { VehicleDetailModal } from '@/components/VehicleDetailModal';
import { getVehicles, getVehicle, getFilterRanges, compareVehicles, getDistributions } from '@/lib/api';
import type { VehicleSummary, VehicleDetail, FilterRanges, VehicleFilters, Distributions } from '@/lib/types';

function App() {
  const [vehicles, setVehicles] = useState<VehicleSummary[]>([]);
  const [ranges, setRanges] = useState<FilterRanges | null>(null);
  const [filters, setFilters] = useState<VehicleFilters>({});
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [compareData, setCompareData] = useState<VehicleDetail[]>([]);
  const [distributions, setDistributions] = useState<Distributions | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [viewingVehicle, setViewingVehicle] = useState<VehicleDetail | null>(null);

  async function handleVehicleClick(id: number) {
    try {
      const vehicle = await getVehicle(id);
      setViewingVehicle(vehicle);
    } catch (e) {
      console.error('Failed to load vehicle details', e);
    }
  }

  // Load initial data
  useEffect(() => {
    async function load() {
      try {
        const [vehiclesData, rangesData, distData] = await Promise.all([
          getVehicles(),
          getFilterRanges(),
          getDistributions(),
        ]);
        setVehicles(vehiclesData);
        setRanges(rangesData);
        setDistributions(distData);
        setError(null);
      } catch (e) {
        setError('Failed to load data. Is the backend running?');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  // Reload vehicles when filters change
  useEffect(() => {
    async function load() {
      try {
        const vehiclesData = await getVehicles(filters);
        setVehicles(vehiclesData);
      } catch (e) {
        console.error('Failed to load vehicles', e);
      }
    }
    load();
  }, [filters]);

  // Load compare data when selection changes
  useEffect(() => {
    async function load() {
      if (selectedIds.length > 0) {
        try {
          const data = await compareVehicles(selectedIds);
          setCompareData(data);
        } catch (e) {
          console.error('Failed to load compare data', e);
        }
      } else {
        setCompareData([]);
      }
    }
    load();
  }, [selectedIds]);

  if (loading) {
    return <div className="flex items-center justify-center h-screen">Loading...</div>;
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="text-center">
          <p className="text-destructive mb-4">{error}</p>
          <p className="text-muted-foreground">Run the backend with: cd backend && uvicorn car_data.api.main:app --reload</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-screen">
      {/* Sidebar */}
      <aside className="w-64 border-r bg-card">
        <div className="p-4 border-b">
          <h1 className="text-xl font-bold">Car Research</h1>
        </div>
        {ranges && (
          <FilterPanel
            ranges={ranges}
            filters={filters}
            onFiltersChange={setFilters}
          />
        )}
      </aside>

      {/* Main content */}
      <main className="flex-1 overflow-auto p-6">
        <Tabs defaultValue="table">
          <div className="flex justify-between items-center mb-4">
            <TabsList>
              <TabsTrigger value="table">Table</TabsTrigger>
              <TabsTrigger value="compare">
                Compare {selectedIds.length > 0 && `(${selectedIds.length})`}
              </TabsTrigger>
              <TabsTrigger value="charts">Charts</TabsTrigger>
            </TabsList>
            <p className="text-sm text-muted-foreground">{vehicles.length} vehicles</p>
          </div>

          <TabsContent value="table">
            <VehicleTable
              vehicles={vehicles}
              selectedIds={selectedIds}
              onSelectionChange={setSelectedIds}
              onVehicleClick={handleVehicleClick}
            />
          </TabsContent>

          <TabsContent value="compare">
            <CompareView vehicles={compareData} />
          </TabsContent>

          <TabsContent value="charts">
            <Charts vehicles={vehicles} distributions={distributions} />
          </TabsContent>
        </Tabs>
      </main>

      <VehicleDetailModal
        vehicle={viewingVehicle}
        onClose={() => setViewingVehicle(null)}
      />
    </div>
  );
}

export default App;
