/**
 * LeafDoc – Axios API Client
 * Handles base URL, JWT auth headers, token refresh, and errors.
 */

import axios from "axios";

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

// ── Axios instance ────────────────────────────────────────────────────────────
const api = axios.create({
  baseURL: BASE_URL,
  timeout: 30000,   // 30s (model inference can take a moment)
  headers: { "Content-Type": "application/json" },
});


// ── Request interceptor — attach JWT token ────────────────────────────────────
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("access_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
    return config;
  },
  (error) => Promise.reject(error)
);


// ── Response interceptor — handle token refresh ───────────────────────────────
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;

    // Login / register / refresh failures are real errors for the form to show,
    // not an expired session: never refresh or redirect for them.
    const isAuthCall = /\/api\/v1\/auth\/(login|register|refresh)/.test(original?.url || "");

    // If 401 and haven't retried yet → try token refresh
    if (error.response?.status === 401 && !original._retry && !isAuthCall) {
      original._retry = true;

      try {
        const refreshToken = localStorage.getItem("refresh_token");
        if (!refreshToken) throw new Error("No refresh token");

        // Backend expects refresh_token as a query parameter
        const res = await axios.post(
          `${BASE_URL}/api/v1/auth/refresh`, null,
          { params: { refresh_token: refreshToken } }
        );

        const newToken = res.data.access_token;
        localStorage.setItem("access_token", newToken);
        original.headers.Authorization = `Bearer ${newToken}`;

        return api(original);  // Retry original request
      } catch {
        // Refresh failed → log out user
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        localStorage.removeItem("user");
        window.location.href = "/login";
        return Promise.reject(error);
      }
    }

    return Promise.reject(error);
  }
);


// ══════════════════════════════════════════════════════════════════
//  API METHODS
// ══════════════════════════════════════════════════════════════════

// ── Auth ──────────────────────────────────────────────────────────────────────
export const authAPI = {
  register: (data) =>
    api.post("/api/v1/auth/register", data),

  login: (data) =>
    api.post("/api/v1/auth/login", data),

  getMe: () =>
    api.get("/api/v1/auth/me"),

  updateProfile: (data) =>
    api.patch("/api/v1/auth/me", data),

  changePassword: (data) =>
    api.post("/api/v1/auth/change-password", data),
};


// ── Disease Detection ─────────────────────────────────────────────────────────
export const diseaseAPI = {
  predict: (formData) =>
    api.post("/api/v1/disease/predict", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),

  getHistory: (page = 1, perPage = 10) =>
    api.get(`/api/v1/disease/history?page=${page}&per_page=${perPage}`),

  submitFeedback: (predictionId, data) =>
    api.post(`/api/v1/disease/feedback/${predictionId}`, data),

  getDiseases: () =>
    api.get("/api/v1/disease/diseases"),

  getDiseaseDetail: (classLabel) =>
    api.get(`/api/v1/disease/diseases/${classLabel}`),
};


// ── Admin ─────────────────────────────────────────────────────────────────────
export const adminAPI = {
  getStats: () =>
    api.get("/api/v1/admin/stats"),

  getUsers: (page = 1) =>
    api.get(`/api/v1/admin/users?page=${page}`),

  activateUser: (userId) =>
    api.patch(`/api/v1/admin/users/${userId}/activate`),

  deactivateUser: (userId) =>
    api.patch(`/api/v1/admin/users/${userId}/deactivate`),

  deleteUser: (userId) =>
    api.delete(`/api/v1/admin/users/${userId}`),

  getPredictions: (page = 1) =>
    api.get(`/api/v1/admin/predictions?page=${page}`),

  createDisease: (data) =>
    api.post("/api/v1/admin/diseases", data),

  updateDisease: (id, data) =>
    api.put(`/api/v1/admin/diseases/${id}`, data),

  deleteDisease: (id) =>
    api.delete(`/api/v1/admin/diseases/${id}`),
};

export default api;
