import React, { useEffect, useMemo, useState } from "react";
import authService from "../services/authService";
import AuthContext from "./authContext";

export default function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    authService
      .getCurrentUser()
      .then(setUser)
      .catch(() => {
        localStorage.removeItem("access_token");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const value = useMemo(
    () => ({
      isAuthenticated: Boolean(user),
      loading,
      user,
      async login(email, password) {
        const authenticatedUser = await authService.login(email, password);
        setUser(authenticatedUser);
      },
      async logout() {
        try {
          await authService.logout();
        } finally {
          setUser(null);
        }
      },
      async register(email, password, fullName) {
        await authService.register(email, password, fullName);
        const authenticatedUser = await authService.login(email, password);
        setUser(authenticatedUser);
      },
    }),
    [loading, user],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
