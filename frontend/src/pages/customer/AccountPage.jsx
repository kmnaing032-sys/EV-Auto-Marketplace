import {
  Bell,
  Heart,
  KeyRound,
  MapPin,
  Package,
  Trash2,
  User,
} from 'lucide-react';
import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { authApi } from '../../api/authApi';
import { customerApi } from '../../api/customerApi';
import { orderApi } from '../../api/orderApi';
import {
  Badge,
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

const TABS = [
  { id: 'profile', label: 'Profile', icon: User },
  { id: 'orders', label: 'My Orders', icon: Package },
  { id: 'favorites', label: 'Favorites', icon: Heart },
  { id: 'addresses', label: 'Addresses', icon: MapPin },
  { id: 'notifications', label: 'Notifications', icon: Bell },
  { id: 'security', label: 'Security', icon: KeyRound },
];

export default function AccountPage() {
  const { user, refreshUser } = useAuth();
  const [activeTab, setActiveTab] = useState('profile');

  // Profile state
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [phone, setPhone] = useState(user?.phone || '');
  const [profileMsg, setProfileMsg] = useState('');
  const [profileErr, setProfileErr] = useState('');
  const [profileSaving, setProfileSaving] = useState(false);

  // Password state
  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [pwdMsg, setPwdMsg] = useState('');
  const [pwdErr, setPwdErr] = useState('');
  const [pwdSaving, setPwdSaving] = useState(false);

  // Data tabs
  const [orders, setOrders] = useState([]);
  const [favorites, setFavorites] = useState([]);
  const [addresses, setAddresses] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [tabLoading, setTabLoading] = useState(false);

  useEffect(() => {
    setFullName(user?.full_name || '');
    setPhone(user?.phone || '');
  }, [user]);

  useEffect(() => {
    let active = true;
    async function loadTab() {
      if (activeTab === 'profile' || activeTab === 'security') return;
      setTabLoading(true);
      try {
        if (activeTab === 'orders') {
          const data = await orderApi.getMyOrders();
          if (active) setOrders(Array.isArray(data) ? data : []);
        } else if (activeTab === 'favorites') {
          const data = await customerApi.getFavorites();
          if (active) setFavorites(Array.isArray(data) ? data : []);
        } else if (activeTab === 'addresses') {
          const data = await customerApi.getAddresses();
          if (active) setAddresses(Array.isArray(data) ? data : []);
        } else if (activeTab === 'notifications') {
          const data = await customerApi.getNotifications();
          if (active) setNotifications(Array.isArray(data) ? data : []);
        }
      } catch {
        // Handled silently or empty state
      } finally {
        if (active) setTabLoading(false);
      }
    }
    loadTab();
    return () => {
      active = false;
    };
  }, [activeTab]);

  const handleProfileSave = async (e) => {
    e.preventDefault();
    setProfileMsg('');
    setProfileErr('');
    setProfileSaving(true);
    try {
      await authApi.updateProfile({ full_name: fullName, phone });
      await refreshUser();
      setProfileMsg('Profile updated successfully.');
    } catch (err) {
      setProfileErr(err.message || 'Failed to update profile.');
    } finally {
      setProfileSaving(false);
    }
  };

  const handlePasswordChange = async (e) => {
    e.preventDefault();
    setPwdMsg('');
    setPwdErr('');
    setPwdSaving(true);
    try {
      await authApi.changePassword({
        current_password: currentPassword,
        new_password: newPassword,
      });
      setCurrentPassword('');
      setNewPassword('');
      setPwdMsg('Password changed successfully.');
    } catch (err) {
      setPwdErr(err.message || 'Failed to change password.');
    } finally {
      setPwdSaving(false);
    }
  };

  return (
    <Container className="py-10">
      <PageHeader
        title="My Account"
        subtitle={`Signed in as ${user?.email || ''}`}
      />

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-4">
        <aside>
          <Card padding="p-2">
            <nav aria-label="Account Sections" className="flex flex-col gap-1">
              {TABS.map((tab) => {
                const Icon = tab.icon;
                const isActive = activeTab === tab.id;
                return (
                  <button
                    key={tab.id}
                    type="button"
                    onClick={() => setActiveTab(tab.id)}
                    className={`flex items-center gap-3 rounded-lg px-3.5 py-2.5 text-sm font-medium transition-colors ${
                      isActive
                        ? 'bg-[#2563EB] text-white'
                        : 'text-[#1E293B] hover:bg-slate-100'
                    }`}
                  >
                    <Icon className="h-4 w-4" aria-hidden="true" />
                    {tab.label}
                  </button>
                );
              })}
            </nav>
          </Card>
        </aside>

        <div className="lg:col-span-3">
          {activeTab === 'profile' && (
            <Card>
              <h2 className="text-lg font-semibold text-[#0F172A]">
                Personal Information
              </h2>
              {profileErr && (
                <ErrorMessage message={profileErr} className="mt-4" />
              )}
              {profileMsg && (
                <p className="mt-4 rounded-lg bg-green-50 p-3 text-sm text-[#16A34A]">
                  {profileMsg}
                </p>
              )}
              <form onSubmit={handleProfileSave} className="mt-4 space-y-4">
                <Input
                  label="Full Name"
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  required
                />
                <Input
                  label="Email Address"
                  value={user?.email || ''}
                  disabled
                />
                <Input
                  label="Phone Number"
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  required
                />
                <Button type="submit" variant="primary" loading={profileSaving}>
                  Save Changes
                </Button>
              </form>
            </Card>
          )}

          {activeTab === 'orders' && (
            <Card>
              <h2 className="mb-4 text-lg font-semibold text-[#0F172A]">
                Order History
              </h2>
              {tabLoading ? (
                <LoadingSpinner label="Loading orders..." />
              ) : orders.length === 0 ? (
                <EmptyState
                  title="No orders yet"
                  description="Browse our electric vehicles to place your first order."
                  action={
                    <Link to="/vehicles">
                      <Button variant="primary">Browse Vehicles</Button>
                    </Link>
                  }
                />
              ) : (
                <div className="divide-y divide-[#E2E8F0]">
                  {orders.map((order) => (
                    <div
                      key={order.id}
                      className="flex flex-col gap-3 py-4 sm:flex-row sm:items-center sm:justify-between"
                    >
                      <div>
                        <p className="font-semibold text-[#0F172A]">
                          {order.order_number}
                        </p>
                        <p className="text-xs text-[#64748B]">
                          {new Date(order.created_at).toLocaleDateString()}
                        </p>
                      </div>
                      <div className="flex items-center gap-4">
                        <Badge variant="primary">{order.status}</Badge>
                        <span className="font-semibold text-[#0F172A]">
                          {formatPrice(order.total_amount)}
                        </span>
                        <Link to={`/account/orders/${order.id}`}>
                          <Button variant="outline" size="sm">
                            Details
                          </Button>
                        </Link>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </Card>
          )}

          {activeTab === 'favorites' && (
            <Card>
              <h2 className="mb-4 text-lg font-semibold text-[#0F172A]">
                Saved Favorites
              </h2>
              {tabLoading ? (
                <LoadingSpinner label="Loading favorites..." />
              ) : favorites.length === 0 ? (
                <EmptyState
                  title="No saved favorites"
                  description="Save electric vehicles you are interested in."
                />
              ) : (
                <div className="divide-y divide-[#E2E8F0]">
                  {favorites.map((fav) => (
                    <div
                      key={fav.id}
                      className="flex items-center justify-between py-3"
                    >
                      <Link
                        to={`/vehicles/${fav.car_id}`}
                        className="text-sm font-medium text-[#2563EB] hover:underline"
                      >
                        View Vehicle ({fav.car_id.slice(0, 8)})
                      </Link>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={async () => {
                          await customerApi.removeFavorite(fav.car_id);
                          setFavorites((prev) =>
                            prev.filter((f) => f.id !== fav.id)
                          );
                        }}
                      >
                        <Trash2 className="h-4 w-4 text-[#DC2626]" />
                      </Button>
                    </div>
                  ))}
                </div>
              )}
            </Card>
          )}

          {activeTab === 'addresses' && (
            <Card>
              <h2 className="mb-4 text-lg font-semibold text-[#0F172A]">
                Saved Addresses
              </h2>
              {tabLoading ? (
                <LoadingSpinner label="Loading addresses..." />
              ) : addresses.length === 0 ? (
                <EmptyState
                  title="No saved addresses"
                  description="Your saved delivery addresses will appear here."
                />
              ) : (
                <div className="space-y-3">
                  {addresses.map((addr) => (
                    <div
                      key={addr.id}
                      className="flex items-start justify-between rounded-lg border border-[#E2E8F0] p-4"
                    >
                      <div className="text-sm">
                        <p className="font-semibold text-[#0F172A]">
                          {addr.label} — {addr.recipient_name}
                        </p>
                        <p className="text-[#64748B]">
                          {addr.street_address}, {addr.city}, {addr.country}
                        </p>
                      </div>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={async () => {
                          await customerApi.deleteAddress(addr.id);
                          setAddresses((prev) =>
                            prev.filter((a) => a.id !== addr.id)
                          );
                        }}
                      >
                        <Trash2 className="h-4 w-4 text-[#DC2626]" />
                      </Button>
                    </div>
                  ))}
                </div>
              )}
            </Card>
          )}

          {activeTab === 'notifications' && (
            <Card>
              <h2 className="mb-4 text-lg font-semibold text-[#0F172A]">
                Notifications
              </h2>
              {tabLoading ? (
                <LoadingSpinner label="Loading notifications..." />
              ) : notifications.length === 0 ? (
                <EmptyState
                  title="No notifications"
                  description="Order and payment updates will appear here."
                />
              ) : (
                <div className="divide-y divide-[#E2E8F0]">
                  {notifications.map((n) => (
                    <div
                      key={n.id}
                      className="flex items-start justify-between gap-4 py-3"
                    >
                      <div>
                        <p className="text-sm font-semibold text-[#0F172A]">
                          {n.title}
                        </p>
                        <p className="text-sm text-[#64748B]">{n.message}</p>
                      </div>
                      {!n.is_read && (
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={async () => {
                            await customerApi.markNotificationRead(n.id);
                            setNotifications((prev) =>
                              prev.map((item) =>
                                item.id === n.id
                                  ? { ...item, is_read: true }
                                  : item
                              )
                            );
                          }}
                        >
                          Mark Read
                        </Button>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </Card>
          )}

          {activeTab === 'security' && (
            <Card>
              <h2 className="text-lg font-semibold text-[#0F172A]">
                Change Password
              </h2>
              {pwdErr && <ErrorMessage message={pwdErr} className="mt-4" />}
              {pwdMsg && (
                <p className="mt-4 rounded-lg bg-green-50 p-3 text-sm text-[#16A34A]">
                  {pwdMsg}
                </p>
              )}
              <form onSubmit={handlePasswordChange} className="mt-4 space-y-4">
                <Input
                  label="Current Password"
                  type="password"
                  value={currentPassword}
                  onChange={(e) => setCurrentPassword(e.target.value)}
                  required
                />
                <Input
                  label="New Password"
                  type="password"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  required
                />
                <Button type="submit" variant="primary" loading={pwdSaving}>
                  Update Password
                </Button>
              </form>
            </Card>
          )}
        </div>
      </div>
    </Container>
  );
}
