import axiosClient from './axiosClient';

export const orderApi = {
  checkout: async (payload) => {
    const { data } = await axiosClient.post('/orders/checkout', payload);
    return data;
  },
  getMyOrders: async () => {
    const { data } = await axiosClient.get('/orders');
    return data;
  },
  getMyOrderDetail: async (orderId) => {
    const { data } = await axiosClient.get(`/orders/${orderId}`);
    return data;
  },
  cancelOrder: async (orderId, reason) => {
    const { data } = await axiosClient.post(`/orders/${orderId}/cancel`, {
      reason,
    });
    return data;
  },
};
