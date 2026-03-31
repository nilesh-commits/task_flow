import { createContext, useContext, useState, useCallback, type ReactNode } from 'react';
import type { User } from '../types/auth';
import { authService } from '../services/auth';

interface AuthContextValue {
  user: User | null;
  token: string | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('tf_token'));

  const login = useCallback(async (email: string, password: string): Promise<void> => {
    const result = await authService.login({ email, password });
    localStorage.setItem('tf_token', result.token);
    setToken(result.token);
    setUser(result.user);
  }, []);

  const logout = useCallback((): void => {
    if (token) authService.logout(token).catch(() => {});
    localStorage.removeItem('tf_token');
    setToken(null);
    setUser(null);
  }, [token]);

  return (
    <AuthContext.Provider value={{ user, token, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
