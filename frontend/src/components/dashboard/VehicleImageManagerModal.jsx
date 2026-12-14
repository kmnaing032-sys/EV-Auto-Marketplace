import { Car, Plus, Star, Trash2, X } from 'lucide-react';
import { useEffect, useState } from 'react';
import { adminApi } from '../../api/adminApi';
import { catalogApi } from '../../api/catalogApi';
import {
  Badge,
  Button,
  ErrorMessage,
  Input,
  LoadingSpinner,
} from '../common';

export default function VehicleImageManagerModal({ car, onClose }) {
  const [images, setImages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [imageUrl, setImageUrl] = useState('');
  const [isPrimary, setIsPrimary] = useState(false);
  const [displayOrder, setDisplayOrder] = useState('0');
  const [saving, setSaving] = useState(false);
  const [previewErr, setPreviewErr] = useState(false);

  const loadImages = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await catalogApi.getCarImages(car.id);
      setImages(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message || 'Failed to load vehicle images.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadImages();
  }, [car.id]);

  const handleAdd = async (e) => {
    e.preventDefault();
    if (!imageUrl.trim()) return;
    setSaving(true);
    setError('');
    try {
      await adminApi.addCarImage(car.id, {
        image_url: imageUrl.trim(),
        is_primary: isPrimary,
        display_order: Number(displayOrder) || 0,
      });
      setImageUrl('');
      setIsPrimary(false);
      setDisplayOrder('0');
      await loadImages();
    } catch (err) {
      setError(err.message || 'Failed to add image.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
      <div className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-xl bg-white p-6 shadow-xl">
        <div className="flex items-center justify-between border-b border-[#E2E8F0] pb-4">
          <div>
            <h2 className="text-lg font-bold text-[#0F172A]">
              Manage Images — {car.model_name}
            </h2>
            <p className="text-xs text-[#64748B]">
              Add image URLs, set primary image, and manage display order.
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close modal"
            className="rounded-lg p-1.5 text-[#64748B] hover:bg-slate-100"
          >
            <X className="h-5 w-5" aria-hidden="true" />
          </button>
        </div>

        {error && <ErrorMessage message={error} className="mt-4" />}

        <form onSubmit={handleAdd} className="mt-4 space-y-3 rounded-lg bg-[#F8FAFC] p-4">
          <Input
            label="Image URL"
            type="url"
            placeholder="https://..."
            value={imageUrl}
            onChange={(e) => {
              setImageUrl(e.target.value);
              setPreviewErr(false);
            }}
            required
          />
          {imageUrl.trim() && (
            <div className="h-32 w-48 overflow-hidden rounded-lg border border-[#E2E8F0] bg-white">
              {!previewErr ? (
                <img
                  src={imageUrl.trim()}
                  alt="Preview"
                  className="h-full w-full object-cover"
                  onError={() => setPreviewErr(true)}
                />
              ) : (
                <div className="flex h-full items-center justify-center text-xs text-[#64748B]">
                  Invalid image preview
                </div>
              )}
            </div>
          )}
          <div className="flex flex-wrap items-center gap-4">
            <div className="w-28">
              <Input
                label="Order"
                type="number"
                min="0"
                value={displayOrder}
                onChange={(e) => setDisplayOrder(e.target.value)}
              />
            </div>
            <label className="mt-5 flex items-center gap-2 text-sm text-[#1E293B]">
              <input
                type="checkbox"
                checked={isPrimary}
                onChange={(e) => setIsPrimary(e.target.checked)}
              />
              Set as Primary
            </label>
            <Button
              type="submit"
              variant="primary"
              size="sm"
              loading={saving}
              className="mt-5 ml-auto"
            >
              <Plus className="h-4 w-4" aria-hidden="true" />
              Add Image
            </Button>
          </div>
        </form>

        <div className="mt-6">
          {loading ? (
            <LoadingSpinner label="Loading images..." />
          ) : images.length === 0 ? (
            <p className="py-6 text-center text-sm text-[#64748B]">
              No images attached to this vehicle yet.
            </p>
          ) : (
            <div className="space-y-3">
              {images.map((img) => (
                <div
                  key={img.id}
                  className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-[#E2E8F0] p-3"
                >
                  <div className="flex items-center gap-3">
                    <div className="h-14 w-20 overflow-hidden rounded bg-slate-100">
                      <img
                        src={img.image_url}
                        alt="Vehicle"
                        className="h-full w-full object-cover"
                        onError={(e) => {
                          e.currentTarget.style.display = 'none';
                        }}
                      />
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        {img.is_primary && <Badge variant="cyan">Primary</Badge>}
                        <span className="text-xs text-[#64748B]">
                          Order: {img.display_order}
                        </span>
                      </div>
                      <p className="max-w-xs truncate text-xs text-[#64748B]">
                        {img.image_url}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    {!img.is_primary && (
                      <Button
                        variant="outline"
                        size="sm"
                        onClick={async () => {
                          await adminApi.setPrimaryCarImage(car.id, img.id);
                          await loadImages();
                        }}
                      >
                        <Star className="h-3.5 w-3.5" aria-hidden="true" />
                        Primary
                      </Button>
                    )}
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={async () => {
                        if (!window.confirm('Delete this image?')) return;
                        await adminApi.deleteCarImage(car.id, img.id);
                        await loadImages();
                      }}
                    >
                      <Trash2 className="h-4 w-4 text-[#DC2626]" />
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
