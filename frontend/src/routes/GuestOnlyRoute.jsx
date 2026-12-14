import { Navigate, Outlet } from 'react-router-dom';
import { LoadingSpinner } from '../components/common';
import { useAuth } from '../context/AuthContext';

export default function GuestOnlyRoute() {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="flex min-h-[50vh] items-center justify-center">
        <LoadingSpinner label="Loading..." />
      </div>
    );
  }

  if (user) {
    if (user.role === 'ADMIN') {
      return <Navigate to="/admin/dashboard" replace />;
    }
    return <Navigate to="/vehicles" replace />;
  }

  return <Outlet />;
}
