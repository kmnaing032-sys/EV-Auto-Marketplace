import axiosClient from './axiosClient';

export const adminApi = {
  getDashboard: async () => {
    const { data } = await axiosClient.get('/admin/dashboard');
    return data;
  },
  getUsers: async (params = {}) => {
    const { data } = await axiosClient.get('/admin/users', { params });
    return data;
  },
  updateUserStatus: async (userId, isActive) => {
    const { data } = await axiosClient.patch(`/admin/users/${userId}/status`, {
      is_active: isActive,
    });
    return data;
  },
  getInventory: async () => {
    const { data } = await axiosClient.get('/admin/inventory');
    return data;
  },
  updateInventory: async (carId, stockQuantity) => {
    const { data } = await axiosClient.patch(`/admin/inventory/${carId}`, {
      stock_quantity: stockQuantity,
    });
    return data;
  },
  exportSalesCsv: async () => {
    const { data } = await axiosClient.get('/admin/reports/sales/csv', {
      responseType: 'blob',
    });
    return data;
  },
  getAuditLogs: async () => {
    const { data } = await axiosClient.get('/admin/audit-logs');
    return data;
  },
  getAllOrders: async (params = {}) => {
    const { data } = await axiosClient.get('/orders/admin/all', { params });
    return data;
  },
  updateOrderStatus: async (orderId, status, reason) => {
    const { data } = await axiosClient.patch(
      `/orders/admin/${orderId}/status`,
      { status, reason }
    );
    return data;
  },
  getAllCars: async (params = {}) => {
    const { data } = await axiosClient.get('/cars', { params });
    return data;
  },
  createCar: async (payload) => {
    const { data } = await axiosClient.post('/cars', payload);
    return data;
  },
  archiveCar: async (carId) => {
    const { data } = await axiosClient.post(`/cars/${carId}/archive`);
    return data;
  },
  deleteCar: async (carId) => {
    const { data } = await axiosClient.delete(`/cars/${carId}`);
    return data;
  },
  createBrand: async (payload) => {
    const { data } = await axiosClient.post('/brands', payload);
    return data;
  },
  deleteBrand: async (brandId) => {
    const { data } = await axiosClient.delete(`/brands/${brandId}`);
    return data;
  },
};

adminApi.updateCar = async (carId, payload) => {
  const { data } = await axiosClient.patch(`/cars/${carId}`, payload);
  return data;
};

adminApi.addCarImage = async (carId, payload) => {
  const { data } = await axiosClient.post(`/cars/${carId}/images`, payload);
  return data;
};

adminApi.setPrimaryCarImage = async (carId, imageId) => {
  const { data } = await axiosClient.patch(
    `/cars/${carId}/images/${imageId}/primary`
  );
  return data;
};

adminApi.updateCarImageOrder = async (carId, imageId, displayOrder) => {
  const { data } = await axiosClient.patch(
    `/cars/${carId}/images/${imageId}/order`,
    { display_order: displayOrder }
  );
  return data;
};

adminApi.deleteCarImage = async (carId, imageId) => {
  const { data } = await axiosClient.delete(`/cars/${carId}/images/${imageId}`);
  return data;
};

adminApi.uploadCarImage = async (carId, file) => {
  const formData = new FormData();
  formData.append('image', file);
  const { data } = await axiosClient.post(
    `/cars/${carId}/images/upload`,
    formData,
    {
      headers: { 'Content-Type': 'multipart/form-data' },
    }
  );
  return data;
};
