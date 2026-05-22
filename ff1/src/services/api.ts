import axios, { AxiosInstance, AxiosError } from 'axios';
import { useAuthStore } from '../store/authStore';
import toast from 'react-hot-toast';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class ApiService {
  private api: AxiosInstance;

  constructor() {
    this.api = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor to add auth token
    this.api.interceptors.request.use(
      (config) => {
        const token = useAuthStore.getState().token;
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor for error handling
    this.api.interceptors.response.use(
      (response) => response,
      async (error: AxiosError) => {
        if (error.response?.status === 401) {
          // Token expired, try to refresh
          const refreshToken = useAuthStore.getState().refreshToken;
          if (refreshToken) {
            try {
              const response = await this.refreshToken(refreshToken);
              useAuthStore.getState().login(
                response.access_token,
                response.refresh_token,
                useAuthStore.getState().user!
              );
              // Retry original request
              return this.api.request(error.config!);
            } catch {
              useAuthStore.getState().logout();
              toast.error('Session expired. Please login again.');
            }
          }
        }
        return Promise.reject(error);
      }
    );
  }

  // Auth endpoints
  async register(data: {
    username: string;
    email: string;
    password: string;
    full_name?: string;
    department: string;
    roles: string[];
  }) {
    const response = await this.api.post('/api/v1/auth/register', data);
    return response.data;
  }

  async login(username: string, password: string) {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    
    const response = await this.api.post('/api/v1/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    });
    return response.data;
  }

  async getCurrentUser() {
    const response = await this.api.get('/api/v1/auth/me');
    return response.data;
  }

  async logout() {
    const response = await this.api.post('/api/v1/auth/logout');
    return response.data;
  }

  async refreshToken(refreshToken: string) {
    const response = await this.api.post('/api/v1/auth/refresh', {
      refresh_token: refreshToken,
    });
    return response.data;
  }

  // Document endpoints
  async uploadDocument(formData: FormData) {
    const response = await this.api.post('/api/v1/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  }

  async listDocuments(skip = 0, limit = 100) {
    const response = await this.api.get('/api/v1/documents/', {
      params: { skip, limit },
    });
    return response.data;
  }

  async getDocument(documentId: number) {
    const response = await this.api.get(`/api/v1/documents/${documentId}`);
    return response.data;
  }

  async deleteDocument(documentId: number) {
    const response = await this.api.delete(`/api/v1/documents/${documentId}`);
    return response.data;
  }

  // Query endpoints
  async query(query: string, maxResults = 5) {
    const response = await this.api.post('/api/v1/query/', {
      query,
      max_results: maxResults,
    });
    return response.data;
  }

  async getQueryHistory(limit = 50) {
    const response = await this.api.get('/api/v1/query/history', {
      params: { limit },
    });
    return response.data;
  }

  // Model configuration endpoints
  async listModelConfigs() {
    const response = await this.api.get('/api/v1/models/configs');
    return response.data;
  }

  async createModelConfig(data: {
    name: string;
    provider: string;
    model_name: string;
    api_endpoint?: string;
    local_path?: string;
    is_default: boolean;
  }) {
    const response = await this.api.post('/api/v1/models/configs', data);
    return response.data;
  }

  async createApiKey(data: {
    key_name: string;
    provider: string;
    api_key: string;
  }) {
    const response = await this.api.post('/api/v1/models/api-keys', data);
    return response.data;
  }

  async listApiKeys() {
    const response = await this.api.get('/api/v1/models/api-keys');
    return response.data;
  }

  async deleteApiKey(keyId: number) {
    const response = await this.api.delete(`/api/v1/models/api-keys/${keyId}`);
    return response.data;
  }

  // Admin endpoints
  async getSystemStats() {
    const response = await this.api.get('/api/v1/admin/stats');
    return response.data;
  }

  async listAllUsers(skip = 0, limit = 100) {
    const response = await this.api.get('/api/v1/admin/users', {
      params: { skip, limit },
    });
    return response.data;
  }

  async activateUser(userId: number) {
    const response = await this.api.post(`/api/v1/admin/users/${userId}/activate`);
    return response.data;
  }

  async deactivateUser(userId: number) {
    const response = await this.api.post(`/api/v1/admin/users/${userId}/deactivate`);
    return response.data;
  }
}

export const apiService = new ApiService();

// Made with Bob
