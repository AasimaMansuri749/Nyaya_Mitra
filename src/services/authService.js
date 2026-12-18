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
    // FastAPI returns `detail` as a string for HTTPException and as an array for validation errors
    const detail = Array.isArray(data.detail)
      ? data.detail.map((d) => `${(d.loc || []).slice(1).join('.')}: ${d.msg}`).join('; ')
      : data.detail;
    throw new Error(
      detail || data.message || 'An unexpected error occurred. Please check the backend connection.'
    );
  }
  return data;
}

/**
 * fetch wrapper that turns network failures into a readable message.
 */
async function request(path, body) {
  try {
    return await fetch(`${API_BASE_URL}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
  } catch {
    throw new Error('Cannot reach the server. Please make sure the backend is running and try again.');
  }
}

/**
 * Register a new user in MySQL via FastAPI.
 */
export async function apiRegister({ name, email, phone, password }) {
  const response = await request('/api/auth/register', {
    full_name: name.trim(),
    email: email.trim(),
    phone_number: phone ? phone.trim() : null,
    password,
  });

  return handleResponse(response);
}

/**
 * Sign in an existing user with email or phone number.
 */
export async function apiLogin({ identifier, password }) {
  const response = await request('/api/auth/login', {
    identifier: identifier.trim(),
    password,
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
