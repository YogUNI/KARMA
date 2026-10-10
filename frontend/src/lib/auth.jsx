import { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => sessionStorage.getItem('karma_admin_token'));
  const [adminUser, setAdminUser] = useState(() => {
    return sessionStorage.getItem('karma_admin_token') ? { email: 'admin@karma.ac.id', name: 'Admin Kampus' } : null;
  });

  const login = (authToken, user = { email: 'admin@karma.ac.id', name: 'Admin Kampus' }) => {
    sessionStorage.setItem('karma_admin_token', authToken);
    setToken(authToken);
    setAdminUser(user);
  };

  const logout = () => {
    sessionStorage.removeItem('karma_admin_token');
    setToken(null);
    setAdminUser(null);
  };

  const isAuthenticated = Boolean(token);

  return (
    <AuthContext.Provider value={{ token, adminUser, isAuthenticated, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
