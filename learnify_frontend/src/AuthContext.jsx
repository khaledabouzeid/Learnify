import { createContext, useContext, useState } from "react";
import { api, saveTokens, clearTokens } from "./api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  // اسم المستخدم المحفوظ (إن كان مسجلًا من قبل)
  const [username, setUsername] = useState(localStorage.getItem("username"));

  async function login(username, password) {
    const tokens = await api("/api/token/", {
      method: "POST",
      body: { username, password },
      auth: false,
    });
    saveTokens(tokens);
    localStorage.setItem("username", username);
    setUsername(username);
  }

  function logout() {
    clearTokens();
    localStorage.removeItem("username");
    setUsername(null);
  }

  return (
    <AuthContext.Provider value={{ username, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

// دالة مختصرة تستخدمها الصفحات
export function useAuth() {
  return useContext(AuthContext);
}