import { useEffect, useState } from 'react';
import { adminApi } from '../../api/adminApi';
import {
  Badge,
  Card,
  ErrorMessage,
  LoadingSpinner,
  Select,
} from '../../components/common';
import { PageHeader } from '../../components/layout';
import { formatPrice } from '../../utils/formatters';

const ORDER_STATUSES = [
  'PENDING',
  'RESERVED',
  'AWAITING_PAYMENT',
  'PAID',
  'PROCESSING',
  'CONFIRMED',
  'COMPLETED',
  'CANCELLED',
  'REFUNDED',
  'EXPIRED',
];

export default function AdminOrdersPage() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadOrders = async () => {
    setLoading(true);
    try {
      const data = await adminApi.getAllOrders();
      setOrders(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message || 'Failed to load orders.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadOrders();
  }, []);

  return (
    <div>
      <PageHeader
        title="Order Management"
        subtitle="Monitor customer orders and update order lifecycle statuses."
      />

      {error && <ErrorMessage message={error} className="mb-6" />}

      {loading ? (
        <LoadingSpinner label="Loading orders..." />
      ) : (
        <Card padding="p-0" className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-[#E2E8F0] bg-slate-50 text-xs uppercase text-[#64748B]">
              <tr>
                <th className="px-4 py-3">Order #</th>
                <th className="px-4 py-3">Total</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Update Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E2E8F0]">
              {orders.map((o) => (
                <tr key={o.id}>
                  <td className="px-4 py-3 font-medium text-[#0F172A]">
                    {o.order_number}
                  </td>
                  <td className="px-4 py-3 font-medium">
                    {formatPrice(o.total_amount)}
                  </td>
                  <td className="px-4 py-3">
                    <Badge variant="primary">{o.status}</Badge>
                  </td>
                  <td className="px-4 py-3">
                    <div className="w-48">
                      <Select
                        aria-label={`Update status for ${o.order_number}`}
                        value={o.status}
                        onChange={async (e) => {
                          setError('');
                          try {
                            await adminApi.updateOrderStatus(
                              o.id,
                              e.target.value,
                              'Updated by admin'
                            );
                            await loadOrders();
                          } catch (err) {
                            setError(err.message);
                          }
                        }}
                        options={ORDER_STATUSES.map((s) => ({
                          value: s,
                          label: s,
                        }))}
                      />
                    </div>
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
