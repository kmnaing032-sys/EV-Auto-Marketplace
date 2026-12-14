import { CheckCircle2, Mail } from 'lucide-react';
import { useState } from 'react';
import { Link } from 'react-router-dom';
import { authApi } from '../../api/authApi';
import { Button, Card, ErrorMessage, Input } from '../../components/common';
import { Container } from '../../components/layout';

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [sent, setSent] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await authApi.forgotPassword(email.trim());
      setSent(true);
    } catch (err) {
      setError(err.message || 'Unable to process request.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Container className="py-14">
      <div className="mx-auto max-w-md">
        <Card>
          <h1 className="text-2xl font-bold text-[#0F172A]">Forgot Password</h1>
          <p className="mt-1 text-sm text-[#64748B]">
            Enter your email address to receive a password reset link.
          </p>

          {error && <ErrorMessage message={error} className="mt-4" />}

          {sent ? (
            <div className="mt-6 space-y-4">
              <div className="flex items-start gap-2 rounded-lg border border-green-200 bg-green-50 p-3 text-sm text-[#16A34A]">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
                <span>
                  If an account with that email exists, a password reset link has
                  been sent.
                </span>
              </div>
              <Link to="/login">
                <Button variant="outline" className="w-full">
                  Back to Login
                </Button>
              </Link>
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="mt-6 space-y-4">
              <Input
                label="Email Address"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
              <Button
                type="submit"
                variant="primary"
                loading={submitting}
                className="w-full"
              >
                <Mail className="h-4 w-4" aria-hidden="true" />
                Send Reset Link
              </Button>
            </form>
          )}
        </Card>
      </div>
    </Container>
  );
}
