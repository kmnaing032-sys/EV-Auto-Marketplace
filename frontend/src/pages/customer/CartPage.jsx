import { ArrowRight, Minus, Plus, ShoppingCart, Trash2 } from 'lucide-react';
import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { cartApi } from '../../api/cartApi';
import {
  Button,
  Card,
  EmptyState,
  ErrorMessage,
  LoadingSpinner,
} from '../../components/common';
import { Container, PageHeader } from '../../components/layout';
import { formatPrice } from '../../utils/formatters';

export default function CartPage() {
  const navigate = useNavigate();
  const [cart, setCart] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [updatingId, setUpdatingId] = useState(null);

  const loadCart = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await cartApi.getCart();
      setCart(data);
    } catch (err) {
      setError(err.message || 'Failed to load shopping cart.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCart();
  }, []);

  const handleQuantityChange = async (carId, newQty) => {
    if (newQty < 1) return;
    setUpdatingId(carId);
    setError('');
    try {
      const updated = await cartApi.updateCartItem(carId, newQty);
      setCart(updated);
    } catch (err) {
      setError(err.message || 'Unable to update quantity.');
    } finally {
      setUpdatingId(null);
    }
  };

  const handleRemove = async (carId) => {
    setUpdatingId(carId);
    setError('');
    try {
      const updated = await cartApi.removeCartItem(carId);
      setCart(updated);
    } catch (err) {
      setError(err.message || 'Unable to remove item.');
    } finally {
      setUpdatingId(null);
    }
  };

  const handleClear = async () => {
    setError('');
    try {
      await cartApi.clearCart();
      setCart((prev) =>
        prev ? { ...prev, items: [], total_items: 0, total_amount: '0.00' } : null
      );
    } catch (err) {
      setError(err.message || 'Unable to clear cart.');
    }
  };

  return (
    <Container className="py-10">
      <PageHeader
        title="Shopping Cart"
        subtitle="Review your selected electric vehicles before checkout."
        actions={
          cart?.items?.length > 0 && (
            <Button variant="outline" size="sm" onClick={handleClear}>
              Clear Cart
            </Button>
          )
        }
      />

      {error && <ErrorMessage message={error} className="mb-6" />}

      {loading ? (
        <LoadingSpinner label="Loading your cart..." />
      ) : !cart || cart.items.length === 0 ? (
        <EmptyState
          icon={ShoppingCart}
          title="Your shopping cart is empty"
          description="Explore our electric vehicles and add one to your cart."
          action={
            <Link to="/vehicles">
              <Button variant="primary">Browse Electric Vehicles</Button>
            </Link>
          }
        />
      ) : (
        <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
          <div className="space-y-4 lg:col-span-8">
            {cart.items.map((item) => (
              <Card
                key={item.id}
                className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between"
              >
                <div>
                  <Link
                    to={`/vehicles/${item.slug || item.car_id}`}
                    className="text-lg font-semibold text-[#0F172A] hover:text-[#2563EB]"
                  >
                    {item.model_name}
                  </Link>
                  <p className="mt-1 text-sm text-[#64748B]">
                    Unit Price: {formatPrice(item.unit_price)}
                  </p>
                </div>

                <div className="flex items-center gap-4">
                  <div className="flex items-center rounded-lg border border-[#E2E8F0]">
                    <button
                      type="button"
                      disabled={item.quantity <= 1 || updatingId === item.car_id}
                      onClick={() =>
                        handleQuantityChange(item.car_id, item.quantity - 1)
                      }
                      aria-label="Decrease quantity"
                      className="p-2 text-[#1E293B] hover:bg-slate-100 disabled:opacity-40"
                    >
                      <Minus className="h-4 w-4" aria-hidden="true" />
                    </button>
                    <span className="px-3 text-sm font-medium">
                      {item.quantity}
                    </span>
                    <button
                      type="button"
                      disabled={updatingId === item.car_id}
                      onClick={() =>
                        handleQuantityChange(item.car_id, item.quantity + 1)
                      }
                      aria-label="Increase quantity"
                      className="p-2 text-[#1E293B] hover:bg-slate-100 disabled:opacity-40"
                    >
                      <Plus className="h-4 w-4" aria-hidden="true" />
                    </button>
                  </div>

                  <p className="w-28 text-right font-semibold text-[#0F172A]">
                    {formatPrice(item.subtotal)}
                  </p>

                  <button
                    type="button"
                    disabled={updatingId === item.car_id}
                    onClick={() => handleRemove(item.car_id)}
                    aria-label="Remove from cart"
                    className="rounded-lg p-2 text-[#DC2626] hover:bg-red-50 disabled:opacity-40"
                  >
                    <Trash2 className="h-4 w-4" aria-hidden="true" />
                  </button>
                </div>
              </Card>
            ))}
          </div>

          <div className="lg:col-span-4">
            <Card className="sticky top-24">
              <h2 className="text-lg font-semibold text-[#0F172A]">
                Order Summary
              </h2>
              <div className="mt-4 space-y-2 border-b border-[#E2E8F0] pb-4 text-sm">
                <div className="flex justify-between text-[#64748B]">
                  <span>Total Vehicles</span>
                  <span>{cart.total_items}</span>
                </div>
                <div className="flex justify-between text-base font-bold text-[#0F172A]">
                  <span>Total</span>
                  <span>{formatPrice(cart.total_amount)}</span>
                </div>
              </div>
              <Button
                variant="primary"
                size="lg"
                className="mt-6 w-full"
                onClick={() => navigate('/checkout')}
              >
                Proceed to Checkout
                <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Button>
            </Card>
          </div>
        </div>
      )}
    </Container>
  );
}
