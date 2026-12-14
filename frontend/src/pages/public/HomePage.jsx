import {
  ArrowRight,
  BatteryCharging,
  Car,
  Leaf,
  PlugZap,
  Search,
  ShieldCheck,
  Sparkles,
  Zap,
} from 'lucide-react';
import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { brandApi } from '../../api/brandApi';
import { catalogApi } from '../../api/catalogApi';
import {
  Button,
  Card,
  EmptyState,
  ErrorMessage,
  Input,
  LoadingSpinner,
  Select,
} from '../../components/common';
import { Container } from '../../components/layout';
import VehicleCard from '../../components/vehicle/VehicleCard';

const DEALERSHIP_BENEFITS = [
  {
    icon: Zap,
    title: 'Curated EV Selection',
    description:
      '100% electric inventory from leading EV manufacturers—no petrol or diesel vehicles.',
  },
  {
    icon: ShieldCheck,
    title: 'Transparent Vehicle Information',
    description:
      'Clear pricing, battery capacity, driving range, and motor specifications on every listing.',
  },
  {
    icon: Car,
    title: 'Secure Ordering Process',
    description:
      'Real-time inventory reservation and server-verified online payment processing.',
  },
  {
    icon: Sparkles,
    title: 'Dedicated Customer Support',
    description:
      'Test drive scheduling, order tracking, and direct single-dealer assistance.',
  },
];

const EV_BENEFITS = [
  {
    icon: Leaf,
    title: 'Zero Tailpipe Emissions',
    description: 'Drive with zero direct exhaust emissions while on the road.',
  },
  {
    icon: Zap,
    title: 'Electric Motor Efficiency',
    description:
      'Instant torque delivery and smooth, quiet single-speed acceleration.',
  },
  {
    icon: BatteryCharging,
    title: 'Regenerative Braking',
    description:
      'Recaptures kinetic energy during deceleration to help recharge the battery.',
  },
  {
    icon: PlugZap,
    title: 'Flexible Charging Options',
    description:
      'Compatible with home AC charging and public DC fast-charging networks.',
  },
];

