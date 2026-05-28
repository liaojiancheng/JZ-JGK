import axios from 'axios';

const api = axios.create({ baseURL: '/api' });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.clear();
      window.location.href = '/login';
    }
    return Promise.reject(err);
  }
);

// --- 物资 ---
export const getMaterials = () => api.get('/materials').then(r => r.data);
export const getMaterialDetail = (id: number) => api.get(`/materials/${id}/detail`).then(r => r.data);

// --- 匹配 ---
export const getRawItems = () => api.get('/match/raw-items').then(r => r.data);
export const runMatch = () => api.post('/match/run').then(r => r.data);
export const resetMatch = () => api.post('/match/reset').then(r => r.data);

// --- 核价 ---
export const getPriceIndex = () => api.get('/price-index').then(r => r.data);
export const getMaterialCost = (id: number) => api.get(`/price-index/${id}`).then(r => r.data);
export const getRawHistory = (name: string) => api.get(`/price-index/history/${encodeURIComponent(name)}`).then(r => r.data);

// --- 预警 ---
export const getAlerts = () => api.get('/alerts/summary').then(r => r.data);

// --- 管理 ---
export const getAdminMaterials = () => api.get('/admin/materials').then(r => r.data);
export const getAdminRaw = () => api.get('/admin/raw-materials').then(r => r.data);
export const saveAdminRaw = (data: any) => api.post('/admin/raw-materials', data).then(r => r.data);
export const deleteAdminRaw = (id: number) => api.delete(`/admin/raw-materials/${id}`).then(r => r.data);
export const getAdminCostModels = () => api.get('/admin/cost-models').then(r => r.data);
export const saveAdminCost = (data: any) => api.post('/admin/cost-models', data).then(r => r.data);
export const deleteAdminCost = (id: number) => api.delete(`/admin/cost-models/${id}`).then(r => r.data);

// --- 导入 ---
export const importCsv = (file: File) => {
  const fd = new FormData(); fd.append('file', file);
  return api.post('/import/csv', fd).then(r => r.data);
};

// --- 认证 ---
export const loginApi = (username: string, password: string) =>
  api.post('/auth/login', { username, password }).then(r => r.data);
export const getMe = () => api.get('/auth/me').then(r => r.data);

// --- 健康 ---
export const healthCheck = () => api.get('/health').then(r => r.data);
