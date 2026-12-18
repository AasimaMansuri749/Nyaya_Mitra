/**
 * AuthGate.jsx — "Please sign in" popup for visitors who are not signed in
 *
 * When a signed-out visitor clicks a link to the Ask Nyaya chat, the Legal Library, the Helplines or the Lawyer Finder, they stay on
 * the page they are on (for example Home) and a popup explains that they need an account, with Sign In and
 * Create account buttons. After signing in, Auth.jsx brings them to the page they asked for.
 *
 * How it works: one click listener on the whole document catches clicks on links to those pages, so every link on
 * every page is covered without changing each one. It only calls preventDefault(): React Router then does not
 * navigate, and the link's own onClick (such as closing the mobile menu) still runs.
 *
 * ProtectedRoute (App.jsx) is the second layer for visits that are not clicks on a link: a typed address, a
 * refresh, or a link opened in a new tab. Those go to /login.
 */

import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Lock, X } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

// Pages for registered users only, and how the popup names them. Keep in sync with the routes in App.jsx.
const PROTECTED_PAGES = {
  '/ask': 'Ask Nyaya, the AI legal assistant',
  '/library': 'the Legal Library',
  '/helplines': 'the Helplines directory',
  '/lawyers': 'the Lawyer Finder',
};

// The protected path a click on this link would open, or null for any other link.
function protectedPathOf(event) {
  if (event.defaultPrevented || event.button !== 0) return null;
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return null; // new tab / window: ProtectedRoute handles it
  const anchor = event.target instanceof Element ? event.target.closest('a[href]') : null;
  if (!anchor || (anchor.target && anchor.target !== '_self') || anchor.hasAttribute('download')) return null;
  const url = new URL(anchor.href, window.location.href);
  if (url.origin !== window.location.origin) return null;
  const path = url.pathname.replace(/\/+$/, '') || '/';
  return PROTECTED_PAGES[path] ? path : null;
}

export default function AuthGate() {
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [blockedPath, setBlockedPath] = useState(null); // the page the visitor tried to open

  // Catch clicks on links to protected pages while signed out (capture phase: runs before React Router's own handler)
  useEffect(() => {
    if (isAuthenticated) return undefined;
    const onClick = (event) => {
      const path = protectedPathOf(event);
      if (!path) return;
      event.preventDefault();
      setBlockedPath(path);
    };
    document.addEventListener('click', onClick, true);
    return () => document.removeEventListener('click', onClick, true);
  }, [isAuthenticated]);

  // Close the popup with the Escape key
  useEffect(() => {
    if (!blockedPath) return undefined;
    const onKeyDown = (event) => {
      if (event.key === 'Escape') setBlockedPath(null);
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  }, [blockedPath]);

  if (!blockedPath || isAuthenticated) return null;

  // Go to the sign-in or register page and remember where the visitor wanted to go
  const goTo = (page) => {
    const from = { pathname: blockedPath };
    setBlockedPath(null);
    navigate(page, { state: { from } });
  };

  return (
    <div
      className="fixed inset-0 z-[60] flex items-center justify-center px-4 bg-black/40"
      onMouseDown={() => setBlockedPath(null)}
      role="presentation"
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="signin-prompt-title"
        aria-describedby="signin-prompt-text"
        className="relative w-full max-w-sm bg-white rounded-2xl p-6 shadow-xl border border-neutral-border animate-fadeIn"
        onMouseDown={(event) => event.stopPropagation()}
      >
        <button
          type="button"
          onClick={() => setBlockedPath(null)}
          className="absolute top-3 right-3 p-1.5 rounded-lg text-neutral-muted hover:bg-neutral-bg hover:text-neutral-heading"
          aria-label="Close"
        >
          <X size={18} />
        </button>

        <div className="w-11 h-11 rounded-xl bg-primary-50 text-primary flex items-center justify-center mb-4">
          <Lock size={20} />
        </div>

        <h2 id="signin-prompt-title" className="text-lg font-bold text-neutral-heading">
          Sign in to continue
        </h2>
        <p id="signin-prompt-text" className="mt-1.5 text-sm text-neutral-body">
          To use {PROTECTED_PAGES[blockedPath]}, please sign in. New here? Create a free account, it takes less than a
          minute.
        </p>

        <div className="mt-5 grid grid-cols-2 gap-2.5">
          <button
            type="button"
            autoFocus
            onClick={() => goTo('/login')}
            className="py-2.5 rounded-lg bg-primary text-white text-sm font-semibold hover:bg-primary-600 transition-colors"
          >
            Sign In
          </button>
          <button
            type="button"
            onClick={() => goTo('/register')}
            className="py-2.5 rounded-lg border border-primary text-primary text-sm font-semibold hover:bg-primary-50 transition-colors"
          >
            Create account
          </button>
        </div>

        <button
          type="button"
          onClick={() => setBlockedPath(null)}
          className="mt-3 w-full text-center text-xs text-neutral-muted hover:text-neutral-heading"
        >
          Not now
        </button>
      </div>
    </div>
  );
}