export default function HomePage() {
  const navigate = useNavigate();
  const [keyword, setKeyword] = useState('');
  const [selectedBrand, setSelectedBrand] = useState('');

  const [featured, setFeatured] = useState([]);
  const [latest, setLatest] = useState([]);
  const [brands, setBrands] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    async function loadHomeData() {
      setLoading(true);
      setError('');
      try {
        const [featRes, latestRes, brandsRes] = await Promise.all([
          catalogApi.getFeaturedCars(6),
          catalogApi.getLatestCars(6),
          brandApi.getBrands(),
        ]);
        if (!active) return;
        const featList = Array.isArray(featRes) ? featRes : [];
        const featIds = new Set(featList.map((c) => c.id));
        const latestList = (Array.isArray(latestRes) ? latestRes : []).filter(
          (c) => !featIds.has(c.id)
        );
        setFeatured(featList);
        setLatest(latestList);
        setBrands(Array.isArray(brandsRes) ? brandsRes : []);
      } catch (err) {
        if (!active) return;
        setError(err.message || 'Unable to load marketplace data.');
      } finally {
        if (active) setLoading(false);
      }
    }
    loadHomeData();
    return () => {
      active = false;
    };
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    const params = new URLSearchParams();
    if (keyword.trim()) params.set('q', keyword.trim());
    if (selectedBrand) params.set('brand_id', selectedBrand);
    const qs = params.toString();
    navigate(qs ? `/vehicles?${qs}` : '/vehicles');
  };

  return (
    <div>
      {/* Hero Section */}
      <section className="bg-[#0F172A] text-white">
        <Container className="py-16 sm:py-24">
          <div className="grid grid-cols-1 items-center gap-10 lg:grid-cols-2">
            <div>
              <span className="inline-flex items-center gap-2 rounded-full bg-slate-800 px-3 py-1 text-xs font-medium text-[#06B6D4]">
                <Zap className="h-3.5 w-3.5" aria-hidden="true" />
                100% Electric Vehicle Dealership
              </span>
              <h1 className="mt-4 text-4xl font-bold tracking-tight sm:text-5xl">
                Drive the Future of Electric Mobility
              </h1>
              <p className="mt-4 max-w-xl text-base leading-relaxed text-slate-300 sm:text-lg">
                Browse our curated single-dealer collection of all-electric
                vehicles with transparent specifications, real-time availability,
                and secure online ordering.
              </p>
              <div className="mt-8 flex flex-wrap items-center gap-4">
                <Link to="/vehicles">
                  <Button variant="primary" size="lg">
                    Explore Electric Vehicles
                    <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </Button>
                </Link>
                <Link to="/brands">
                  <Button
                    variant="outline"
                    size="lg"
                    className="border-slate-600 bg-transparent text-white hover:bg-slate-800"
                  >
                    Browse Brands
                  </Button>
                </Link>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
              <h2 className="text-lg font-semibold text-white">
                Find Your Next EV
              </h2>
              <p className="mt-1 text-sm text-slate-400">
                Search by model, keyword, or electric brand.
              </p>
              <form onSubmit={handleSearch} className="mt-5 space-y-4">
                <Input
                  label="Keyword or Model"
                  placeholder="e.g. Model 3, Ioniq 5, SUV..."
                  value={keyword}
                  onChange={(e) => setKeyword(e.target.value)}
                  className="bg-white text-[#1E293B]"
                />
                <Select
                  label="EV Brand"
                  placeholder="All Brands"
                  value={selectedBrand}
                  onChange={(e) => setSelectedBrand(e.target.value)}
                  options={brands.map((b) => ({ value: b.id, label: b.name }))}
                />
                <Button type="submit" variant="primary" className="w-full">
                  <Search className="h-4 w-4" aria-hidden="true" />
                  Search Vehicles
                </Button>
              </form>
            </div>
          </div>
        </Container>
      </section>

      {/* Featured Electric Vehicles */}
      <section className="py-14">
        <Container>
          <div className="mb-8 flex items-end justify-between gap-4">
            <div>
              <h2 className="text-2xl font-bold text-[#0F172A] sm:text-3xl">
                Featured Electric Vehicles
              </h2>
              <p className="mt-1 text-sm text-[#64748B]">
                Hand-picked EVs currently available in our showroom.
              </p>
            </div>
            <Link
              to="/vehicles"
              className="text-sm font-medium text-[#2563EB] hover:underline"
            >
              View all vehicles
            </Link>
          </div>

          {loading ? (
            <LoadingSpinner label="Loading featured EVs..." />
          ) : error ? (
            <ErrorMessage message={error} />
          ) : featured.length === 0 ? (
            <EmptyState
              title="No featured vehicles yet"
              description="Check back soon or browse our full electric vehicle catalog."
              action={
                <Link to="/vehicles">
                  <Button variant="primary">Browse Catalog</Button>
                </Link>
              }
            />
          ) : (
            <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {featured.map((car) => (
                <VehicleCard key={car.id} car={car} />
              ))}
            </div>
          )}
        </Container>
      </section>

      {/* Popular Brands */}
      {brands.length > 0 && (
        <section className="border-y border-[#E2E8F0] bg-white py-14">
          <Container>
            <h2 className="text-2xl font-bold text-[#0F172A] sm:text-3xl">
              Popular EV Brands
            </h2>
            <p className="mt-1 text-sm text-[#64748B]">
              Select a manufacturer to filter available electric vehicles.
            </p>
            <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
              {brands.map((brand) => (
                <Link
                  key={brand.id}
                  to={`/vehicles?brand_id=${brand.id}`}
                  className="flex flex-col items-center justify-center rounded-xl border border-[#E2E8F0] bg-[#F8FAFC] p-4 text-center transition-colors hover:border-[#2563EB] hover:bg-white"
                >
                  {brand.logo_url ? (
                    <img
                      src={brand.logo_url}
                      alt={brand.name}
                      className="mb-2 h-10 w-10 object-contain"
                    />
                  ) : (
                    <Zap
                      className="mb-2 h-6 w-6 text-[#2563EB]"
                      aria-hidden="true"
                    />
                  )}
                  <span className="text-sm font-semibold text-[#0F172A]">
                    {brand.name}
                  </span>
                </Link>
              ))}
            </div>
          </Container>
        </section>
      )}

      {/* Latest Arrivals */}
      {!loading && !error && latest.length > 0 && (
        <section className="py-14">
          <Container>
            <h2 className="text-2xl font-bold text-[#0F172A] sm:text-3xl">
              Latest Arrivals
            </h2>
            <p className="mt-1 text-sm text-[#64748B]">
              Recently added electric vehicles ready for reservation.
            </p>
            <div className="mt-8 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {latest.map((car) => (
                <VehicleCard key={car.id} car={car} />
              ))}
            </div>
          </Container>
        </section>
      )}

      {/* Dealership Benefits */}
      <section className="border-t border-[#E2E8F0] bg-white py-14">
        <Container>
          <h2 className="text-2xl font-bold text-[#0F172A] sm:text-3xl">
            Why Choose EV Auto Marketplace
          </h2>
          <div className="mt-8 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {DEALERSHIP_BENEFITS.map((item) => {
              const Icon = item.icon;
              return (
                <Card key={item.title}>
                  <div className="mb-3 inline-flex rounded-lg bg-blue-50 p-2.5 text-[#2563EB]">
                    <Icon className="h-5 w-5" aria-hidden="true" />
                  </div>
                  <h3 className="text-base font-semibold text-[#0F172A]">
                    {item.title}
                  </h3>
                  <p className="mt-1.5 text-sm text-[#64748B]">
                    {item.description}
                  </p>
                </Card>
              );
            })}
          </div>
        </Container>
      </section>

      {/* EV Benefits */}
      <section className="py-14">
        <Container>
          <h2 className="text-2xl font-bold text-[#0F172A] sm:text-3xl">
            Benefits of Driving Electric
          </h2>
          <div className="mt-8 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {EV_BENEFITS.map((item) => {
              const Icon = item.icon;
              return (
                <Card key={item.title}>
                  <div className="mb-3 inline-flex rounded-lg bg-cyan-50 p-2.5 text-[#06B6D4]">
                    <Icon className="h-5 w-5" aria-hidden="true" />
                  </div>
                  <h3 className="text-base font-semibold text-[#0F172A]">
                    {item.title}
                  </h3>
                  <p className="mt-1.5 text-sm text-[#64748B]">
                    {item.description}
                  </p>
                </Card>
              );
            })}
          </div>
        </Container>
      </section>
    </div>
  );
}
