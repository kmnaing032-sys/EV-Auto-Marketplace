import {
  CheckCircle2,
  CreditCard,
  ExternalLink,
  RefreshCw,
} from 'lucide-react';
import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { orderApi } from '../../api/orderApi';
import { paymentApi } from '../../api/paymentApi';
import {
  Badge,
  Button,
  Card,
  EmptyState,
  ErrorMessage,
  Select,
} from '../../components/common';
import { Container, PageHeader } from '../../components/layout';
import { formatPrice } from '../../utils/formatters';

export default function PaymentPage() {
  const location = useLocation();
  const initialOrder = location.state?.order || null;
  const orderId = location.state?.orderId || initialOrder?.id || null;

  const [order, setOrder] = useState(initialOrder);
  const [paymentMethod, setPaymentMethod] = useState('CARD');
  const [session, setSession] = useState(null);
  const [initiating, setInitiating] = useState(false);
  const [checking, setChecking] = useState(false);
  const [error, setError] = useState('');

  if (!orderId) {
    return (
      <Container className="py-12">
        <EmptyState
          icon={CreditCard}
          title="No active order selected"
          description="Select an order from your account to complete payment."
          action={
            <Link to="/account">
              <Button variant="primary">Go to My Account</Button>
            </Link>
          }
        />
      </Container>
    );
  }

  const handleInitiate = async () => {
    setError('');
    setInitiating(true);
    try {
      const res = await paymentApi.initiatePayment({
        order_id: orderId,
        payment_method: paymentMethod,
        provider: 'sandbox',
      });
      setSession(res);
    } catch (err) {
      setError(err.message || 'Unable to initiate payment.');
    } finally {
      setInitiating(false);
    }
  };

  const handleCheckStatus = async () => {
    setError('');
    setChecking(true);
    try {
      const updatedOrder = await orderApi.getMyOrderDetail(orderId);
      setOrder(updatedOrder);
    } catch (err) {
      setError(err.message || 'Unable to verify order status.');
    } finally {
      setChecking(false);
    }
  };

  const isPaid = order?.status === 'PAID' || order?.status === 'COMPLETED';

  return (
    <Container className="py-10">
      <PageHeader
        title="Online Payment"
        subtitle="Complete your payment securely. Order status is verified server-side."
      />

      {error && <ErrorMessage message={error} className="mb-6" />}

      <div className="mx-auto max-w-2xl space-y-6">
        <Card>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs uppercase tracking-wider text-[#64748B]">
                Order Reference
              </p>
              <p className="mt-1 text-lg font-bold text-[#0F172A]">
                {order?.order_number || orderId}
              </p>
            </div>
            <Badge variant={isPaid ? 'success' : 'warning'}>
              {order?.status || 'RESERVED'}
            </Badge>
          </div>

          {order?.total_amount && (
            <p className="mt-4 text-2xl font-bold text-[#0F172A]">
              {formatPrice(order.total_amount)}
            </p>
          )}
        </Card>

        {isPaid ? (
          <Card>
            <div className="flex items-center gap-3 text-[#16A34A]">
              <CheckCircle2 className="h-6 w-6 shrink-0" aria-hidden="true" />
              <div>
                <h2 className="text-lg font-semibold">Payment Verified</h2>
                <p className="text-sm text-[#64748B]">
                  Your payment has been confirmed by the server.
                </p>
              </div>
            </div>
            <div className="mt-6">
              <Link to={`/account/orders/${orderId}`}>
                <Button variant="primary">View Order Details</Button>
              </Link>
            </div>
          </Card>
        ) : !session ? (
          <Card>
            <h2 className="text-lg font-semibold text-[#0F172A]">
              Select Payment Method
            </h2>
            <div className="mt-4 space-y-4">
              <Select
                label="Payment Method"
                value={paymentMethod}
                onChange={(e) => setPaymentMethod(e.target.value)}
                options={[
                  { value: 'CARD', label: 'Credit / Debit Card' },
                  { value: 'BANK_TRANSFER', label: 'Bank Transfer' },
                ]}
              />
              <Button
                variant="primary"
                size="lg"
                loading={initiating}
                onClick={handleInitiate}
                className="w-full"
              >
                <CreditCard className="h-4 w-4" aria-hidden="true" />
                Initiate Payment
              </Button>
            </div>
          </Card>
        ) : (
          <Card>
            <h2 className="text-lg font-semibold text-[#0F172A]">
              Checkout Session Ready
            </h2>
            <p className="mt-1 text-sm text-[#64748B]">
              Transaction ID: <span className="font-mono">{session.transaction_id}</span>
            </p>
            <div className="mt-4 flex flex-wrap gap-3">
              <a
                href={session.checkout_url}
                target="_blank"
                rel="noopener noreferrer"
              >
                <Button variant="primary">
                  Open Provider Checkout
                  <ExternalLink className="h-4 w-4" aria-hidden="true" />
                </Button>
              </a>
              <Button
                variant="outline"
                loading={checking}
                onClick={handleCheckStatus}
              >
                <RefreshCw className="h-4 w-4" aria-hidden="true" />
                Verify Payment Status
              </Button>
            </div>
          </Card>
        )}
      </div>
    </Container>
  );
}
