import { createContext, useContext, useEffect, useState } from 'react';
import { apiRequest } from '../api/client';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('eventra_user');
    return saved ? JSON.parse(saved) : null;
  });

  useEffect(() => {
    const onUnauthorized = () => setUser(null);
    window.addEventListener('eventra:unauthorized', onUnauthorized);
    return () => window.removeEventListener('eventra:unauthorized', onUnauthorized);
  }, []);

  const login = async (email, password) => {
    const data = await apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    localStorage.setItem('eventra_token', data.access_token);
    const userInfo = { id: data.user_id, email: data.email, name: data.name, role: data.role };
    localStorage.setItem('eventra_user', JSON.stringify(userInfo));
    setUser(userInfo);
    return userInfo;
  };

  const register = async (name, email, password) => {
    return apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ name, email, password }),
    });
  };

  const logout = () => {
    localStorage.removeItem('eventra_token');
    localStorage.removeItem('eventra_user');
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
