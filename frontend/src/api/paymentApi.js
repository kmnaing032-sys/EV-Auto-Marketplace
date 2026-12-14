import axiosClient from './axiosClient';

export const paymentApi = {
  initiatePayment: async ({
    order_id,
    payment_method = 'CARD',
    provider = 'sandbox',
  }) => {
    const { data } = await axiosClient.post('/payments/initiate', {
      order_id,
      payment_method,
      provider,
    });
    return data;
  },
  getMyPayments: async () => {
    const { data } = await axiosClient.get('/payments/my');
    return data;
  },
};
