import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      try {
        const refresh = localStorage.getItem('refresh_token');
        const res = await axios.post(`${API_BASE}/auth/refresh/`, { refresh });
        localStorage.setItem('access_token', res.data.access);
        originalRequest.headers.Authorization = `Bearer ${res.data.access}`;
        return api(originalRequest);
      } catch {
        localStorage.clear();
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

// Auth
export const authAPI = {
  login: (data) => api.post('/auth/login/', data),
  register: (data) => api.post('/auth/register/', data),
  refresh: (data) => api.post('/auth/refresh/', data),
  me: () => api.get('/auth/me/'),
  changePassword: (data) => api.post('/auth/change-password/', data),
};

// Invoices
export const invoiceAPI = {
  list: (params) => api.get('/invoices/invoices/', { params }),
  detail: (id) => api.get(`/invoices/invoices/${id}/`),
  create: (data) => api.post('/invoices/invoices/', data),
  update: (id, data) => api.patch(`/invoices/invoices/${id}/`, data),
  delete: (id) => api.delete(`/invoices/invoices/${id}/`),
  markSent: (id) => api.post(`/invoices/invoices/${id}/mark_sent/`),
  markPaid: (id) => api.post(`/invoices/invoices/${id}/mark_paid/`),
  overdue: () => api.get('/invoices/invoices/overdue/'),
  sendReminder: (id, data) => api.post(`/invoices/invoices/${id}/send_reminder/`, data),
  clients: {
    list: (params) => api.get('/invoices/clients/', { params }),
    create: (data) => api.post('/invoices/clients/', data),
  },
};

// Expenses
export const expenseAPI = {
  list: (params) => api.get('/expenses/expenses/', { params }),
  create: (data) => api.post('/expenses/expenses/', data),
  update: (id, data) => api.patch(`/expenses/expenses/${id}/`, data),
  delete: (id) => api.delete(`/expenses/expenses/${id}/`),
  analytics: () => api.get('/expenses/expenses/analytics/'),
  summary: () => api.get('/expenses/expenses/summary/'),
  categories: {
    list: () => api.get('/expenses/categories/'),
    create: (data) => api.post('/expenses/categories/', data),
  },
};

// Payroll
export const payrollAPI = {
  list: (params) => api.get('/payroll/payrolls/', { params }),
  create: (data) => api.post('/payroll/payrolls/', data),
  summary: () => api.get('/payroll/payrolls/summary/'),
  process: (id) => api.post(`/payroll/payrolls/${id}/process/`),
  employees: {
    list: (params) => api.get('/payroll/employees/', { params }),
    create: (data) => api.post('/payroll/employees/', data),
    summary: () => api.get('/payroll/employees/summary/'),
  },
};

// Tax
export const taxAPI = {
  records: {
    list: (params) => api.get('/tax/records/', { params }),
    create: (data) => api.post('/tax/records/', data),
    summary: () => api.get('/tax/records/summary/'),
  },
  gstReturns: {
    list: () => api.get('/tax/gst-returns/'),
    create: (data) => api.post('/tax/gst-returns/', data),
  },
  compliance: {
    list: () => api.get('/tax/compliance/'),
    status: () => api.get('/tax/compliance/status/'),
  },
};

// AI Agent
export const aiAPI = {
  chat: (data) => api.post('/ai/chat/', data),
  conversations: {
    list: () => api.get('/ai/conversations/'),
    detail: (id) => api.get(`/ai/conversations/${id}/`),
    messages: (id) => api.get(`/ai/conversations/${id}/messages/`),
  },
  logs: {
    list: () => api.get('/ai/logs/'),
  },
};

// Dashboard & Reports
export const dashboardAPI = {
  get: () => api.get('/common/dashboard/'),
};

export const reportsAPI = {
  get: (type) => api.get(`/common/reports/?type=${type}`),
};

// File upload helper
export const uploadFile = (url, file, onProgress) => {
  const formData = new FormData();
  formData.append('file', file);
  return api.post(url, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: onProgress,
  });
};

export default api;
