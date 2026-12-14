import axiosClient from './axiosClient';

export const authApi = {
  register: async ({ full_name, email, phone, password }) => {
    const { data } = await axiosClient.post('/auth/register', {
      full_name,
      email,
      phone,
      password,
    });
    return data;
  },
  login: async ({ email, password }) => {
    const { data } = await axiosClient.post('/auth/login', {
      email,
      password,
    });
    return data;
  },
  logout: async (refreshToken) => {
    const { data } = await axiosClient.post('/auth/logout', {
      refresh_token: refreshToken,
    });
    return data;
  },
  getMe: async () => {
    const { data } = await axiosClient.get('/auth/me');
    return data;
  },
};

authApi.updateProfile = async ({ full_name, phone }) => {
  const { data } = await axiosClient.patch('/auth/me', { full_name, phone });
  return data;
};

authApi.changePassword = async ({ current_password, new_password }) => {
  const { data } = await axiosClient.post('/auth/change-password', {
    current_password,
    new_password,
  });
  return data;
};

authApi.forgotPassword = async (email) => {
  const { data } = await axiosClient.post('/auth/forgot-password', { email });
  return data;
};

authApi.resetPassword = async ({ token, new_password }) => {
  const { data } = await axiosClient.post('/auth/reset-password', {
    token,
    new_password,
  });
  return data;
};
