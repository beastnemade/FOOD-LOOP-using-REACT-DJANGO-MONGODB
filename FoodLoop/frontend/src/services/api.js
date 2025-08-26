import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    // Don't set Content-Type for FormData (let browser set it with boundary)
    if (config.data instanceof FormData) {
      delete config.headers['Content-Type'];
    } else {
      config.headers['Content-Type'] = 'application/json';
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refresh_token');
        const response = await axios.post('http://localhost:8000/api/auth/token/refresh/', {
          refresh: refreshToken
        });

        const { access } = response.data;
        localStorage.setItem('access_token', access);
        api.defaults.headers.common['Authorization'] = `Bearer ${access}`;
        originalRequest.headers.Authorization = `Bearer ${access}`;

        return api(originalRequest);
      } catch (refreshError) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (credentials) => api.post('/auth/login/', credentials),
  register: (userData) => api.post('/auth/register/', userData),
  getProfile: () => api.get('/auth/profile/'),
  updateProfile: (profileData) => api.put('/auth/profile/', profileData),
  refreshToken: (refresh) => api.post('/auth/token/refresh/', { refresh }),
};

// Food Listings API
export const foodListingsAPI = {
  getAll: (params) => api.get('/food-listings/', { params }),
  getById: (id) => api.get(`/food-listings/${id}/`),
  create: (listingData) => api.post('/food-listings/my-listings/', listingData),
  update: (id, listingData) => api.put(`/food-listings/${id}/`, listingData),
  delete: (id) => api.delete(`/food-listings/${id}/`),
  getMyListings: () => api.get('/food-listings/my-listings/'),
  getRequests: () => api.get('/food-listings/requests/'),
  approveRequest: (requestId) => api.post(`/food-listings/requests/${requestId}/approve/`),
  rejectRequest: (requestId) => api.post(`/food-listings/requests/${requestId}/reject/`),
};

// Restaurant API
export const restaurantAPI = {
  getProfile: () => api.get('/restaurants/profile/'),
  updateProfile: (profileData) => api.put('/restaurants/profile/', profileData),
  createProfile: (profileData) => api.post('/restaurants/profile/', profileData),
};

// NGO API
export const ngoAPI = {
  getProfile: () => api.get('/ngos/profile/'),
  updateProfile: (profileData) => api.put('/ngos/profile/', profileData),
  createProfile: (profileData) => api.post('/ngos/profile/', profileData),
};

// Food Requests API
export const foodRequestsAPI = {
  create: (requestData) => api.post('/food-listings/requests/', requestData),
  getMyRequests: () => api.get('/food-listings/requests/my-requests/'),
  update: (id, requestData) => api.put(`/food-listings/requests/${id}/`, requestData),
  delete: (id) => api.delete(`/food-listings/requests/${id}/`),
};

// Transactions API
export const transactionsAPI = {
  getAll: () => api.get('/transactions/'),
  getById: (id) => api.get(`/transactions/${id}/`),
  create: (transactionData) => api.post('/transactions/', transactionData),
  update: (id, transactionData) => api.put(`/transactions/${id}/`, transactionData),
  complete: (id) => api.post(`/transactions/${id}/complete/`),
  rate: (id, ratingData) => api.post(`/transactions/${id}/rate/`, ratingData),
};

// Notifications API
export const notificationsAPI = {
  getAll: () => api.get('/transactions/notifications/'),
  markAsRead: (id) => api.put(`/transactions/notifications/${id}/read/`),
  markAllAsRead: () => api.put('/transactions/notifications/mark-all-read/'),
};

export default api;
