import axios from 'axios';

// Add a global Axios interceptor for JWT
axios.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access');
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`;
    }
    console.log('Request headers:', config.headers); // Debug log
    return config;
  },
  (error) => Promise.reject(error)
); 