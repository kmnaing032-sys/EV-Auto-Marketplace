import { Plus, Trash2 } from 'lucide-react';
import { useEffect, useState } from 'react';
import { adminApi } from '../../api/adminApi';
import { brandApi } from '../../api/brandApi';
import {
  Badge,
  Button,
  Card,
  ErrorMessage,
  Input,
  LoadingSpinner,
} from '../../components/common';
import { PageHeader } from '../../components/layout';

export default function AdminBrandsPage() {
  const [brands, setBrands] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [name, setName] = useState('');
  const [saving, setSaving] = useState(false);

  const loadBrands = async () => {
    setLoading(true);
    try {
      const data = await brandApi.getBrands();
      setBrands(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message || 'Failed to load brands.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadBrands();
  }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    setSaving(true);
    setError('');
    try {
      await adminApi.createBrand({ name: name.trim(), is_active: true });
      setName('');
      await loadBrands();
    } catch (err) {
      setError(err.message || 'Failed to create brand.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <PageHeader
        title="Brand Management"
        subtitle="Create and manage electric vehicle manufacturers."
      />

      {error && <ErrorMessage message={error} className="mb-6" />}

      <Card className="mb-6">
        <form onSubmit={handleCreate} className="flex flex-wrap items-end gap-3">
          <div className="w-full max-w-xs">
            <Input
              label="New EV Brand Name"
              placeholder="e.g. Rivian"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />
          </div>
          <Button type="submit" variant="primary" loading={saving}>
            <Plus className="h-4 w-4" aria-hidden="true" />
            Add Brand
          </Button>
        </form>
      </Card>

      {loading ? (
        <LoadingSpinner label="Loading brands..." />
      ) : (
        <Card padding="p-0" className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-[#E2E8F0] bg-slate-50 text-xs uppercase text-[#64748B]">
              <tr>
                <th className="px-4 py-3">Name</th>
                <th className="px-4 py-3">Slug</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2E8F0]">
              {brands.map((b) => (
                <tr key={b.id}>
                  <td className="px-4 py-3 font-medium text-[#0F172A]">
                    {b.name}
                  </td>
                  <td className="px-4 py-3 text-[#64748B]">{b.slug}</td>
                  <td className="px-4 py-3">
                    <Badge variant={b.is_active ? 'success' : 'neutral'}>
                      {b.is_active ? 'Active' : 'Inactive'}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={async () => {
                        try {
                          await adminApi.deleteBrand(b.id);
                          await loadBrands();
                        } catch (err) {
                          setError(err.message);
                        }
                      }}
                    >
                      <Trash2 className="h-4 w-4 text-[#DC2626]" />
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </div>
  );
}
