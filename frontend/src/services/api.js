import axios from 'axios';
import toast from 'react-hot-toast';

// Create axios instance
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    } else if (error.response?.status === 403) {
      toast.error('Access denied. You do not have permission to perform this action.');
    } else if (error.response?.status >= 500) {
      toast.error('Server error. Please try again later.');
    } else if (error.response?.data?.detail) {
      toast.error(error.response.data.detail);
    } else {
      toast.error('An error occurred. Please try again.');
    }
    
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  register: (userData) => api.post('/auth/register', userData),
  getProfile: () => api.get('/auth/me'),
  updateProfile: (userData) => api.put('/auth/profile', userData),
  changePassword: (passwordData) => api.post('/auth/change-password', passwordData),
  refreshToken: () => api.post('/auth/refresh'),
  logout: () => api.post('/auth/logout'),
};

// Claims API
export const claimsAPI = {
  getClaims: (params) => api.get('/claims', { params }),
  getClaim: (id) => api.get(`/claims/${id}`),
  createClaim: (claimData) => api.post('/claims', claimData),
  updateClaim: (id, claimData) => api.put(`/claims/${id}`, claimData),
  deleteClaim: (id) => api.delete(`/claims/${id}`),
  getClaimAnomalies: (id) => api.get(`/claims/${id}/anomalies`),
  reviewClaim: (id, reviewData) => api.post(`/claims/${id}/review`, reviewData),
  getClaimsStatistics: (params) => api.get('/claims/statistics/summary', { params }),
  getTopRiskProviders: (limit) => api.get(`/claims/providers/top-risk?limit=${limit}`),
  getPatientHistory: (patientId, limit) => api.get(`/claims/patients/${patientId}/history?limit=${limit}`),
};

// Anomaly Detection API
export const anomalyAPI = {
  detectAnomalies: (requestData) => api.post('/anomaly/detect', requestData),
  getDetectionResults: (detectionId) => api.get(`/anomaly/results/${detectionId}`),
  getDetectionHistory: (params) => api.get('/anomaly/history', { params }),
  trainModels: () => api.post('/anomaly/train'),
  getModelsStatus: () => api.get('/anomaly/models/status'),
  getAnomalyStatistics: (params) => api.get('/anomaly/statistics', { params }),
  flagClaim: (claimId, reason) => api.post(`/anomaly/flag/${claimId}`, { reason }),
  unflagClaim: (claimId) => api.post(`/anomaly/unflag/${claimId}`),
  getFlaggedClaims: (params) => api.get('/anomaly/flagged', { params }),
};

// Reports API
export const reportsAPI = {
  generateReport: (reportData) => api.post('/reports/generate', reportData),
  downloadReport: (reportId, format) => api.get(`/reports/download/${reportId}?format=${format}`),
  listReports: (params) => api.get('/reports/list', { params }),
  getReportDetails: (reportId) => api.get(`/reports/${reportId}`),
  deleteReport: (reportId) => api.delete(`/reports/${reportId}`),
  getDashboardAnalytics: (params) => api.get('/reports/analytics/dashboard', { params }),
  getAnomalyTrends: (params) => api.get('/reports/analytics/trends', { params }),
  getProviderAnalytics: (limit) => api.get(`/reports/analytics/providers?limit=${limit}`),
  getGeographicAnalytics: () => api.get('/reports/analytics/geographic'),
  exportAnomalies: (params) => api.post('/reports/export/anomalies', params),
};

// Upload API
export const uploadAPI = {
  uploadClaimsCSV: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/upload/claims/csv', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  uploadClaimsExcel: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/upload/claims/excel', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  uploadDocuments: (files) => {
    const formData = new FormData();
    files.forEach(file => formData.append('files', file));
    return api.post('/upload/claims/documents', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  getUploadStatus: (fileId) => api.get(`/upload/status/${fileId}`),
};

// Dashboard API
export const dashboardAPI = {
  getOverview: (params) => api.get('/dashboard/overview', { params }),
  getMetricsSummary: (period) => api.get(`/dashboard/metrics/summary?period=${period}`),
  getAnomalyTrendsChart: (params) => api.get('/dashboard/charts/anomaly-trends', { params }),
  getFraudDistributionChart: (params) => api.get('/dashboard/charts/fraud-distribution', { params }),
  getProviderRiskChart: (limit) => api.get(`/dashboard/charts/provider-risk?limit=${limit}`),
  getClaimAmountsChart: (params) => api.get('/dashboard/charts/claim-amounts', { params }),
  getRecentAlerts: (limit) => api.get(`/dashboard/alerts/recent?limit=${limit}`),
  getHighRiskAlerts: (limit) => api.get(`/dashboard/alerts/high-risk?limit=${limit}`),
  getModelPerformanceMetrics: () => api.get('/dashboard/performance/model-metrics'),
  getAccuracyTrends: (params) => api.get('/dashboard/performance/accuracy-trends', { params }),
  getGeographicHeatmap: (params) => api.get('/dashboard/geographic/heatmap', { params }),
  getRealTimeStatistics: () => api.get('/dashboard/statistics/real-time'),
  markAlertRead: (alertId) => api.post(`/dashboard/alerts/mark-read/${alertId}`),
  getCustomWidgets: () => api.get('/dashboard/widgets/custom'),
};

export default api;

