import axiosClient from './axiosClient';

export const catalogApi = {
  browseCars: async (params = {}) => {
    const { data } = await axiosClient.get('/catalog/cars', { params });
    return data;
  },
  getFeaturedCars: async (limit = 6) => {
    const { data } = await axiosClient.get('/catalog/cars/featured', {
      params: { limit },
    });
    return data;
  },
  getLatestCars: async (limit = 6) => {
    const { data } = await axiosClient.get('/catalog/cars/latest', {
      params: { limit },
    });
    return data;
  },
  getCarDetail: async (carIdOrSlug) => {
    const { data } = await axiosClient.get(`/catalog/cars/${carIdOrSlug}`);
    return data;
  },
  getCarImages: async (carId) => {
    const { data } = await axiosClient.get(`/cars/${carId}/images`);
    return data;
  },
};
