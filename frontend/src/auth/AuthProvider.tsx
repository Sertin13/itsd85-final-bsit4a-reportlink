import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { login as apiLogin, setUnauthorizedHandler, type User } from "../lib/api";
import { AuthContext } from "./AuthContext";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [sessionExpired, setSessionExpired] = useState(false);
  const navigate = useNavigate();

  const clearSession = useCallback(() => {
    setUser(null);
    setToken(null);
  }, []);

  useEffect(() => {
    setUnauthorizedHandler(() => {
      clearSession();
      setSessionExpired(true);
      navigate("/login", { replace: true, state: { sessionExpired: true } });
    });
    return () => setUnauthorizedHandler(undefined);
  }, [clearSession, navigate]);

  const login = useCallback(async (email: string, password: string) => {
    const result = await apiLogin(email.trim(), password);
    if (result.user.role !== "student") {
      clearSession();
      throw new Error("This workspace is for student accounts.");
    }
    setToken(result.access_token);
    setUser(result.user);
    setSessionExpired(false);
  }, [clearSession]);

  const logout = useCallback(() => {
    clearSession();
    setSessionExpired(false);
    navigate("/login", { replace: true });
  }, [clearSession, navigate]);

  const clearSessionMessage = useCallback(() => setSessionExpired(false), []);
  const value = useMemo(() => ({ user, token, sessionExpired, login, logout, clearSessionMessage }), [
    user, token, sessionExpired, login, logout, clearSessionMessage,
  ]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
