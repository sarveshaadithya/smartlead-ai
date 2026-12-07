import React, { createContext, useEffect, useState } from 'react';
import { authService } from '../services/authService';

export const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('smartlead_user');
    return saved ? JSON.parse(saved) : null;
  });
  const [token, setToken] = useState(() => localStorage.getItem('smartlead_token'));
  const [loading, setLoading] = useState(Boolean(localStorage.getItem('smartlead_token')));

  useEffect(() => {
    let active = true;
    async function verify() {
      if (!token) {
        setLoading(false);
        return;
      }
      try {
        const me = await authService.getMe();
        if (active) {
          setUser(me);
          localStorage.setItem('smartlead_user', JSON.stringify(me));
        }
      } catch {
        if (active) {
          localStorage.removeItem('smartlead_token');
          localStorage.removeItem('smartlead_user');
          setToken(null);
          setUser(null);
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    verify();
    return () => {
      active = false;
    };
  }, [token]);

  const login = async (email, password) => {
    const data = await authService.login(email, password);
    localStorage.setItem('smartlead_token', data.access_token);
    localStorage.setItem('smartlead_user', JSON.stringify(data.user));
    setToken(data.access_token);
    setUser(data.user);
    return data.user;
  };

  const register = async (fullName, email, password, role = 'sales_rep') => {
    const data = await authService.register(fullName, email, password, role);
    localStorage.setItem('smartlead_token', data.access_token);
    localStorage.setItem('smartlead_user', JSON.stringify(data.user));
    setToken(data.access_token);
    setUser(data.user);
    return data.user;
  };

  const logout = () => {
    localStorage.removeItem('smartlead_token');
    localStorage.removeItem('smartlead_user');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, logout, isAuthenticated: Boolean(token && user) }}>
      {children}
    </AuthContext.Provider>
  );
}
