import React, { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext(null);

const STORAGE_KEY = 'nyaya_mitra_user';
const USERS_REGISTRY_KEY = 'nyaya_mitra_users_registry';

// Default mock accounts
const DEFAULT_ACCOUNTS = [
  {
    id: 'usr_demo_1',
    name: 'Aakash Sharma',
    email: 'demo@nyayamitra.in',
    phone: '+91 98765 43210',
    password: 'Password123',
    createdAt: '2026-01-15T10:00:00.000Z',
    role: 'Citizen User'
  }
];

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });

  // Ensure registry has default account
  useEffect(() => {
    try {
      const existing = localStorage.getItem(USERS_REGISTRY_KEY);
      if (!existing) {
        localStorage.setItem(USERS_REGISTRY_KEY, JSON.stringify(DEFAULT_ACCOUNTS));
      }
    } catch (e) {
      console.warn('Storage access warning:', e);
    }
  }, []);

  function getRegisteredUsers() {
    try {
      const data = localStorage.getItem(USERS_REGISTRY_KEY);
      return data ? JSON.parse(data) : DEFAULT_ACCOUNTS;
    } catch {
      return DEFAULT_ACCOUNTS;
    }
  }

  function saveRegisteredUsers(users) {
    try {
      localStorage.setItem(USERS_REGISTRY_KEY, JSON.stringify(users));
    } catch (e) {
      console.warn('Could not save user registry:', e);
    }
  }

  function login(emailOrPhone, password) {
    const trimmedInput = emailOrPhone.trim().toLowerCase();
    const cleanPhone = emailOrPhone.replace(/\D/g, '');
    const users = getRegisteredUsers();

    const matched = users.find(u => {
      const uEmail = u.email?.toLowerCase();
      const uPhone = (u.phone || '').replace(/\D/g, '');
      const identifierMatches = uEmail === trimmedInput || (cleanPhone.length >= 10 && uPhone.includes(cleanPhone));
      return identifierMatches && u.password === password;
    });

    if (!matched) {
      // Check if user exists but bad password
      const userExists = users.some(u => {
        const uEmail = u.email?.toLowerCase();
        const uPhone = (u.phone || '').replace(/\D/g, '');
        return uEmail === trimmedInput || (cleanPhone.length >= 10 && uPhone.includes(cleanPhone));
      });

      if (userExists) {
        throw new Error('Incorrect password. Please verify and try again.');
      }
      throw new Error('No account found with this email or mobile number.');
    }

    // Omit sensitive password from active user session
    const { password: _, ...safeUser } = matched;
    setUser(safeUser);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(safeUser));
    return safeUser;
  }

  function register({ name, email, phone, password }) {
    const trimmedEmail = email.trim().toLowerCase();
    const cleanPhone = phone.replace(/\D/g, '');
    const users = getRegisteredUsers();

    const alreadyExists = users.some(u => 
      u.email.toLowerCase() === trimmedEmail ||
      (cleanPhone.length >= 10 && (u.phone || '').replace(/\D/g, '').includes(cleanPhone))
    );

    if (alreadyExists) {
      throw new Error('An account with this email or mobile number is already registered.');
    }

    const newUser = {
      id: 'usr_' + Date.now(),
      name: name.trim(),
      email: trimmedEmail,
      phone: phone.trim(),
      password,
      createdAt: new Date().toISOString(),
      role: 'Citizen User'
    };

    const updated = [...users, newUser];
    saveRegisteredUsers(updated);

    const { password: _, ...safeUser } = newUser;
    setUser(safeUser);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(safeUser));
    return safeUser;
  }

  function demoLogin() {
    const demo = DEFAULT_ACCOUNTS[0];
    const { password: _, ...safeUser } = demo;
    setUser(safeUser);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(safeUser));
    return safeUser;
  }

  function logout() {
    setUser(null);
    localStorage.removeItem(STORAGE_KEY);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        login,
        register,
        demoLogin,
        logout,
      }}
    >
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
