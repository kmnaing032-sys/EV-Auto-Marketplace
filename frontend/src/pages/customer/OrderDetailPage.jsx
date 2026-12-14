import { ArrowLeft, CreditCard, XCircle } from 'lucide-react';
import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { orderApi } from '../../api/orderApi';
import {
  Badge,
  Button,
  Card,
  ErrorMessage,
  LoadingSpinner,
} from '../../components/common';
import { Container, PageHeader } from '../../components/layout';
import { formatPrice } from '../../utils/formatters';

const CANCELLABLE = new Set(['PENDING', 'RESERVED', 'AWAITING_PAYMENT']);

export default function OrderDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [cancelling, setCancelling] = useState(false);

  useEffect(() => {
    orderApi
      .getMyOrderDetail(id)
      .then((data) => setOrder(data))
      .catch((err) => setError(err.message || 'Unable to load order details.'))
      .finally(() => setLoading(false));
  }, [id]);

  const handleCancel = async () => {
    setCancelling(true);
    setError('');
    try {
      const updated = await orderApi.cancelOrder(
        order.id,
        'Cancelled by customer'
      );
      setOrder(updated);
    } catch (err) {
      setError(err.message || 'Unable to cancel order.');
    } finally {
      setCancelling(false);
    }
  };

  if (loading) {
    return (
      <Container className="py-12">
        <LoadingSpinner label="Loading order details..." />
      </Container>
    );
  }

  if (error || !order) {
    return (
      <Container className="py-12">
        <ErrorMessage message={error || 'Order not found.'} />
        <div className="mt-6">
          <Link to="/account">
            <Button variant="outline">
              <ArrowLeft className="h-4 w-4" aria-hidden="true" />
              Back to Account
            </Button>
          </Link>
        </div>
      </Container>
    );
  }

  const canPay =
    order.status === 'RESERVED' || order.status === 'AWAITING_PAYMENT';
  const canCancel = CANCELLABLE.has(order.status);

  return (
    <Container className="py-10">
      <PageHeader
        title={`Order ${order.order_number}`}
        subtitle={`Placed on ${new Date(order.created_at).toLocaleString()}`}
        actions={
          <div className="flex items-center gap-3">
            {canPay && (
              <Button
                variant="primary"
                size="sm"
                onClick={() =>
                  navigate('/payment', {
                    state: { orderId: order.id, order },
                  })
                }
              >
                <CreditCard className="h-4 w-4" aria-hidden="true" />
                Complete Payment
              </Button>
            )}
            {canCancel && (
              <Button
                variant="danger"
                size="sm"
                loading={cancelling}
                onClick={handleCancel}
              >
                <XCircle className="h-4 w-4" aria-hidden="true" />
                Cancel Order
              </Button>
            )}
          </div>
        }
      />

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        <div className="space-y-6 lg:col-span-8">
          <Card>
            <h2 className="text-lg font-semibold text-[#0F172A]">
              Purchased Vehicles (Snapshot)
            </h2>
            <div className="mt-4 divide-y divide-[#E2E8F0]">
              {order.items?.map((item) => (
                <div
                  key={item.id}
                  className="flex flex-col gap-2 py-4 sm:flex-row sm:items-center sm:justify-between"
                >
                  <div>
                    <p className="font-semibold text-[#0F172A]">
                      {item.manufacturing_year} {item.brand_name}{' '}
                      {item.model_name}
                    </p>
                    <p className="text-xs text-[#64748B]">
                      Color: {item.color} &middot; Qty: {item.quantity} &middot;
                      Unit: {formatPrice(item.unit_price)}
                    </p>
                  </div>
                  <p className="font-semibold text-[#0F172A]">
                    {formatPrice(item.subtotal)}
                  </p>
                </div>
              ))}
            </div>
          </Card>

          <Card>
            <h2 className="text-lg font-semibold text-[#0F172A]">
              Status History
            </h2>
            <div className="mt-4 space-y-3">
              {order.status_history?.map((h) => (
                <div
                  key={h.id}
                  className="flex items-center justify-between text-sm"
                >
                  <div>
                    <Badge variant="neutral">{h.to_status}</Badge>
                    {h.reason && (
                      <span className="ml-2 text-[#64748B]">{h.reason}</span>
                    )}
                  </div>
                  <span className="text-xs text-[#64748B]">
                    {new Date(h.created_at).toLocaleString()}
                  </span>
                </div>
              ))}
            </div>
          </Card>
        </div>

        <div className="lg:col-span-4">
          <Card>
            <h2 className="text-lg font-semibold text-[#0F172A]">
              Order Summary
            </h2>
            <dl className="mt-4 space-y-3 text-sm">
              <div className="flex justify-between">
                <dt className="text-[#64748B]">Status</dt>
                <dd>
                  <Badge variant="primary">{order.status}</Badge>
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-[#64748B]">Total</dt>
                <dd className="font-bold text-[#0F172A]">
                  {formatPrice(order.total_amount)}
                </dd>
              </div>
              <div className="border-t border-[#E2E8F0] pt-3">
                <dt className="text-[#64748B]">Delivery Address</dt>
                <dd className="mt-1 font-medium text-[#0F172A]">
                  {order.shipping_address}
                </dd>
              </div>
              <div>
                <dt className="text-[#64748B]">Contact Phone</dt>
                <dd className="mt-1 font-medium text-[#0F172A]">
                  {order.contact_phone}
                </dd>
              </div>
            </dl>
          </Card>
        </div>
      </div>
    </Container>
  );
}
