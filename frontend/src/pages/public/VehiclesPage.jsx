import {
  ChevronLeft,
  ChevronRight,
  Search,
  SlidersHorizontal,
  X,
} from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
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
import { Container, PageHeader } from '../../components/layout';
import VehicleCard from '../../components/vehicle/VehicleCard';

const BODY_TYPE_OPTIONS = [
  { value: 'SEDAN', label: 'Sedan' },
  { value: 'SUV', label: 'SUV' },
  { value: 'HATCHBACK', label: 'Hatchback' },
  { value: 'COUPE', label: 'Coupe' },
  { value: 'CROSSOVER', label: 'Crossover' },
  { value: 'TRUCK', label: 'Truck' },
  { value: 'VAN', label: 'Van' },
  { value: 'OTHER', label: 'Other' },
];

const AVAILABILITY_OPTIONS = [
  { value: 'AVAILABLE', label: 'Available' },
  { value: 'RESERVED', label: 'Reserved' },
  { value: 'SOLD', label: 'Sold' },
];

const SORT_OPTIONS = [
  { value: 'newest', label: 'Newest First' },
  { value: 'price_asc', label: 'Price: Low to High' },
  { value: 'price_desc', label: 'Price: High to Low' },
  { value: 'range_desc', label: 'Longest Driving Range' },
];

const PAGE_SIZE = 12;

