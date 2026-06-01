import api from "./api";

const authService = {
  async getCurrentUser() {
    const response = await api.get("/auth/me");
    return response.data;
  },

  async login(email, password) {
    const response = await api.post("/auth/login", { email, password });
    localStorage.setItem("access_token", response.data.access_token);
    return response.data.user;
  },

  async logout() {
    await api.post("/auth/logout");
    localStorage.removeItem("access_token");
  },

  async register(email, password, fullName) {
    const response = await api.post("/auth/register", {
      email,
      full_name: fullName,
      password,
    });
    return response.data;
  },
};

export default authService;
