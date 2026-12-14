import { BatteryCharging, Car, Gauge, Zap } from 'lucide-react';
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { catalogApi } from '../../api/catalogApi';
import { formatPrice, getStatusBadgeVariant } from '../../utils/formatters';
import { Badge, Button, Card } from '../common';

export default function VehicleCard({ car, imageUrl: initialImageUrl }) {
  const detailPath = `/vehicles/${car.slug || car.id}`;
  const [resolvedImage, setResolvedImage] = useState(initialImageUrl || '');
  const [imgError, setImgError] = useState(false);

  useEffect(() => {
    if (initialImageUrl) {
      setResolvedImage(initialImageUrl);
      setImgError(false);
      return;
    }

    let active = true;
    catalogApi
      .getCarImages(car.id)
      .then((imgs) => {
        if (!active || !Array.isArray(imgs) || imgs.length === 0) return;
        const primary = imgs.find((i) => i.is_primary) || imgs[0];
        if (primary?.image_url) {
          setResolvedImage(primary.image_url);
          setImgError(false);
        }
      })
      .catch(() => {
        // Keep fallback icon on error
      });

    return () => {
      active = false;
    };
  }, [car.id, initialImageUrl]);

  const showImage = Boolean(resolvedImage) && !imgError;

  return (
    <Card
      padding="p-0"
      className="group flex flex-col overflow-hidden transition-shadow hover:shadow-md"
    >
      <Link
        to={detailPath}
        className="relative aspect-[16/10] w-full overflow-hidden bg-slate-100"
      >
        {showImage ? (
          <img
            src={resolvedImage}
            alt={`${car.manufacturing_year} ${car.model_name}`}
            className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
            loading="lazy"
            onError={() => setImgError(true)}
          />
        ) : (
          <div className="flex h-full w-full flex-col items-center justify-center bg-slate-100 text-slate-400">
            <Car className="h-10 w-10" aria-hidden="true" />
            <span className="mt-1 text-xs">No image available</span>
          </div>
        )}
        <div className="absolute left-3 top-3 flex items-center gap-2">
          <Badge variant={getStatusBadgeVariant(car.status)}>
            {car.status}
          </Badge>
          {car.is_featured && <Badge variant="cyan">Featured</Badge>}
        </div>
      </Link>

      <div className="flex flex-1 flex-col p-5">
        <div className="flex items-start justify-between gap-2">
          <div>
            <p className="text-xs font-medium uppercase tracking-wider text-[#64748B]">
              {car.manufacturing_year} &middot; {car.body_type}
            </p>
            <Link to={detailPath}>
              <h3 className="mt-1 text-lg font-semibold text-[#0F172A] group-hover:text-[#2563EB] transition-colors">
                {car.model_name}
              </h3>
            </Link>
          </div>
        </div>

        <div className="mt-4 grid grid-cols-3 gap-2 border-y border-[#E2E8F0] py-3 text-xs text-[#64748B]">
          <div className="flex items-center gap-1.5">
            <Gauge className="h-4 w-4 text-[#2563EB]" aria-hidden="true" />
            <span>{car.driving_range} km</span>
          </div>
          <div className="flex items-center gap-1.5">
            <BatteryCharging
              className="h-4 w-4 text-[#06B6D4]"
              aria-hidden="true"
            />
            <span>{car.battery_capacity} kWh</span>
          </div>
          <div className="flex items-center gap-1.5">
            <Zap className="h-4 w-4 text-[#0F172A]" aria-hidden="true" />
            <span>{car.motor_power} kW</span>
          </div>
        </div>

        <div className="mt-4 flex items-center justify-between gap-3">
          <p className="text-xl font-bold text-[#0F172A]">
            {formatPrice(car.price)}
          </p>
          <Link to={detailPath}>
            <Button variant="outline" size="sm">
              View Details
            </Button>
          </Link>
        </div>
      </div>
    </Card>
  );
}
