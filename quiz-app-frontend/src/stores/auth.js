import { computed, ref } from "vue";
import { defineStore } from "pinia";
import authService from "@/services/auth.service";

export const useAuthStore = defineStore("auth", () => {
  const user = ref(null);
  const accessToken = ref(localStorage.getItem("access_token") || null);
  const refreshToken = ref(localStorage.getItem("refresh_token") || null);
  const loading = ref(false);

  const isAuthenticated = computed(() => Boolean(accessToken.value));

  const setTokens = (access, refresh) => {
    accessToken.value = access;
    refreshToken.value = refresh;
    localStorage.setItem("access_token", access);
    localStorage.setItem("refresh_token", refresh);
  };

  const setUser = (userData) => {
    user.value = userData;
    localStorage.setItem("user", JSON.stringify(userData));
  };

  const login = async (credentials) => {
    loading.value = true;
    try {
      const response = await authService.login(credentials);
      const { user: userData, access_token, refresh_token } = response.data;
      setTokens(access_token, refresh_token);
      setUser(userData);
      return response;
    } finally {
      loading.value = false;
    }
  };

  const register = async (userData) => {
    loading.value = true;
    try {
      const response = await authService.register(userData);
      const { user: newUser, access_token, refresh_token } = response.data;
      setTokens(access_token, refresh_token);
      setUser(newUser);
      return response;
    } finally {
      loading.value = false;
    }
  };

  const logout = async () => {
    try {
      if (accessToken.value) {
        await authService.logout();
      }
    } catch {
      // Ignore server-side logout errors for JWT flows.
    } finally {
      user.value = null;
      accessToken.value = null;
      refreshToken.value = null;
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      localStorage.removeItem("user");
    }
  };

  const fetchCurrentUser = async () => {
    try {
      const response = await authService.getCurrentUser();
      setUser(response.data.user);
      return response;
    } catch (error) {
      await logout();
      throw error;
    }
  };

  const initializeAuth = () => {
    const storedUser = localStorage.getItem("user");
    if (storedUser) {
      try {
        user.value = JSON.parse(storedUser);
      } catch {
        // Force cleanup if persisted JSON is invalid.
        localStorage.removeItem("user");
      }
    }
  };

  return {
    user,
    accessToken,
    refreshToken,
    loading,
    isAuthenticated,
    setTokens,
    setUser,
    login,
    register,
    logout,
    fetchCurrentUser,
    initializeAuth,
  };
});
