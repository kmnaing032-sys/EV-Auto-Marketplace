import {
  ArrowLeft,
  BatteryCharging,
  Car,
  CheckCircle2,
  ChevronRight,
  Gauge,
  ShoppingCart,
  Zap,
} from 'lucide-react';
import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom';
import { tokenStorage } from '../../api/axiosClient';
import { brandApi } from '../../api/brandApi';
import { cartApi } from '../../api/cartApi';
import { catalogApi } from '../../api/catalogApi';
import {
  Badge,
  Button,
  Card,
  ErrorMessage,
  LoadingSpinner,
} from '../../components/common';
import { Container } from '../../components/layout';
import { formatPrice, getStatusBadgeVariant } from '../../utils/formatters';

export default function VehicleDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const location = useLocation();

  const [car, setCar] = useState(null);
  const [brand, setBrand] = useState(null);
  const [images, setImages] = useState([]);
  const [activeImage, setActiveImage] = useState('');
  const [imgError, setImgError] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [submitting, setSubmitting] = useState(false);
  const [actionError, setActionError] = useState('');
  const [addedSuccess, setAddedSuccess] = useState(false);

  useEffect(() => {
    let active = true;
    async function loadVehicle() {
      setLoading(true);
      setError('');
      setActionError('');
      setAddedSuccess(false);
      try {
        const carData = await catalogApi.getCarDetail(id);
        if (!active) return;
        setCar(carData);

        const [imgRes, brandRes] = await Promise.allSettled([
          catalogApi.getCarImages(carData.id),
          brandApi.getBrandById(carData.brand_id),
        ]);
        if (!active) return;

        if (imgRes.status === 'fulfilled' && Array.isArray(imgRes.value)) {
          setImages(imgRes.value);
          const primary =
            imgRes.value.find((img) => img.is_primary) || imgRes.value[0];
          setActiveImage(primary?.image_url || '');
        }
        if (brandRes.status === 'fulfilled') {
          setBrand(brandRes.value);
        }
      } catch (err) {
        if (!active) return;
        setError(err.message || 'Unable to load vehicle details.');
      } finally {
        if (active) setLoading(false);
      }
    }
    loadVehicle();
    return () => {
      active = false;
    };
  }, [id]);

  const handleCartAction = async (mode) => {
    if (!car || submitting) return;
    setActionError('');
    setAddedSuccess(false);

    if (!tokenStorage.getAccessToken()) {
      navigate('/login', {
        state: { from: location.pathname, action: mode, carId: car.id },
      });
      return;
    }

    setSubmitting(true);
    try {
      await cartApi.addToCart(car.id, 1);
      if (mode === 'buy_now') {
        navigate('/cart');
      } else {
        setAddedSuccess(true);
      }
    } catch (err) {
      if (err.status === 401 || err.status === 403) {
        navigate('/login', {
          state: { from: location.pathname, action: mode, carId: car.id },
        });
        return;
      }
      setActionError(err.message || 'Unable to add vehicle to cart.');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <Container className="py-16">
        <LoadingSpinner label="Loading vehicle details..." />
      </Container>
    );
  }

  if (error || !car) {
    return (
      <Container className="py-12">
        <ErrorMessage
          title="Vehicle Unavailable"
          message={error || 'The requested electric vehicle could not be found.'}
        />
        <div className="mt-6">
          <Link to="/vehicles">
            <Button variant="outline">
              <ArrowLeft className="h-4 w-4" aria-hidden="true" />
              Back to Electric Vehicles
            </Button>
          </Link>
        </div>
      </Container>
    );
  }

  const isAvailable = car.status === 'AVAILABLE';

  const specs = [
    { label: 'Brand', value: brand?.name },
    { label: 'Model', value: car.model_name },
    { label: 'Manufacturing Year', value: car.manufacturing_year },
    { label: 'Body Type', value: car.body_type },
    { label: 'Condition', value: car.condition },
    { label: 'Color', value: car.color },
    { label: 'Transmission', value: car.transmission },
    { label: 'Seating Capacity', value: `${car.seating_capacity} seats` },
    { label: 'Driving Range', value: `${car.driving_range} km` },
    { label: 'Battery Capacity', value: `${car.battery_capacity} kWh` },
    { label: 'Motor Power', value: `${car.motor_power} kW` },
    {
      label: '0–100 km/h Acceleration',
      value: car.acceleration ? `${car.acceleration} s` : null,
    },
    {
      label: 'Top Speed',
      value: car.top_speed ? `${car.top_speed} km/h` : null,
    },
    { label: 'Charging Time', value: car.charging_time },
    { label: 'Availability', value: car.status },
  ].filter((item) => item.value !== null && item.value !== undefined && item.value !== '');

  return (
    <Container className="py-10">
      {/* Breadcrumb */}
      <nav
        aria-label="Breadcrumb"
        className="mb-6 flex items-center gap-2 text-sm text-[#64748B]"
      >
        <Link to="/" className="hover:text-[#2563EB]">
          Home
        </Link>
        <ChevronRight className="h-4 w-4" aria-hidden="true" />
        <Link to="/vehicles" className="hover:text-[#2563EB]">
          Electric Vehicles
        </Link>
        <ChevronRight className="h-4 w-4" aria-hidden="true" />
        <span className="font-medium text-[#0F172A]">{car.model_name}</span>
      </nav>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        {/* Image Gallery */}
        <div className="lg:col-span-7">
          <div className="overflow-hidden rounded-xl border border-[#E2E8F0] bg-white">
            <div className="aspect-[16/10] w-full bg-slate-100">
              {activeImage && !imgError ? (
                <img
                  src={activeImage}
                  alt={`${car.manufacturing_year} ${car.model_name}`}
                  className="h-full w-full object-cover"
                  onError={() => setImgError(true)}
                />
              ) : (
                <div className="flex h-full w-full flex-col items-center justify-center text-slate-400">
                  <Car className="h-14 w-14" aria-hidden="true" />
                  <span className="mt-2 text-sm">No vehicle image available</span>
                </div>
              )}
            </div>

            {images.length > 1 && (
              <div className="flex gap-3 overflow-x-auto border-t border-[#E2E8F0] p-4">
                {images.map((img) => (
                  <button
                    key={img.id}
                    type="button"
                    onClick={() => {
                      setActiveImage(img.image_url);
                      setImgError(false);
                    }}
                    className={`h-16 w-24 shrink-0 overflow-hidden rounded-lg border-2 transition-colors ${
                      activeImage === img.image_url
                        ? 'border-[#2563EB]'
                        : 'border-transparent opacity-75 hover:opacity-100'
                    }`}
                  >
                    <img
                      src={img.image_url}
                      alt={`${car.model_name} thumbnail`}
                      className="h-full w-full object-cover"
                    />
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Summary & Actions */}
        <div className="lg:col-span-5">
          <Card className="sticky top-24">
            <div className="flex items-center gap-2">
              <Badge variant={getStatusBadgeVariant(car.status)}>
                {car.status}
              </Badge>
              {car.is_featured && <Badge variant="cyan">Featured</Badge>}
            </div>

            <p className="mt-3 text-sm font-medium text-[#64748B]">
              {brand?.name ? `${brand.name} · ` : ''}
              {car.manufacturing_year}
            </p>
            <h1 className="mt-1 text-2xl font-bold text-[#0F172A] sm:text-3xl">
              {car.model_name}
            </h1>

            <p className="mt-4 text-3xl font-bold text-[#0F172A]">
              {formatPrice(car.price)}
            </p>

            <div className="mt-6 grid grid-cols-3 gap-3 rounded-xl bg-[#F8FAFC] p-4 text-center">
              <div>
                <Gauge
                  className="mx-auto h-5 w-5 text-[#2563EB]"
                  aria-hidden="true"
                />
                <p className="mt-1 text-sm font-semibold text-[#0F172A]">
                  {car.driving_range} km
                </p>
                <p className="text-xs text-[#64748B]">Range</p>
              </div>
              <div>
                <BatteryCharging
                  className="mx-auto h-5 w-5 text-[#06B6D4]"
                  aria-hidden="true"
                />
                <p className="mt-1 text-sm font-semibold text-[#0F172A]">
                  {car.battery_capacity} kWh
                </p>
                <p className="text-xs text-[#64748B]">Battery</p>
              </div>
              <div>
                <Zap
                  className="mx-auto h-5 w-5 text-[#0F172A]"
                  aria-hidden="true"
                />
                <p className="mt-1 text-sm font-semibold text-[#0F172A]">
                  {car.motor_power} kW
                </p>
                <p className="text-xs text-[#64748B]">Power</p>
              </div>
            </div>

            {actionError && (
              <ErrorMessage message={actionError} className="mt-4" />
            )}

            {addedSuccess && (
              <div className="mt-4 flex items-center gap-2 rounded-lg border border-green-200 bg-green-50 p-3 text-sm text-[#16A34A]">
                <CheckCircle2 className="h-4 w-4 shrink-0" aria-hidden="true" />
                <span>Added to your shopping cart.</span>
                <Link
                  to="/cart"
                  className="ml-auto font-semibold underline"
                >
                  View Cart
                </Link>
              </div>
            )}

            <div className="mt-6 flex flex-col gap-3">
              <Button
                variant="primary"
                size="lg"
                disabled={!isAvailable}
                loading={submitting}
                onClick={() => handleCartAction('buy_now')}
              >
                {isAvailable ? 'Buy Now' : `Currently ${car.status}`}
              </Button>
              <Button
                variant="outline"
                size="lg"
                disabled={!isAvailable}
                loading={submitting}
                onClick={() => handleCartAction('add_to_cart')}
              >
                <ShoppingCart className="h-4 w-4" aria-hidden="true" />
                Add to Cart
              </Button>
            </div>
          </Card>
        </div>
      </div>

      {/* Description & Specifications */}
      <div className="mt-10 grid grid-cols-1 gap-8 lg:grid-cols-12">
        {car.description && (
          <Card className="lg:col-span-5">
            <h2 className="text-lg font-semibold text-[#0F172A]">
              Vehicle Overview
            </h2>
            <p className="mt-3 whitespace-pre-line text-sm leading-relaxed text-[#1E293B]">
              {car.description}
            </p>
          </Card>
        )}

        <Card className={car.description ? 'lg:col-span-7' : 'lg:col-span-12'}>
          <h2 className="text-lg font-semibold text-[#0F172A]">
            Technical Specifications
          </h2>
          <dl className="mt-4 divide-y divide-[#E2E8F0]">
            {specs.map((spec) => (
              <div
                key={spec.label}
                className="flex items-center justify-between py-3 text-sm"
              >
                <dt className="text-[#64748B]">{spec.label}</dt>
                <dd className="font-medium text-[#0F172A]">{spec.value}</dd>
              </div>
            ))}
          </dl>
        </Card>
      </div>
    </Container>
  );
}
