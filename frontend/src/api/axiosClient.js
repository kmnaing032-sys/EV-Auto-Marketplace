import axios from 'axios';
import { tokenStorage } from '../utils/tokenStorage';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1';

export { tokenStorage };

const axiosClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
});

axiosClient.interceptors.request.use(
  (config) => {
    const token = tokenStorage.getAccessToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

axiosClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const apiError = error.response?.data?.error;
    const normalizedError = {
      status: error.response?.status || 0,
      code: apiError?.code || 'NETWORK_ERROR',
      message:
        apiError?.message ||
        error.message ||
        'An unexpected network error occurred.',
      details: apiError?.details || null,
    };
    return Promise.reject(normalizedError);
  }
);

export default axiosClient;
