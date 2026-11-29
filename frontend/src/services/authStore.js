/**
 * LeafDoc – Auth Store (Zustand)
 * Global state for user authentication across the app.
 */

import { create } from "zustand";
import { persist } from "zustand/middleware";
import { authAPI } from "../services/api";

// Turn any API / network failure into a short readable message.
const errorMessage = (err, fallback) => {
  if (!err.response) return "Cannot reach the server. It may be waking up - wait 30 seconds and try again.";
  const d = err.response.data?.detail;
  if (typeof d === "string") return d;
  if (Array.isArray(d)) return d.map((x) => (x.msg || "").replace(/^Value error, /, "")).filter(Boolean).join(". ") || fallback;
  return fallback;
};

const useAuthStore = create(
  persist(
    (set, get) => ({
      user:         null,
      accessToken:  null,
      refreshToken: null,
      isLoading:    false,
      error:        null,

      // ── Login ───────────────────────────────────────────────
      // identifier = username (user ID) or e-mail address
      login: async (identifier, password) => {
        set({ isLoading: true, error: null });
        try {
          const res = await authAPI.login({ identifier: identifier.trim(), password });
          const { access_token, refresh_token, user } = res.data;

          localStorage.setItem("access_token",  access_token);
          localStorage.setItem("refresh_token", refresh_token);

          set({
            user,
            accessToken:  access_token,
            refreshToken: refresh_token,
            isLoading:    false,
          });
          return { success: true };
        } catch (err) {
          const msg = errorMessage(err, "Login failed.");
          set({ isLoading: false, error: msg });
          return { success: false, error: msg };
        }
      },

      // ── Register ─────────────────────────────────────────────
      register: async (data) => {
        set({ isLoading: true, error: null });
        try {
          const res = await authAPI.register(data);
          set({ isLoading: false });
          return { success: true, user: res.data };
        } catch (err) {
          const msg = errorMessage(err, "Registration failed.");
          set({ isLoading: false, error: msg });
          return { success: false, error: msg };
        }
      },

      // ── Logout ───────────────────────────────────────────────
      logout: () => {
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        set({ user: null, accessToken: null, refreshToken: null, error: null });
      },

      // ── Update profile ───────────────────────────────────────
      updateUser: (userData) => set({ user: { ...get().user, ...userData } }),

      // ── Helpers ──────────────────────────────────────────────
      isAuthenticated: () => !!get().accessToken && !!get().user,
      isAdmin:         () => get().user?.role === "admin",
      clearError:      () => set({ error: null }),
    }),
    {
      name:    "leafdoc-auth",
      partialize: (state) => ({
        user:         state.user,
        accessToken:  state.accessToken,
        refreshToken: state.refreshToken,
      }),
    }
  )
);

export default useAuthStore;
