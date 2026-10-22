/**
 * AuthContext.jsx — Global Authentication State with FastAPI + MySQL Backend
 *
 * This file provides authentication context across the entire application:
 *   user           — currently logged-in user object (or null)
 *   token          — JWT authentication token (or null)
 *   isAuthenticated— boolean: true if user is logged in
 *   login()        — calls FastAPI /api/auth/login, stores JWT and user profile
 *   register()     — calls FastAPI /api/auth/register, stores JWT and user profile
 *   demoLogin()    — signs in using the pre-seeded MySQL demo account
 *   logout()       — invalidates session and clears stored JWT / user state
 */

import React, { createContext, useContext, useState, useEffect } from 'react';
import { apiLogin, apiRegister, apiGetMe, apiLogout } from '../services/authService';

const AuthContext = createContext(null);

const STORAGE_KEY = 'nyaya_mitra_user';
const TOKEN_KEY   = 'nyaya_mitra_token';

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => {
    try {
      return localStorage.getItem(TOKEN_KEY) || null;
    } catch {
      return null;
    }
  });

  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });

  const [isLoading, setIsLoading] = useState(true);

  // Validate existing token with backend on initial load
  useEffect(() => {
    let isMounted = true;

    async function verifyToken() {
      const savedToken = localStorage.getItem(TOKEN_KEY);
      if (!savedToken) {
        if (isMounted) setIsLoading(false);
        return;
      }

      try {
        const freshUser = await apiGetMe(savedToken);
        if (isMounted && freshUser) {
          setUser(freshUser);
          localStorage.setItem(STORAGE_KEY, JSON.stringify(freshUser));
        }
      } catch (err) {
        console.warn('Existing session invalid or expired:', err.message);
        if (isMounted) {
          setUser(null);
          setToken(null);
          localStorage.removeItem(STORAGE_KEY);
          localStorage.removeItem(TOKEN_KEY);
        }
      } finally {
        if (isMounted) setIsLoading(false);
      }
    }

    verifyToken();

    return () => {
      isMounted = false;
    };
  }, []);

  /**
   * login(emailOrPhone, password) — Authenticates against FastAPI & MySQL
   */
  async function login(emailOrPhone, password) {
    const data = await apiLogin({
      identifier: emailOrPhone,
      password,
    });

    const authToken = data.access_token;
    const authUser = data.user;

    setToken(authToken);
    setUser(authUser);
    localStorage.setItem(TOKEN_KEY, authToken);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(authUser));

    return authUser;
  }

  /**
   * register({ name, email, phone, password }) — Registers new user into MySQL
   */
  async function register({ name, email, phone, password }) {
    const data = await apiRegister({
      name,
      email,
      phone,
      password,
    });

    const authToken = data.access_token;
    const authUser = data.user;

    setToken(authToken);
    setUser(authUser);
    localStorage.setItem(TOKEN_KEY, authToken);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(authUser));

    return authUser;
  }

  /**
   * demoLogin() — Quickly sign in using the seeded MySQL demo account
   */
  async function demoLogin() {
    return login('demo@nyayamitra.in', 'Password123');
  }

  /**
   * logout() — Sign the current user out
   */
  async function logout() {
    if (token) {
      await apiLogout(token);
    }
    setUser(null);
    setToken(null);
    localStorage.removeItem(STORAGE_KEY);
    localStorage.removeItem(TOKEN_KEY);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: !!user,
        isLoading,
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