export default function VehiclesPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [mobileFiltersOpen, setMobileFiltersOpen] = useState(false);

  const [brands, setBrands] = useState([]);
  const [cars, setCars] = useState([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const filters = useMemo(
    () => ({
      q: searchParams.get('q') || '',
      brand_id: searchParams.get('brand_id') || '',
      min_price: searchParams.get('min_price') || '',
      max_price: searchParams.get('max_price') || '',
      manufacturing_year: searchParams.get('manufacturing_year') || '',
      min_range: searchParams.get('min_range') || '',
      min_battery: searchParams.get('min_battery') || '',
      body_type: searchParams.get('body_type') || '',
      availability: searchParams.get('availability') || '',
      sort_by: searchParams.get('sort_by') || 'newest',
      page: Math.max(1, Number(searchParams.get('page') || 1)),
    }),
    [searchParams]
  );

  const [keywordInput, setKeywordInput] = useState(filters.q);

  useEffect(() => {
    setKeywordInput(filters.q);
  }, [filters.q]);

  useEffect(() => {
    brandApi
      .getBrands()
      .then((res) => setBrands(Array.isArray(res) ? res : []))
      .catch(() => setBrands([]));
  }, []);

  useEffect(() => {
    let active = true;
    async function loadCatalog() {
      setLoading(true);
      setError('');
      try {
        const params = {
          page: filters.page,
          page_size: PAGE_SIZE,
          sort_by: filters.sort_by,
        };
        if (filters.q) params.q = filters.q;
        if (filters.brand_id) params.brand_id = filters.brand_id;
        if (filters.min_price) params.min_price = filters.min_price;
        if (filters.max_price) params.max_price = filters.max_price;
        if (filters.manufacturing_year)
          params.manufacturing_year = Number(filters.manufacturing_year);
        if (filters.min_range) params.min_range = Number(filters.min_range);
        if (filters.min_battery) params.min_battery = filters.min_battery;
        if (filters.body_type) params.body_type = filters.body_type;
        if (filters.availability) params.availability = filters.availability;

        const data = await catalogApi.browseCars(params);
        if (!active) return;
        setCars(Array.isArray(data?.items) ? data.items : []);
        setTotal(data?.total ?? 0);
        setTotalPages(data?.total_pages ?? 0);
      } catch (err) {
        if (!active) return;
        setError(err.message || 'Failed to load electric vehicles.');
      } finally {
        if (active) setLoading(false);
      }
    }
    loadCatalog();
    return () => {
      active = false;
    };
  }, [filters]);

  const updateParam = (key, value, resetPage = true) => {
    const next = new URLSearchParams(searchParams);
    if (value !== '' && value !== null && value !== undefined) {
      next.set(key, String(value));
    } else {
      next.delete(key);
    }
    if (resetPage && key !== 'page') {
      next.delete('page');
    }
    setSearchParams(next);
  };

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    updateParam('q', keywordInput.trim(), true);
  };

  const clearAllFilters = () => {
    setKeywordInput('');
    setSearchParams({});
  };

  const hasActiveFilters =
    filters.q ||
    filters.brand_id ||
    filters.min_price ||
    filters.max_price ||
    filters.manufacturing_year ||
    filters.min_range ||
    filters.min_battery ||
    filters.body_type ||
    filters.availability;

  const filterPanel = (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-base font-semibold text-[#0F172A]">Filters</h2>
        {hasActiveFilters && (
          <button
            type="button"
            onClick={clearAllFilters}
            className="text-xs font-medium text-[#2563EB] hover:underline"
          >
            Clear all
          </button>
        )}
      </div>

      <Select
        label="Brand"
        placeholder="All Brands"
        value={filters.brand_id}
        onChange={(e) => updateParam('brand_id', e.target.value)}
        options={brands.map((b) => ({ value: b.id, label: b.name }))}
      />

      <div className="grid grid-cols-2 gap-3">
        <Input
          label="Min Price ($)"
          type="number"
          min="0"
          placeholder="0"
          value={filters.min_price}
          onChange={(e) => updateParam('min_price', e.target.value)}
        />
        <Input
          label="Max Price ($)"
          type="number"
          min="0"
          placeholder="Any"
          value={filters.max_price}
          onChange={(e) => updateParam('max_price', e.target.value)}
        />
      </div>

      <Input
        label="Model Year"
        type="number"
        min="2005"
        placeholder="e.g. 2026"
        value={filters.manufacturing_year}
        onChange={(e) => updateParam('manufacturing_year', e.target.value)}
      />

      <Input
        label="Min Driving Range (km)"
        type="number"
        min="0"
        placeholder="e.g. 400"
        value={filters.min_range}
        onChange={(e) => updateParam('min_range', e.target.value)}
      />

      <Input
        label="Min Battery (kWh)"
        type="number"
        min="0"
        placeholder="e.g. 60"
        value={filters.min_battery}
        onChange={(e) => updateParam('min_battery', e.target.value)}
      />

      <Select
        label="Body Type"
        placeholder="All Body Types"
        value={filters.body_type}
        onChange={(e) => updateParam('body_type', e.target.value)}
        options={BODY_TYPE_OPTIONS}
      />

      <Select
        label="Availability"
        placeholder="All Available & Reserved"
        value={filters.availability}
        onChange={(e) => updateParam('availability', e.target.value)}
        options={AVAILABILITY_OPTIONS}
      />
    </div>
  );

  return (
    <Container className="py-10">
      <PageHeader
        title="Electric Vehicles"
        subtitle="Browse our 100% electric vehicle inventory with real-time availability."
      />

      {/* Search & Sort Toolbar */}
      <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <form
          onSubmit={handleSearchSubmit}
          className="flex flex-1 items-center gap-2"
        >
          <div className="relative flex-1 max-w-md">
            <Input
              placeholder="Search by brand, model, or keyword..."
              value={keywordInput}
              onChange={(e) => setKeywordInput(e.target.value)}
              aria-label="Search electric vehicles"
            />
          </div>
          <Button type="submit" variant="primary">
            <Search className="h-4 w-4" aria-hidden="true" />
            <span className="hidden sm:inline">Search</span>
          </Button>
          <Button
            type="button"
            variant="outline"
            className="lg:hidden"
            onClick={() => setMobileFiltersOpen(true)}
          >
            <SlidersHorizontal className="h-4 w-4" aria-hidden="true" />
            Filters
          </Button>
        </form>

        <div className="flex items-center gap-3">
          <span className="text-sm text-[#64748B]">
            {loading ? 'Loading...' : `${total} vehicle${total === 1 ? '' : 's'}`}
          </span>
          <div className="w-48">
            <Select
              aria-label="Sort vehicles"
              value={filters.sort_by}
              onChange={(e) => updateParam('sort_by', e.target.value)}
              options={SORT_OPTIONS}
            />
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-4">
        {/* Desktop Sidebar */}
        <aside className="hidden lg:block">
          <Card>{filterPanel}</Card>
        </aside>

        {/* Mobile Filter Drawer */}
        {mobileFiltersOpen && (
          <div className="fixed inset-0 z-50 flex lg:hidden">
            <div
              className="fixed inset-0 bg-slate-900/50"
              onClick={() => setMobileFiltersOpen(false)}
            />
            <div className="relative ml-auto flex h-full w-full max-w-xs flex-col overflow-y-auto bg-white p-6 shadow-xl">
              <div className="mb-4 flex items-center justify-between">
                <span className="text-base font-semibold text-[#0F172A]">
                  Filter Vehicles
                </span>
                <button
                  type="button"
                  onClick={() => setMobileFiltersOpen(false)}
                  aria-label="Close filters"
                  className="rounded-lg p-1.5 text-[#64748B] hover:bg-slate-100"
                >
                  <X className="h-5 w-5" aria-hidden="true" />
                </button>
              </div>
              {filterPanel}
              <div className="mt-6">
                <Button
                  variant="primary"
                  className="w-full"
                  onClick={() => setMobileFiltersOpen(false)}
                >
                  Apply Filters
                </Button>
              </div>
            </div>
          </div>
        )}

        {/* Vehicle Grid */}
        <div className="lg:col-span-3">
          {loading ? (
            <LoadingSpinner label="Loading electric vehicles..." />
          ) : error ? (
            <ErrorMessage message={error} />
          ) : cars.length === 0 ? (
            <EmptyState
              title="No matching electric vehicles"
              description="Try adjusting your search or clearing some filters."
              action={
                hasActiveFilters ? (
                  <Button variant="primary" onClick={clearAllFilters}>
                    Clear All Filters
                  </Button>
                ) : null
              }
            />
          ) : (
            <>
              <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 xl:grid-cols-3">
                {cars.map((car) => (
                  <VehicleCard key={car.id} car={car} />
                ))}
              </div>

              {totalPages > 1 && (
                <div className="mt-8 flex items-center justify-between border-t border-[#E2E8F0] pt-6">
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={filters.page <= 1}
                    onClick={() =>
                      updateParam('page', filters.page - 1, false)
                    }
                  >
                    <ChevronLeft className="h-4 w-4" aria-hidden="true" />
                    Previous
                  </Button>
                  <span className="text-sm text-[#64748B]">
                    Page {filters.page} of {totalPages}
                  </span>
                  <Button
                    variant="outline"
                    size="sm"
                    disabled={filters.page >= totalPages}
                    onClick={() =>
                      updateParam('page', filters.page + 1, false)
                    }
                  >
                    Next
                    <ChevronRight className="h-4 w-4" aria-hidden="true" />
                  </Button>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </Container>
  );
}
