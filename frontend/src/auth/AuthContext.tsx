import { createContext, useContext, useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import { setAuthToken, setOnUnauthorized } from '../api/client';
import { login as loginRequest } from '../api/auth';

const STORAGE_KEY = 'medisense_access_token';

interface AuthContextValue {
  token: string | null;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem(STORAGE_KEY));

  useEffect(() => {
    setAuthToken(token);
  }, [token]);

  useEffect(() => {
    setOnUnauthorized(() => {
      localStorage.removeItem(STORAGE_KEY);
      setToken(null);
    });
    return () => setOnUnauthorized(null);
  }, []);

  async function login(email: string, password: string): Promise<void> {
    const { access_token } = await loginRequest(email, password);
    localStorage.setItem(STORAGE_KEY, access_token);
    setToken(access_token);
  }

  function logout(): void {
    localStorage.removeItem(STORAGE_KEY);
    setToken(null);
  }

  return (
    <AuthContext.Provider value={{ token, isAuthenticated: token !== null, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
