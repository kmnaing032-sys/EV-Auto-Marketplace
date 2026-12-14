import { zodResolver } from '@hookform/resolvers/zod';
import { ShieldCheck } from 'lucide-react';
import { useEffect, useState } from 'react';
import { useForm } from 'react-hook-form';
import { Link, useNavigate } from 'react-router-dom';
import { z } from 'zod';
import { cartApi } from '../../api/cartApi';
import { orderApi } from '../../api/orderApi';
import {
  Button,
  Card,
  EmptyState,
  ErrorMessage,
  Input,
  LoadingSpinner,
} from '../../components/common';
import { Container, PageHeader } from '../../components/layout';
import { useAuth } from '../../context/AuthContext';
import { formatPrice } from '../../utils/formatters';

const checkoutSchema = z.object({
  shipping_address: z
    .string()
    .trim()
    .min(5, 'Please enter a complete delivery address'),
  contact_phone: z
    .string()
    .trim()
    .min(7, 'Please enter a valid contact phone number'),
  notes: z.string().max(1000).optional(),
});

export default function CheckoutPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [cart, setCart] = useState(null);
  const [loading, setLoading] = useState(true);
  const [serverError, setServerError] = useState('');

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(checkoutSchema),
    defaultValues: {
      shipping_address: '',
      contact_phone: user?.phone || '',
      notes: '',
    },
  });

  useEffect(() => {
    cartApi
      .getCart()
      .then((data) => setCart(data))
      .catch((err) => setServerError(err.message || 'Unable to load cart.'))
      .finally(() => setLoading(false));
  }, []);

  const onSubmit = async (values) => {
    setServerError('');
    try {
      const order = await orderApi.checkout({
        shipping_address: values.shipping_address,
        contact_phone: values.contact_phone,
        notes: values.notes || null,
      });
      navigate('/payment', { state: { orderId: order.id, order }, replace: true });
    } catch (err) {
      setServerError(err.message || 'Checkout failed. Please try again.');
    }
  };

  if (loading) {
    return (
      <Container className="py-12">
        <LoadingSpinner label="Preparing checkout..." />
      </Container>
    );
  }

  if (!cart || cart.items.length === 0) {
    return (
      <Container className="py-12">
        <EmptyState
          title="Your cart is empty"
          description="Add an electric vehicle to your cart before checking out."
          action={
            <Link to="/vehicles">
              <Button variant="primary">Browse Electric Vehicles</Button>
            </Link>
          }
        />
      </Container>
    );
  }

  return (
    <Container className="py-10">
      <PageHeader
        title="Checkout"
        subtitle="Confirm your delivery details to reserve your electric vehicle."
      />

      {serverError && <ErrorMessage message={serverError} className="mb-6" />}

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        <div className="lg:col-span-7">
          <Card>
            <h2 className="text-lg font-semibold text-[#0F172A]">
              Delivery &amp; Contact Information
            </h2>
            <form onSubmit={handleSubmit(onSubmit)} className="mt-5 space-y-4">
              <Input
                label="Delivery / Shipping Address"
                placeholder="Street, City, State, Country"
                error={errors.shipping_address?.message}
                {...register('shipping_address')}
              />
              <Input
                label="Contact Phone"
                type="tel"
                placeholder="+1 555 123 4567"
                error={errors.contact_phone?.message}
                {...register('contact_phone')}
              />
              <div>
                <label
                  htmlFor="notes"
                  className="mb-1.5 block text-sm font-medium text-[#1E293B]"
                >
                  Order Notes (Optional)
                </label>
                <textarea
                  id="notes"
                  rows={3}
                  className="w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-[#1E293B] focus:outline-none focus:ring-2 focus:ring-[#2563EB]"
                  placeholder="Preferred delivery window or instructions..."
                  {...register('notes')}
                />
              </div>

              <Button
                type="submit"
                variant="primary"
                size="lg"
                loading={isSubmitting}
                className="w-full"
              >
                <ShieldCheck className="h-4 w-4" aria-hidden="true" />
                Confirm Order &amp; Reserve Vehicle
              </Button>
            </form>
          </Card>
        </div>

        <div className="lg:col-span-5">
          <Card className="sticky top-24">
            <h2 className="text-lg font-semibold text-[#0F172A]">
              Order Summary
            </h2>
            <div className="mt-4 divide-y divide-[#E2E8F0]">
              {cart.items.map((item) => (
                <div
                  key={item.id}
                  className="flex items-center justify-between py-3 text-sm"
                >
                  <div>
                    <p className="font-medium text-[#0F172A]">
                      {item.model_name}
                    </p>
                    <p className="text-xs text-[#64748B]">
                      Qty: {item.quantity}
                    </p>
                  </div>
                  <span className="font-semibold text-[#0F172A]">
                    {formatPrice(item.subtotal)}
                  </span>
                </div>
              ))}
            </div>
            <div className="mt-4 flex items-center justify-between border-t border-[#E2E8F0] pt-4 text-base font-bold text-[#0F172A]">
              <span>Total</span>
              <span>{formatPrice(cart.total_amount)}</span>
            </div>
          </Card>
        </div>
      </div>
    </Container>
  );
}
