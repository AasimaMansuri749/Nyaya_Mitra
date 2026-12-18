/**
 * ProtectedRoute.jsx — Only registered, signed-in users may open the page inside it
 *
 * Used in App.jsx around the Ask Nyaya chat, the Legal Library, the Helplines and the Lawyer Finder pages.
 *   - While the saved session is still being checked with the server we show a short loading message,
 *     so a stale or edited local copy of the user never opens a page by itself.
 *   - A visitor who is not signed in is sent to /login. We remember the page they wanted
 *     (state.from) so Auth.jsx can bring them back to it after they sign in or register.
 *
 * Note: the Helplines and Legal Library content is part of the website itself, so this guard controls who is
 * shown those pages. The chat answers are protected on the server too (POST /api/ask needs the sign-in token).
 */

import React from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function ProtectedRoute({ children }) {
  const { isAuthenticated, isLoading } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return (
      <div className="flex-1 flex items-center justify-center py-20 text-sm text-neutral-muted" role="status">
        Checking your sign-in...
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  return children;
}
