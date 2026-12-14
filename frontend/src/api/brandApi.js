import axiosClient from './axiosClient';

export const brandApi = {
  getBrands: async () => {
    const { data } = await axiosClient.get('/brands');
    return data;
  },
  getBrandById: async (brandId) => {
    const { data } = await axiosClient.get(`/brands/${brandId}`);
    return data;
  },
};
