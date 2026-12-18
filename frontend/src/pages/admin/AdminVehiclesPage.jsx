import { Archive, CheckCircle2, Edit2, Image, Plus, Trash2, Upload, X } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import { adminApi } from '../../api/adminApi';
import { brandApi } from '../../api/brandApi';
import {
  Badge,
  Button,
  Card,
  EmptyState,
  ErrorMessage,
  Input,
  LoadingSpinner,
  Select,
} from '../../components/common';
import VehicleImageManagerModal from '../../components/dashboard/VehicleImageManagerModal';
import { PageHeader } from '../../components/layout';
import { formatPrice, getStatusBadgeVariant } from '../../utils/formatters';

const EMPTY_FORM = {
  brand_id: '',
  model_name: '',
  manufacturing_year: '2026',
  price: '',
  battery_capacity: '',
  driving_range: '',
  motor_power: '',
  acceleration: '',
  top_speed: '',
  charging_time: '',
  seating_capacity: '5',
  body_type: 'SUV',
  transmission: 'Single-Speed Automatic',
  color: '',
  condition: 'NEW',
  description: '',
  is_featured: false,
  stock_quantity: '1',
};

export default function AdminVehiclesPage() {
  const [cars, setCars] = useState([]);
  const [brands, setBrands] = useState([]);
  const [inventories, setInventories] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [search, setSearch] = useState('');
  const [brandFilter, setBrandFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('');

  const [showForm, setShowForm] = useState(false);
  const [editingCar, setEditingCar] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [saving, setSaving] = useState(false);

  const [imageModalCar, setImageModalCar] = useState(null);
  const [selectedImage, setSelectedImage] = useState(null);
  const [imagePreviewUrl, setImagePreviewUrl] = useState('');
  const [imageError, setImageError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');
  const [pendingRetryCarId, setPendingRetryCarId] = useState(null);

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const [carsRes, brandsRes, invRes] = await Promise.all([
        adminApi.getAllCars({ limit: 100 }),
        brandApi.getBrands(),
        adminApi.getInventory(),
      ]);
      setCars(Array.isArray(carsRes) ? carsRes : []);
      setBrands(Array.isArray(brandsRes) ? brandsRes : []);
      const invMap = {};
      if (Array.isArray(invRes)) {
        invRes.forEach((item) => {
          invMap[item.car_id] = item;
        });
      }
      setInventories(invMap);
    } catch (err) {
      setError(err.message || 'Failed to load vehicles.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const brandNameMap = useMemo(() => {
    const map = {};
    brands.forEach((b) => {
      map[b.id] = b.name;
    });
    return map;
  }, [brands]);

  const filteredCars = useMemo(() => {
    return cars.filter((car) => {
      if (brandFilter && car.brand_id !== brandFilter) return false;
      if (statusFilter && car.status !== statusFilter) return false;
      if (search.trim()) {
        const q = search.trim().toLowerCase();
        const bName = (brandNameMap[car.brand_id] || '').toLowerCase();
        const mName = car.model_name.toLowerCase();
        if (!bName.includes(q) && !mName.includes(q)) return false;
      }
      return true;
    });
  }, [cars, brandFilter, statusFilter, search, brandNameMap]);

  const clearSelectedImage = () => {
    if (imagePreviewUrl) URL.revokeObjectURL(imagePreviewUrl);
    setSelectedImage(null);
    setImagePreviewUrl('');
    setImageError('');
  };

  const handleImageSelect = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setImageError('');
    const allowed = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
    if (!allowed.includes(file.type)) {
      setImageError('Invalid file type. Please select a JPG, JPEG, PNG, or WEBP image.');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setImageError('Image exceeds maximum size of 5 MB.');
      return;
    }
    if (imagePreviewUrl) URL.revokeObjectURL(imagePreviewUrl);
    setSelectedImage(file);
    setImagePreviewUrl(URL.createObjectURL(file));
  };

  const openCreateForm = () => {
    setEditingCar(null);
    setForm(EMPTY_FORM);
    clearSelectedImage();
    setPendingRetryCarId(null);
    setSuccessMsg('');
    setShowForm(true);
  };

  const openEditForm = (car) => {
    setEditingCar(car);
    setForm({
      brand_id: car.brand_id,
      model_name: car.model_name,
      manufacturing_year: String(car.manufacturing_year),
      price: String(car.price),
      battery_capacity: String(car.battery_capacity),
      driving_range: String(car.driving_range),
      motor_power: String(car.motor_power),
      acceleration: car.acceleration ? String(car.acceleration) : '',
      top_speed: car.top_speed ? String(car.top_speed) : '',
      charging_time: car.charging_time || '',
      seating_capacity: String(car.seating_capacity),
      body_type: car.body_type,
      transmission: car.transmission,
      color: car.color,
      condition: car.condition,
      description: car.description || '',
      is_featured: Boolean(car.is_featured),
      stock_quantity: String(inventories[car.id]?.stock_quantity ?? 1),
    });
    setShowForm(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError('');
    try {
      const payload = {
        brand_id: form.brand_id,
        model_name: form.model_name.trim(),
        manufacturing_year: Number(form.manufacturing_year),
        price: Number(form.price),
        battery_capacity: Number(form.battery_capacity),
        driving_range: Number(form.driving_range),
        motor_power: Number(form.motor_power),
        acceleration: form.acceleration ? Number(form.acceleration) : null,
        top_speed: form.top_speed ? Number(form.top_speed) : null,
        charging_time: form.charging_time.trim() || null,
        seating_capacity: Number(form.seating_capacity),
        body_type: form.body_type,
        transmission: form.transmission.trim(),
        color: form.color.trim(),
        condition: form.condition,
        description: form.description.trim() || null,
        is_featured: form.is_featured,
      };

      if (editingCar) {
        await adminApi.updateCar(editingCar.id, payload);
        setShowForm(false);
        setEditingCar(null);
        setSuccessMsg('Vehicle updated successfully.');
        await loadData();
      } else {
        let carId = pendingRetryCarId;
        if (!carId) {
          const created = await adminApi.createCar({
            ...payload,
            stock_quantity: Number(form.stock_quantity),
          });
          carId = created.id;
        }

        if (selectedImage) {
          try {
            await adminApi.uploadCarImage(carId, selectedImage);
          } catch (uploadErr) {
            setPendingRetryCarId(carId);
            setError(
              `Vehicle was created, but image upload failed: ${uploadErr.message || 'Upload error'}. Click "Retry Image Upload" to try again without creating a duplicate vehicle.`
            );
            await loadData();
            return;
          }
        }

        setPendingRetryCarId(null);
        clearSelectedImage();
        setShowForm(false);
        setSuccessMsg('Vehicle created successfully.');
        await loadData();
      }
    } catch (err) {
      setError(err.message || 'Failed to save vehicle.');
    } finally {
      setSaving(false);
    }
  };

  const handleStockUpdate = async (carId, currentStock) => {
    const input = window.prompt(
      'Enter new total stock quantity:',
      String(currentStock)
    );
    if (input === null) return;
    const qty = Number(input);
    if (Number.isNaN(qty) || qty < 0) return;
    setError('');
    try {
      await adminApi.updateInventory(carId, qty);
      await loadData();
    } catch (err) {
      setError(err.message || 'Failed to update stock.');
    }
  };

  return (
    <div>
      <PageHeader
        title="Vehicle Management"
        subtitle="Manage electric vehicle listings, images, availability, and stock."
        actions={
          <Button
            variant="primary"
            size="sm"
            onClick={() => (showForm ? setShowForm(false) : openCreateForm())}
          >
            <Plus className="h-4 w-4" aria-hidden="true" />
            {showForm ? 'Cancel' : 'Add EV Vehicle'}
          </Button>
        }
      />

      {error && <ErrorMessage message={error} className="mb-6" />}

      {successMsg && (
        <div className="mb-6 flex items-center gap-2 rounded-xl border border-green-200 bg-green-50 p-4 text-sm text-[#16A34A]">
          <CheckCircle2 className="h-5 w-5 shrink-0" aria-hidden="true" />
          <span>{successMsg}</span>
        </div>
      )}

      {showForm && (
        <Card className="mb-6">
          <h2 className="mb-4 text-lg font-semibold text-[#0F172A]">
            {editingCar ? `Edit ${editingCar.model_name}` : 'New Electric Vehicle'}
          </h2>
          <form
            onSubmit={handleSubmit}
            className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3"
          >
            <Select
              label="Brand"
              placeholder="Select Brand"
              value={form.brand_id}
              onChange={(e) => setForm({ ...form, brand_id: e.target.value })}
              options={brands.map((b) => ({ value: b.id, label: b.name }))}
              required
            />
            <Input
              label="Model Name"
              value={form.model_name}
              onChange={(e) => setForm({ ...form, model_name: e.target.value })}
              required
            />
            <Input
              label="Year"
              type="number"
              value={form.manufacturing_year}
              onChange={(e) =>
                setForm({ ...form, manufacturing_year: e.target.value })
              }
              required
            />
            <Input
              label="Price (USD)"
              type="number"
              step="0.01"
              value={form.price}
              onChange={(e) => setForm({ ...form, price: e.target.value })}
              required
            />
            <Input
              label="Battery (kWh)"
              type="number"
              step="0.01"
              value={form.battery_capacity}
              onChange={(e) =>
                setForm({ ...form, battery_capacity: e.target.value })
              }
              required
            />
            <Input
              label="Range (km)"
              type="number"
              value={form.driving_range}
              onChange={(e) =>
                setForm({ ...form, driving_range: e.target.value })
              }
              required
            />
            <Input
              label="Motor Power (kW)"
              type="number"
              step="0.01"
              value={form.motor_power}
              onChange={(e) =>
                setForm({ ...form, motor_power: e.target.value })
              }
              required
            />
            <Input
              label="0–100 km/h (s)"
              type="number"
              step="0.01"
              value={form.acceleration}
              onChange={(e) =>
                setForm({ ...form, acceleration: e.target.value })
              }
            />
            <Input
              label="Top Speed (km/h)"
              type="number"
              value={form.top_speed}
              onChange={(e) => setForm({ ...form, top_speed: e.target.value })}
            />
            <Input
              label="Charging Time"
              placeholder="e.g. 25 min (10-80% DC)"
              value={form.charging_time}
              onChange={(e) =>
                setForm({ ...form, charging_time: e.target.value })
              }
            />
            <Select
              label="Body Type"
              value={form.body_type}
              onChange={(e) => setForm({ ...form, body_type: e.target.value })}
              options={[
                { value: 'SEDAN', label: 'Sedan' },
                { value: 'SUV', label: 'SUV' },
                { value: 'CROSSOVER', label: 'Crossover' },
                { value: 'HATCHBACK', label: 'Hatchback' },
                { value: 'COUPE', label: 'Coupe' },
                { value: 'TRUCK', label: 'Truck' },
                { value: 'VAN', label: 'Van' },
              ]}
            />
            <Input
              label="Color"
              value={form.color}
              onChange={(e) => setForm({ ...form, color: e.target.value })}
              required
            />
            {!editingCar && (
              <Input
                label="Initial Stock"
                type="number"
                min="1"
                value={form.stock_quantity}
                onChange={(e) =>
                  setForm({ ...form, stock_quantity: e.target.value })
                }
                required
              />
            )}
            <label className="flex items-center gap-2 text-sm text-[#1E293B]">
              <input
                type="checkbox"
                checked={form.is_featured}
                onChange={(e) =>
                  setForm({ ...form, is_featured: e.target.checked })
                }
              />
              Featured Vehicle
            </label>
            {!editingCar && (
              <div className="sm:col-span-2 lg:col-span-3 rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] p-4">
                <label
                  htmlFor="vehicle-image-input"
                  className="block text-sm font-medium text-[#1E293B]"
                >
                  Vehicle Image (JPG, JPEG, PNG, WEBP — max 5 MB)
                </label>
                <div className="mt-2 flex flex-wrap items-center gap-4">
                  <label
                    htmlFor="vehicle-image-input"
                    className="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-[#1E293B] hover:bg-slate-50"
                  >
                    <Upload className="h-4 w-4 text-[#2563EB]" aria-hidden="true" />
                    {selectedImage ? 'Replace Image' : 'Select Image'}
                  </label>
                  <input
                    id="vehicle-image-input"
                    type="file"
                    accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
                    onChange={handleImageSelect}
                    className="sr-only"
                  />
                  {selectedImage && (
                    <div className="flex items-center gap-3">
                      <span className="text-sm text-[#64748B]">
                        {selectedImage.name}
                      </span>
                      <button
                        type="button"
                        onClick={clearSelectedImage}
                        aria-label="Remove selected image"
                        className="rounded p-1 text-[#DC2626] hover:bg-red-50"
                      >
                        <X className="h-4 w-4" aria-hidden="true" />
                      </button>
                    </div>
                  )}
                </div>
                {imageError && (
                  <p className="mt-2 text-xs text-[#DC2626]" role="alert">
                    {imageError}
                  </p>
                )}
                {imagePreviewUrl && (
                  <div className="mt-3 h-36 w-56 overflow-hidden rounded-lg border border-[#E2E8F0] bg-white">
                    <img
                      src={imagePreviewUrl}
                      alt="Selected vehicle preview"
                      className="h-full w-full object-cover"
                    />
                  </div>
                )}
              </div>
            )}
            <div className="sm:col-span-2 lg:col-span-3">
              <Button type="submit" variant="primary" loading={saving}>
                {editingCar
                  ? 'Save Changes'
                  : pendingRetryCarId
                    ? 'Retry Image Upload'
                    : 'Create Vehicle'}
              </Button>
            </div>
          </form>
        </Card>
      )}

      {/* Search & Filters */}
      <Card className="mb-6">
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <Input
            placeholder="Search by brand or model..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            aria-label="Search vehicles"
          />
          <Select
            placeholder="All Brands"
            value={brandFilter}
            onChange={(e) => setBrandFilter(e.target.value)}
            options={brands.map((b) => ({ value: b.id, label: b.name }))}
          />
          <Select
            placeholder="All Statuses"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            options={[
              { value: 'AVAILABLE', label: 'Available' },
              { value: 'RESERVED', label: 'Reserved' },
              { value: 'SOLD', label: 'Sold' },
              { value: 'INACTIVE', label: 'Inactive' },
            ]}
          />
        </div>
      </Card>

      {loading ? (
        <LoadingSpinner label="Loading vehicles..." />
      ) : filteredCars.length === 0 ? (
        <EmptyState
          title="No vehicles match your filters"
          description="Try clearing filters or add a new electric vehicle."
        />
      ) : (
        <Card padding="p-0" className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-[#E2E8F0] bg-slate-50 text-xs uppercase text-[#64748B]">
              <tr>
                <th className="px-4 py-3">Brand &amp; Model</th>
                <th className="px-4 py-3">Year</th>
                <th className="px-4 py-3">Price</th>
                <th className="px-4 py-3">Stock (Avail/Res/Sold)</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2E8F0]">
              {filteredCars.map((car) => {
                const inv = inventories[car.id];
                const avail = inv
                  ? inv.stock_quantity - inv.reserved_quantity - inv.sold_quantity
                  : 0;
                return (
                  <tr key={car.id}>
                    <td className="px-4 py-3 font-medium text-[#0F172A]">
                      {brandNameMap[car.brand_id] || 'EV'} {car.model_name}
                    </td>
                    <td className="px-4 py-3 text-[#64748B]">
                      {car.manufacturing_year}
                    </td>
                    <td className="px-4 py-3 font-medium">
                      {formatPrice(car.price)}
                    </td>
                    <td className="px-4 py-3 text-xs text-[#64748B]">
                      {inv ? (
                        <button
                          type="button"
                          onClick={() =>
                            handleStockUpdate(car.id, inv.stock_quantity)
                          }
                          className="font-medium text-[#2563EB] hover:underline"
                        >
                          {avail} / {inv.reserved_quantity} / {inv.sold_quantity}{' '}
                          (Total: {inv.stock_quantity})
                        </button>
                      ) : (
                        '—'
                      )}
                    </td>
                    <td className="px-4 py-3">
                      <Badge variant={getStatusBadgeVariant(car.status)}>
                        {car.status}
                      </Badge>
                    </td>
                    <td className="px-4 py-3 text-right">
                      <div className="inline-flex gap-1">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => setImageModalCar(car)}
                          aria-label="Manage images"
                        >
                          <Image className="h-4 w-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => openEditForm(car)}
                          aria-label="Edit vehicle"
                        >
                          <Edit2 className="h-4 w-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={async () => {
                            if (!window.confirm(`Archive ${car.model_name}?`))
                              return;
                            await adminApi.archiveCar(car.id);
                            await loadData();
                          }}
                          aria-label="Archive vehicle"
                        >
                          <Archive className="h-4 w-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={async () => {
                            if (!window.confirm(`Delete ${car.model_name}?`))
                              return;
                            try {
                              await adminApi.deleteCar(car.id);
                              await loadData();
                            } catch (err) {
                              setError(err.message);
                            }
                          }}
                          aria-label="Delete vehicle"
                        >
                          <Trash2 className="h-4 w-4 text-[#DC2626]" />
                        </Button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </Card>
      )}

      {imageModalCar && (
        <VehicleImageManagerModal
          car={imageModalCar}
          onClose={() => setImageModalCar(null)}
        />
      )}
    </div>
  );
}
