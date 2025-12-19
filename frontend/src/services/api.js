/**
 * API client for backend communication
 */
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add request interceptor to include auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Add response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Authentication
export const authAPI = {
  login: (username, password) => {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    return api.post('/auth/login', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  getCurrentUser: () => api.get('/auth/me'),
  register: (userData) => api.post('/auth/register', userData),
};

// Items
export const itemsAPI = {
  list: (params) => api.get('/items/', { params }),
  get: (id) => api.get(`/items/${id}`),
  getByBarcode: (barcode) => api.get(`/items/barcode/${barcode}`),
  create: (data) => api.post('/items/', data),
  update: (id, data) => api.put(`/items/${id}`, data),
  delete: (id) => api.delete(`/items/${id}`),
  getBarcodeImage: (id, format = 'code128') => api.get(`/items/${id}/barcode-image`, { params: { format } }),
  getLabel: (id, includeQr = false) => api.get(`/items/${id}/label`, {
    params: { include_qr: includeQr },
    responseType: 'blob',
  }),
};

// Warehouses
export const warehousesAPI = {
  list: (params) => api.get('/warehouses/', { params }),
  get: (id) => api.get(`/warehouses/${id}`),
  create: (data) => api.post('/warehouses/', data),
  update: (id, data) => api.put(`/warehouses/${id}`, data),
  listZones: (warehouseId) => api.get(`/warehouses/${warehouseId}/zones`),
};

// Zones
export const zonesAPI = {
  get: (id) => api.get(`/warehouses/zones/${id}`),
  create: (data) => api.post('/warehouses/zones', data),
  update: (id, data) => api.put(`/warehouses/zones/${id}`, data),
  listRacks: (zoneId) => api.get(`/warehouses/zones/${zoneId}/racks`),
};

// Racks
export const racksAPI = {
  get: (id) => api.get(`/warehouses/racks/${id}`),
  create: (data) => api.post('/warehouses/racks', data),
  update: (id, data) => api.put(`/warehouses/racks/${id}`, data),
  listShelves: (rackId) => api.get(`/warehouses/racks/${rackId}/shelves`),
};

// Shelves
export const shelvesAPI = {
  get: (id) => api.get(`/warehouses/shelves/${id}`),
  create: (data) => api.post('/warehouses/shelves', data),
  update: (id, data) => api.put(`/warehouses/shelves/${id}`, data),
};

// Operations
export const operationsAPI = {
  inbound: (data) => api.post('/operations/inbound', data),
  outbound: (data) => api.post('/operations/outbound', data),
  movement: (data) => api.post('/operations/movement', data),
  scan: (barcode, shelfId = null) => api.post('/operations/scan', {
    barcode,
    shelf_id: shelfId,
  }),
};

// Inventory
export const inventoryAPI = {
  getSummary: (params) => api.get('/inventory/', { params }),
  getItemInventory: (itemId) => api.get(`/inventory/item/${itemId}`),
  getLowStock: () => api.get('/inventory/low-stock'),
  getExpiringSoon: (daysAhead = 30) => api.get('/inventory/expiring-soon', {
    params: { days_ahead: daysAhead },
  }),
  getTransactions: (params) => api.get('/inventory/transactions', { params }),
  getDashboardStats: () => api.get('/inventory/dashboard-stats'),
};

export default api;
