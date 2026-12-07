import api from './api';

export const authService = {
  async login(email, password) {
    const { data } = await api.post('/auth/login', { email, password });
    return data;
  },
  async register(fullName, email, password, role = 'sales_rep') {
    const { data } = await api.post('/auth/register', {
      full_name: fullName,
      email,
      password,
      role,
    });
    return data;
  },
  async getMe() {
    const { data } = await api.get('/auth/me');
    return data;
  },
};
