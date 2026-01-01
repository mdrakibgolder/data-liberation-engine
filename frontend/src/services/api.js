import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle response errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authService = {
  login: async (email, password) => {
    const response = await api.post('/api/auth/login', { email, password });
    if (response.data.access_token) {
      localStorage.setItem('token', response.data.access_token);
    }
    return response.data;
  },
  
  register: async (email, password, full_name) => {
    const response = await api.post('/api/auth/register', { email, password, full_name });
    return response.data;
  },
  
  getCurrentUser: async () => {
    const response = await api.get('/api/auth/me');
    return response.data;
  },
  
  logout: () => {
    localStorage.removeItem('token');
  },
};

export const platformService = {
  getAvailablePlatforms: async () => {
    const response = await api.get('/api/platforms');
    return response.data;
  },
  
  getConnections: async () => {
    const response = await api.get('/api/connections');
    return response.data;
  },
  
  getAuthUrl: async (platform) => {
    const response = await api.get(`/api/auth/${platform}/authorize`);
    return response.data;
  },
  
  deleteConnection: async (connectionId) => {
    const response = await api.delete(`/api/connections/${connectionId}`);
    return response.data;
  },
  
  fetchData: async (platform) => {
    const response = await api.post(`/api/data/fetch/${platform}`);
    return response.data;
  },
};

export const dataService = {
  getRawData: async (platform = null) => {
    const params = platform ? { platform } : {};
    const response = await api.get('/api/data/raw', { params });
    return response.data;
  },
  
  normalizeData: async () => {
    const response = await api.post('/api/data/normalize');
    return response.data;
  },
  
  exportData: async (format, platforms = null) => {
    const response = await api.post('/api/export', { export_format: format, platforms });
    return response.data;
  },
};

export const insightsService = {
  getSummary: async () => {
    const response = await api.get('/api/insights/summary');
    return response.data;
  },
  
  getAIAnalysis: async () => {
    const response = await api.post('/api/insights/ai-analysis');
    return response.data;
  },
  
  getChartData: async (chartType) => {
    const response = await api.get('/api/insights/charts', { params: { chart_type: chartType } });
    return response.data;
  },
};

export default api;
