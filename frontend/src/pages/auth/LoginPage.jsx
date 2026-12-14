import { zodResolver } from '@hookform/resolvers/zod';
import { Eye, EyeOff, LogIn } from 'lucide-react';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { z } from 'zod';
import { cartApi } from '../../api/cartApi';
import { Button, Card, ErrorMessage, Input } from '../../components/common';
import { Container } from '../../components/layout';
import { useAuth } from '../../context/AuthContext';

const loginSchema = z.object({
  email: z.string().email('Please enter a valid email address'),
  password: z.string().min(1, 'Password is required'),
});

export default function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login } = useAuth();

  const [showPassword, setShowPassword] = useState(false);
  const [serverError, setServerError] = useState('');

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: '', password: '' },
  });

  const onSubmit = async (values) => {
    setServerError('');
    try {
      const loggedInUser = await login(values);
      const state = location.state || {};

      if (
        loggedInUser?.role === 'CUSTOMER' &&
        state.carId &&
        (state.action === 'add_to_cart' || state.action === 'buy_now')
      ) {
        try {
          await cartApi.addToCart(state.carId, 1);
          if (state.action === 'buy_now') {
            navigate('/cart', { replace: true });
            return;
          }
        } catch {
          // Fall through to intended vehicle page if cart add fails
        }
      }

      if (state.from) {
        navigate(state.from, { replace: true });
      } else if (loggedInUser?.role === 'ADMIN') {
        navigate('/admin/dashboard', { replace: true });
      } else {
        navigate('/vehicles', { replace: true });
      }
    } catch (err) {
      setServerError(err.message || 'Invalid email or password.');
    }
  };

  return (
    <Container className="py-14">
      <div className="mx-auto max-w-md">
        <Card>
          <div className="mb-6 text-center">
            <h1 className="text-2xl font-bold text-[#0F172A]">Welcome Back</h1>
            <p className="mt-1 text-sm text-[#64748B]">
              Sign in to your EV Auto Marketplace account
            </p>
          </div>

          {serverError && (
            <ErrorMessage message={serverError} className="mb-4" />
          )}

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <Input
              label="Email Address"
              type="email"
              autoComplete="email"
              placeholder="you@example.com"
              error={errors.email?.message}
              {...register('email')}
            />

            <div className="relative">
              <Input
                label="Password"
                type={showPassword ? 'text' : 'password'}
                autoComplete="current-password"
                placeholder="Enter your password"
                error={errors.password?.message}
                {...register('password')}
              />
              <button
                type="button"
                onClick={() => setShowPassword((prev) => !prev)}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
                className="absolute right-3 top-9 text-[#64748B] hover:text-[#0F172A]"
              >
                {showPassword ? (
                  <EyeOff className="h-4 w-4" aria-hidden="true" />
                ) : (
                  <Eye className="h-4 w-4" aria-hidden="true" />
                )}
              </button>
            </div>

            <Button
              type="submit"
              variant="primary"
              size="lg"
              loading={isSubmitting}
              className="w-full"
            >
              <LogIn className="h-4 w-4" aria-hidden="true" />
              Sign In
            </Button>
          </form>

          <p className="mt-4 text-center text-sm text-[#64748B]">
            <Link
              to="/forgot-password"
              className="font-medium text-[#2563EB] hover:underline"
            >
              Forgot your password?
            </Link>
          </p>

          <p className="mt-3 text-center text-sm text-[#64748B]">
            Don&apos;t have an account?{' '}
            <Link
              to="/register"
              state={location.state}
              className="font-medium text-[#2563EB] hover:underline"
            >
              Create one
            </Link>
          </p>
        </Card>
      </div>
    </Container>
  );
}
