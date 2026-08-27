import React, { createContext, useContext, useEffect, useState } from "react";
import { DEFAULT_THEME, MOCK_USERS } from "../mock/mock";

const AppContext = createContext(null);

export const AppProvider = ({ children }) => {
  const [theme, setTheme] = useState(() => {
    try {
      const saved = localStorage.getItem("dmr_theme");
      return saved ? JSON.parse(saved) : DEFAULT_THEME;
    } catch {
      return DEFAULT_THEME;
    }
  });

  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem("dmr_user");
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });

  const [users, setUsers] = useState(() => {
    try {
      const saved = localStorage.getItem("dmr_users");
      return saved ? JSON.parse(saved) : MOCK_USERS;
    } catch {
      return MOCK_USERS;
    }
  });

  useEffect(() => {
    localStorage.setItem("dmr_theme", JSON.stringify(theme));
    // Apply CSS variables
    document.documentElement.style.setProperty("--brand-primary", theme.primary);
    document.documentElement.style.setProperty("--brand-primary-dark", theme.primaryDark);
    document.documentElement.style.setProperty("--brand-accent", theme.accent);
    // Favicon
    const link = document.querySelector("link[rel~='icon']") || document.createElement("link");
    link.rel = "icon";
    link.href = theme.favicon;
    document.head.appendChild(link);
    document.title = theme.appName || "WARGA RT DM RESIDENCE";
  }, [theme]);

  useEffect(() => {
    if (user) localStorage.setItem("dmr_user", JSON.stringify(user));
    else localStorage.removeItem("dmr_user");
  }, [user]);

  useEffect(() => {
    localStorage.setItem("dmr_users", JSON.stringify(users));
  }, [users]);

  const login = (email, password) => {
    const found = users.find((u) => u.email === email && u.password === password && u.status === "active");
    if (found) {
      setUser(found);
      return { ok: true, user: found };
    }
    return { ok: false, error: "Email atau password salah, atau akun belum aktif" };
  };

  const logout = () => setUser(null);

  const updateTheme = (patch) => setTheme((t) => ({ ...t, ...patch }));
  const resetTheme = () => setTheme(DEFAULT_THEME);

  const addUser = (u) => setUsers((prev) => [...prev, { ...u, id: `u${Date.now()}`, joinedAt: new Date().toISOString().slice(0, 10) }]);
  const updateUser = (id, patch) => setUsers((prev) => prev.map((u) => (u.id === id ? { ...u, ...patch } : u)));
  const deleteUser = (id) => setUsers((prev) => prev.filter((u) => u.id !== id));

  return (
    <AppContext.Provider value={{ theme, updateTheme, resetTheme, user, login, logout, users, addUser, updateUser, deleteUser }}>
      {children}
    </AppContext.Provider>
  );
};

export const useApp = () => {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be inside AppProvider");
  return ctx;
};
