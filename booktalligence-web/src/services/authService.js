import apiClient from './apiClient';

export const authService = {
  register: (username, email, password) => {
    return apiClient.post('/auth/register/', {
      username,
      email,
      password,
    });
  },

  login: (username, password) => {
    return apiClient.post('/auth/login/', {
      username,
      password,
    });
  },

  getCurrentUser: () => {
    return apiClient.get('/auth/me/');
  },

  logout: () => {
    return apiClient.post('/auth/logout/');
  },

  setTokens: (accessToken, refreshToken) => {
    localStorage.setItem('access_token', accessToken);
    localStorage.setItem('refresh_token', refreshToken);
  },

  getAccessToken: () => {
    return localStorage.getItem('access_token');
  },

  clearTokens: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  },

  isAuthenticated: () => {
    return !!localStorage.getItem('access_token');
  },
};
