import axiosClient from './axiosClient';

export const cartApi = {
  getCart: async () => {
    const { data } = await axiosClient.get('/cart');
    return data;
  },
  addToCart: async (carId, quantity = 1) => {
    const { data } = await axiosClient.post('/cart/items', {
      car_id: carId,
      quantity,
    });
    return data;
  },
  updateCartItem: async (carId, quantity) => {
    const { data } = await axiosClient.patch(`/cart/items/${carId}`, {
      quantity,
    });
    return data;
  },
  removeCartItem: async (carId) => {
    const { data } = await axiosClient.delete(`/cart/items/${carId}`);
    return data;
  },
  clearCart: async () => {
    const { data } = await axiosClient.delete('/cart');
    return data;
  },
};
