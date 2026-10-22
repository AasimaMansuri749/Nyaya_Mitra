/**
 * authService.js — FastAPI Authentication Service
 *
 * Connects the React frontend to the FastAPI backend running with MySQL.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

/**
 * Handle API responses and extract meaningful error messages.
 */
async function handleResponse(response) {
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const errorMsg =
      data.detail ||
      (Array.isArray(data.detail) ? data.detail[0]?.msg : null) ||
      data.message ||
      'An unexpected error occurred. Please check the backend connection.';
    throw new Error(errorMsg);
  }
  return data;
}

/**
 * Register a new user in MySQL via FastAPI.
 */
export async function apiRegister({ name, email, phone, password }) {
  const response = await fetch(`${API_BASE_URL}/api/auth/register`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      full_name: name.trim(),
      email: email.trim(),
      phone_number: phone ? phone.trim() : null,
      password,
    }),
  });

  return handleResponse(response);
}

/**
 * Sign in an existing user with email or phone number.
 */
export async function apiLogin({ identifier, password }) {
  const response = await fetch(`${API_BASE_URL}/api/auth/login`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      identifier: identifier.trim(),
      password,
    }),
  });

  return handleResponse(response);
}

/**
 * Verify current session token and fetch latest user info.
 */
export async function apiGetMe(token) {
  if (!token) return null;
  const response = await fetch(`${API_BASE_URL}/api/auth/me`, {
    method: 'GET',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
  });

  return handleResponse(response);
}

/**
 * Invalidate user session on backend.
 */
export async function apiLogout(token) {
  try {
    if (!token) return;
    await fetch(`${API_BASE_URL}/api/auth/logout`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
    });
  } catch {
    // Ignore network errors on logout
  }
}
