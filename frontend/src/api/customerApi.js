import axiosClient from './axiosClient';

export const customerApi = {
  getAddresses: async () => {
    const { data } = await axiosClient.get('/customer/addresses');
    return data;
  },
  addAddress: async (payload) => {
    const { data } = await axiosClient.post('/customer/addresses', payload);
    return data;
  },
  deleteAddress: async (addressId) => {
    const { data } = await axiosClient.delete(`/customer/addresses/${addressId}`);
    return data;
  },
  getFavorites: async () => {
    const { data } = await axiosClient.get('/customer/favorites');
    return data;
  },
  addFavorite: async (carId) => {
    const { data } = await axiosClient.post(`/customer/favorites/${carId}`);
    return data;
  },
  removeFavorite: async (carId) => {
    const { data } = await axiosClient.delete(`/customer/favorites/${carId}`);
    return data;
  },
  getTestDrives: async () => {
    const { data } = await axiosClient.get('/customer/test-drives');
    return data;
  },
  bookTestDrive: async (payload) => {
    const { data } = await axiosClient.post('/customer/test-drives', payload);
    return data;
  },
  getNotifications: async () => {
    const { data } = await axiosClient.get('/customer/notifications');
    return data;
  },
  markNotificationRead: async (notificationId) => {
    const { data } = await axiosClient.patch(
      `/customer/notifications/${notificationId}/read`
    );
    return data;
  },
};
