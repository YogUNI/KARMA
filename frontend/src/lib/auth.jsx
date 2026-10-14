import { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => sessionStorage.getItem('karma_admin_token'));
  const [adminUser, setAdminUser] = useState(() => {
    const savedUser = sessionStorage.getItem('karma_admin_user');
    if (savedUser) {
      try {
        return JSON.parse(savedUser);
      } catch (e) {
        // Fallback
      }
    }
    return sessionStorage.getItem('karma_admin_token')
      ? { email: 'admin@karma.ac.id', name: 'Admin Kampus', role: 'super_admin', biro: 'ALL' }
      : null;
  });

  const login = (authToken, user = { email: 'admin@karma.ac.id', name: 'Admin Kampus', role: 'super_admin', biro: 'ALL' }) => {
    sessionStorage.setItem('karma_admin_token', authToken);
    sessionStorage.setItem('karma_admin_user', JSON.stringify(user));
    setToken(authToken);
    setAdminUser(user);
  };

  const logout = () => {
    sessionStorage.removeItem('karma_admin_token');
    sessionStorage.removeItem('karma_admin_user');
    sessionStorage.removeItem('karma_gate_unlocked');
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
