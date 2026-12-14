import { KeyRound } from 'lucide-react';
import { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { authApi } from '../../api/authApi';
import { Button, Card, ErrorMessage, Input } from '../../components/common';
import { Container } from '../../components/layout';

export default function ResetPasswordPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [token, setToken] = useState(searchParams.get('token') || '');
  const [newPassword, setNewPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await authApi.resetPassword({ token: token.trim(), new_password: newPassword });
      navigate('/login', { replace: true });
    } catch (err) {
      setError(err.message || 'Unable to reset password.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Container className="py-14">
      <div className="mx-auto max-w-md">
        <Card>
          <h1 className="text-2xl font-bold text-[#0F172A]">Reset Password</h1>
          <p className="mt-1 text-sm text-[#64748B]">
            Enter your reset token and choose a new password.
          </p>

          {error && <ErrorMessage message={error} className="mt-4" />}

          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            <Input
              label="Reset Token"
              value={token}
              onChange={(e) => setToken(e.target.value)}
              required
            />
            <Input
              label="New Password"
              type="password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              required
            />
            <Button
              type="submit"
              variant="primary"
              loading={submitting}
              className="w-full"
            >
              <KeyRound className="h-4 w-4" aria-hidden="true" />
              Reset Password
            </Button>
          </form>

          <p className="mt-4 text-center text-sm text-[#64748B]">
            <Link to="/login" className="text-[#2563EB] hover:underline">
              Back to Login
            </Link>
          </p>
        </Card>
      </div>
    </Container>
  );
}
