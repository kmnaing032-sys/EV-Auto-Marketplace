import { Car, DollarSign, Package, Users } from 'lucide-react';
import { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { adminApi } from '../../api/adminApi';
import { Card, ErrorMessage, LoadingSpinner } from '../../components/common';
import { PageHeader } from '../../components/layout';
import { formatPrice } from '../../utils/formatters';

export default function AdminDashboardPage() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    adminApi
      .getDashboard()
      .then((data) => setSummary(data))
      .catch((err) => setError(err.message || 'Failed to load dashboard.'))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <LoadingSpinner label="Loading dashboard metrics..." />;
  if (error) return <ErrorMessage message={error} />;
  if (!summary) return null;

  const kpis = [
    {
      label: 'Total Revenue',
      value: formatPrice(summary.total_revenue),
      icon: DollarSign,
      color: 'text-[#16A34A] bg-green-50',
    },
    {
      label: 'Total Vehicles',
      value: summary.total_vehicles,
      icon: Car,
      color: 'text-[#2563EB] bg-blue-50',
    },
    {
      label: 'Total Orders',
      value: summary.total_orders,
      icon: Package,
      color: 'text-[#06B6D4] bg-cyan-50',
    },
    {
      label: 'Total Users',
      value: summary.total_users,
      icon: Users,
      color: 'text-[#0F172A] bg-slate-100',
    },
  ];

  const chartData = [
    { name: 'Available', count: summary.available_vehicles },
    { name: 'Reserved', count: summary.reserved_vehicles },
    { name: 'Sold', count: summary.sold_vehicles },
  ];

  return (
    <div>
      <PageHeader
        title="Admin Dashboard"
        subtitle="Real-time EV dealership inventory, orders, and revenue overview."
      />

      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 xl:grid-cols-4">
        {kpis.map((kpi) => {
          const Icon = kpi.icon;
          return (
            <Card key={kpi.label}>
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-[#64748B]">{kpi.label}</p>
                  <p className="mt-1 text-2xl font-bold text-[#0F172A]">
                    {kpi.value}
                  </p>
                </div>
                <div className={`rounded-lg p-3 ${kpi.color}`}>
                  <Icon className="h-5 w-5" aria-hidden="true" />
                </div>
              </div>
            </Card>
          );
        })}
      </div>

      <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <h2 className="mb-4 text-lg font-semibold text-[#0F172A]">
            Vehicle Inventory Status
          </h2>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="name" stroke="#64748B" fontSize={12} />
                <YAxis allowDecimals={false} stroke="#64748B" fontSize={12} />
                <Tooltip />
                <Bar dataKey="count" fill="#2563EB" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card>
          <h2 className="mb-4 text-lg font-semibold text-[#0F172A]">
            Order &amp; Payment Summary
          </h2>
          <dl className="divide-y divide-[#E2E8F0] text-sm">
            <div className="flex justify-between py-3">
              <dt className="text-[#64748B]">Pending / Reserved Orders</dt>
              <dd className="font-semibold text-[#0F172A]">
                {summary.pending_orders}
              </dd>
            </div>
            <div className="flex justify-between py-3">
              <dt className="text-[#64748B]">Successful Payments</dt>
              <dd className="font-semibold text-[#16A34A]">
                {summary.successful_payments}
              </dd>
            </div>
            <div className="flex justify-between py-3">
              <dt className="text-[#64748B]">Available Vehicles</dt>
              <dd className="font-semibold text-[#0F172A]">
                {summary.available_vehicles}
              </dd>
            </div>
            <div className="flex justify-between py-3">
              <dt className="text-[#64748B]">Sold Vehicles</dt>
              <dd className="font-semibold text-[#0F172A]">
                {summary.sold_vehicles}
              </dd>
            </div>
          </dl>
        </Card>
      </div>
    </div>
  );
}
