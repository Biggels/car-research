import { useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import type { VehicleDetail } from '@/lib/types';

interface VehicleDetailModalProps {
  vehicle: VehicleDetail | null;
  onClose: () => void;
}

function DetailRow({ label, value }: { label: string; value: string | number | null | undefined }) {
  if (value === null || value === undefined) return null;
  return (
    <div className="flex justify-between py-1">
      <span className="text-muted-foreground">{label}</span>
      <span className="font-medium">{value}</span>
    </div>
  );
}

export function VehicleDetailModal({ vehicle, onClose }: VehicleDetailModalProps) {
  useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', handleEscape);
    return () => document.removeEventListener('keydown', handleEscape);
  }, [onClose]);

  if (!vehicle) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      <div className="absolute inset-0 bg-black/50" onClick={onClose} />
      <div className="relative bg-background rounded-lg shadow-lg max-w-2xl w-full max-h-[90vh] overflow-auto m-4">
        <div className="sticky top-0 bg-background border-b p-4 flex justify-between items-center">
          <h2 className="text-xl font-bold">
            {vehicle.year} {vehicle.make} {vehicle.model}
          </h2>
          <button
            onClick={onClose}
            className="text-muted-foreground hover:text-foreground text-2xl leading-none"
          >
            &times;
          </button>
        </div>

        <div className="p-4 space-y-6">
          <div>
            <p className="text-muted-foreground">{vehicle.trim}</p>
            <p className="text-sm text-muted-foreground capitalize">{vehicle.body_style} &middot; {vehicle.powertrain.toUpperCase()}</p>
          </div>

          {vehicle.msrp && (
            <div className="text-2xl font-bold">${vehicle.msrp.toLocaleString()}</div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {vehicle.fuel_economy && (
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-base">Fuel Economy</CardTitle>
                </CardHeader>
                <CardContent className="text-sm">
                  <DetailRow label="City" value={vehicle.fuel_economy.mpg_city ? `${vehicle.fuel_economy.mpg_city} mpg` : null} />
                  <DetailRow label="Highway" value={vehicle.fuel_economy.mpg_highway ? `${vehicle.fuel_economy.mpg_highway} mpg` : null} />
                  <DetailRow label="Combined" value={vehicle.fuel_economy.mpg_combined ? `${vehicle.fuel_economy.mpg_combined} mpg` : null} />
                  {vehicle.fuel_economy.ev_range_miles ? (
                    <DetailRow label="EV Range" value={`${vehicle.fuel_economy.ev_range_miles} mi`} />
                  ) : null}
                  <DetailRow label="Fuel Type" value={vehicle.fuel_economy.fuel_type} />
                </CardContent>
              </Card>
            )}

            {(vehicle.safety_nhtsa || vehicle.safety_iihs) && (
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-base">Safety</CardTitle>
                </CardHeader>
                <CardContent className="text-sm">
                  {vehicle.safety_nhtsa && (
                    <>
                      <DetailRow
                        label="NHTSA Overall"
                        value={vehicle.safety_nhtsa.overall_rating ? `${vehicle.safety_nhtsa.overall_rating} stars` : null}
                      />
                      <DetailRow
                        label="Frontal"
                        value={vehicle.safety_nhtsa.frontal_rating ? `${vehicle.safety_nhtsa.frontal_rating} stars` : null}
                      />
                      <DetailRow
                        label="Side"
                        value={vehicle.safety_nhtsa.side_rating ? `${vehicle.safety_nhtsa.side_rating} stars` : null}
                      />
                      <DetailRow
                        label="Rollover"
                        value={vehicle.safety_nhtsa.rollover_rating ? `${vehicle.safety_nhtsa.rollover_rating} stars` : null}
                      />
                    </>
                  )}
                  {vehicle.safety_iihs?.top_safety_pick && (
                    <DetailRow label="IIHS" value={vehicle.safety_iihs.top_safety_pick} />
                  )}
                </CardContent>
              </Card>
            )}

            {vehicle.dimensions && (
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-base">Dimensions</CardTitle>
                </CardHeader>
                <CardContent className="text-sm">
                  <DetailRow label="Length" value={vehicle.dimensions.length ? `${vehicle.dimensions.length}"` : null} />
                  <DetailRow label="Width" value={vehicle.dimensions.width ? `${vehicle.dimensions.width}"` : null} />
                  <DetailRow label="Height" value={vehicle.dimensions.height ? `${vehicle.dimensions.height}"` : null} />
                  <DetailRow label="Wheelbase" value={vehicle.dimensions.wheelbase ? `${vehicle.dimensions.wheelbase}"` : null} />
                  <DetailRow label="Ground Clearance" value={vehicle.dimensions.ground_clearance ? `${vehicle.dimensions.ground_clearance}"` : null} />
                  <DetailRow label="Curb Weight" value={vehicle.dimensions.curb_weight ? `${vehicle.dimensions.curb_weight} lbs` : null} />
                  <DetailRow label="Cargo Volume" value={vehicle.dimensions.cargo_volume ? `${vehicle.dimensions.cargo_volume} cu ft` : null} />
                  <DetailRow label="Cargo (seats down)" value={vehicle.dimensions.cargo_volume_seats_down ? `${vehicle.dimensions.cargo_volume_seats_down} cu ft` : null} />
                  <DetailRow label="Passenger Volume" value={vehicle.dimensions.passenger_volume ? `${vehicle.dimensions.passenger_volume} cu ft` : null} />
                </CardContent>
              </Card>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
