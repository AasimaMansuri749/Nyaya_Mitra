/**
 * Navbar.jsx — Top Navigation Bar
 *
 * This is the persistent header that appears on every page.
 * It includes:
 *   - An emergency helpline strip at the very top
 *   - The app logo (links to home)
 *   - Desktop navigation links (hidden on small screens)
 *   - A user auth section: shows Sign In button OR user avatar + dropdown
 *   - A hamburger menu button for mobile screens
 *   - A slide-down mobile menu (shown when the hamburger is clicked)
 *
 * State used:
 *   open        — whether the mobile menu is visible
 *   userMenuOpen— whether the user avatar dropdown is open
 *
 * Key concepts:
 *   useRef     — keeps a reference to a DOM element (for "click outside" detection)
 *   useEffect  — runs code when the component mounts / updates
 *   useAuth    — our custom hook that returns the current user & auth functions
 *   useNavigate— lets us programmatically navigate to a different page
 */

import React, { useState, useRef, useEffect } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { Scale, Menu, X, Phone, User, LogOut, ChevronDown, ShieldCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext'; // Custom hook — provides user & auth functions

/**
 * NAV_LINKS — The list of pages shown in the navigation bar.
 * Each entry has:
 *   to    — the URL path (used by React Router)
 *   label — the text displayed in the nav
 *
 * Defined outside the component so it is not re-created on every render.
 */
const NAV_LINKS = [
  { to: '/',         label: 'Home' },
  { to: '/ask',      label: 'Ask Nyaya Mitra' },
  { to: '/library',  label: 'Legal Library' },
  { to: '/helplines',label: 'Helplines' },
  { to: '/lawyers',  label: 'Lawyers' },
  { to: '/about',    label: 'About' },
];

export default function Navbar() {
  // Destructure values from AuthContext:
  //   user           — the logged-in user object (null if not logged in)
  //   isAuthenticated— true if a user is logged in
  //   logout         — function to sign the user out
  const { user, isAuthenticated, logout } = useAuth();

  // useNavigate lets us redirect the user to another page in code
  const navigate = useNavigate();

  // open        — controls whether the mobile hamburger menu is shown
  const [open, setOpen] = useState(false);

  // userMenuOpen— controls whether the desktop user avatar dropdown is visible
  const [userMenuOpen, setUserMenuOpen] = useState(false);

  // dropdownRef — a reference to the dropdown DOM node so we can detect
  //              clicks that happen OUTSIDE of it and close the menu
  const dropdownRef = useRef(null);

  /**
   * useEffect with "click outside" logic:
   * - Adds a global mousedown listener when the component mounts.
   * - If the user clicks anywhere outside the dropdown div, it closes it.
   * - Returns a cleanup function to remove the listener when the component unmounts.
   *   (This prevents memory leaks.)
   */
  useEffect(() => {
    function handleClickOutside(e) {
      // dropdownRef.current.contains(e.target) checks if the click was INSIDE the dropdown
      if (dropdownRef.current && !dropdownRef.current.contains(e.target)) {
        setUserMenuOpen(false); // Close the dropdown
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    // Cleanup: remove the listener when this component is removed from the page
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []); // Empty dependency array — runs once on mount

  /**
   * handleLogout — signs out the current user:
   *   1. Calls logout() from AuthContext (clears user from localStorage)
   *   2. Closes the user dropdown menu
   *   3. Redirects to the home page
   */
  const handleLogout = () => {
    logout();
    setUserMenuOpen(false);
    navigate('/');
  };

  return (
    <header className="sticky top-0 z-50 bg-white border-b border-neutral-border shadow-soft">
      {/* Emergency strip */}
      <div className="bg-accent text-white text-center py-1.5 px-4 text-sm font-medium">
        <Phone size={13} className="inline mr-1.5 mb-0.5" />
        National Cybercrime Helpline:{' '}
        <a href="tel:1930" className="font-bold underline underline-offset-2">1930</a>
        {' '}— Available 24×7
      </div>

      <nav className="max-w-6xl mx-auto px-4 sm:px-6">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-2.5 group">
            <div className="w-9 h-9 rounded-xl bg-primary flex items-center justify-center shadow-sm group-hover:bg-primary-600 transition-colors">
              <Scale size={19} className="text-white" />
            </div>
            <div className="flex flex-col">
              <span className="font-bold text-xl text-neutral-heading tracking-tight leading-none">
                Nyaya <span className="text-primary">Mitra</span>
              </span>
              <span className="text-[10px] text-neutral-muted font-medium tracking-wide uppercase">Legal AI Assistance</span>
            </div>
          </Link>

          {/* Desktop nav */}
          <div className="hidden lg:flex items-center gap-1">
            {NAV_LINKS.map(({ to, label }) => (
              <NavLink
                key={to}
                to={to}
                end={to === '/'}
                className={({ isActive }) =>
                  `px-3 py-2 rounded-lg text-sm font-medium transition-colors duration-150 ${isActive
                    ? 'bg-primary-50 text-primary font-semibold'
                    : 'text-neutral-body hover:bg-neutral-bg hover:text-primary'
                  }`
                }
              >
                {label}
              </NavLink>
            ))}
          </div>

          {/* Right: Auth + hamburger */}
          <div className="flex items-center gap-2.5 sm:gap-3">
            {/* User Auth controls */}
            {isAuthenticated ? (
              <div className="relative" ref={dropdownRef}>
                <button
                  type="button"
                  onClick={() => setUserMenuOpen(!userMenuOpen)}
                  className="flex items-center gap-2 py-1.5 px-2.5 sm:px-3 rounded-xl border border-neutral-border bg-neutral-bg hover:bg-white transition-all text-neutral-heading text-sm font-medium focus:outline-none focus:ring-2 focus:ring-primary-200"
                >
                  <div className="w-7 h-7 rounded-lg bg-primary text-white flex items-center justify-center font-bold text-xs">
                    {user?.name?.charAt(0)?.toUpperCase() || 'U'}
                  </div>
                  <span className="hidden sm:inline max-w-[110px] truncate text-xs font-semibold">
                    {user?.name || 'Citizen'}
                  </span>
                  <ChevronDown size={14} className="text-neutral-muted" />
                </button>

                {/* Dropdown Menu */}
                {userMenuOpen && (
                  <div className="absolute right-0 mt-2 w-56 bg-white rounded-xl shadow-xl border border-neutral-border py-2 z-50 animate-fadeIn">
                    <div className="px-4 py-2 border-b border-neutral-border">
                      <p className="text-xs font-bold text-neutral-heading truncate">{user?.name}</p>
                      <p className="text-[11px] text-neutral-muted truncate">{user?.email || user?.phone}</p>
                      <div className="mt-1 inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-primary-50 text-[10px] font-semibold text-primary">
                        <ShieldCheck size={11} />
                        <span>Verified Citizen</span>
                      </div>
                    </div>

                    <div className="py-1">
                      <Link
                        to="/ask"
                        onClick={() => setUserMenuOpen(false)}
                        className="block px-4 py-2 text-xs text-neutral-body hover:bg-neutral-bg hover:text-primary"
                      >
                        AI Legal Advisor
                      </Link>
                    </div>

                    <div className="border-t border-neutral-border pt-1">
                      <button
                        type="button"
                        onClick={handleLogout}
                        className="w-full text-left px-4 py-2 text-xs text-danger hover:bg-red-50 flex items-center gap-2 font-medium"
                      >
                        <LogOut size={14} />
                        <span>Sign Out</span>
                      </button>
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <div className="flex items-center gap-1.5">
                <Link
                  to="/login"
                  className="inline-flex items-center gap-1.5 text-xs sm:text-sm font-semibold px-3 sm:px-3.5 py-2 rounded-lg bg-primary text-white hover:bg-primary-600 transition-colors shadow-sm"
                >
                  <User size={15} />
                  <span>Sign In</span>
                </Link>
              </div>
            )}

            <button
              className="lg:hidden p-2 rounded-lg text-neutral-body hover:bg-neutral-bg"
              onClick={() => setOpen(!open)}
              aria-label="Toggle menu"
            >
              {open ? <X size={22} /> : <Menu size={22} />}
            </button>
          </div>
        </div>

        {/* Mobile menu */}
        {open && (
          <div className="lg:hidden py-3 border-t border-neutral-border">
            {isAuthenticated ? (
              <div className="mb-3 p-3 bg-primary-50/50 rounded-xl border border-primary/20 flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <div className="w-8 h-8 rounded-lg bg-primary text-white flex items-center justify-center font-bold text-xs">
                    {user?.name?.charAt(0)?.toUpperCase() || 'U'}
                  </div>
                  <div>
                    <p className="text-xs font-bold text-neutral-heading">{user?.name}</p>
                    <p className="text-[11px] text-neutral-muted">{user?.email || user?.phone}</p>
                  </div>
                </div>
                <button
                  onClick={() => {
                    setOpen(false);
                    handleLogout();
                  }}
                  className="text-xs text-danger font-semibold flex items-center gap-1 p-1.5 rounded hover:bg-red-100/50"
                >
                  <LogOut size={14} />
                  Sign Out
                </button>
              </div>
            ) : (
              <div className="mb-3 grid grid-cols-2 gap-2">
                <Link
                  to="/login"
                  onClick={() => setOpen(false)}
                  className="text-center py-2.5 px-3 rounded-lg bg-primary text-white text-xs font-semibold"
                >
                  Sign In
                </Link>
                <Link
                  to="/register"
                  onClick={() => setOpen(false)}
                  className="text-center py-2.5 px-3 rounded-lg border border-primary text-primary text-xs font-semibold hover:bg-primary-50"
                >
                  Register
                </Link>
              </div>
            )}

            {NAV_LINKS.map(({ to, label }) => (
              <NavLink
                key={to}
                to={to}
                end={to === '/'}
                onClick={() => setOpen(false)}
                className={({ isActive }) =>
                  `block px-4 py-3 rounded-lg text-base font-medium mb-1 transition-colors ${isActive
                    ? 'bg-primary-50 text-primary font-semibold'
                    : 'text-neutral-body hover:bg-neutral-bg'
                  }`
                }
              >
                {label}
              </NavLink>
            ))}
          </div>
        )}
      </nav>
    </header>
  );
}


