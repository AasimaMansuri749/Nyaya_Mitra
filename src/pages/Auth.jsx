/**
 * Auth.jsx — Login & Registration Page
 *
 * This single component handles both Sign In and Registration in one page.
 * It uses a tab switcher to toggle between the two forms.
 *
 * Props:
 *   defaultTab — 'login' (default) | 'register'
 *              Sets which tab is active when the page first loads.
 *              This is passed from App.jsx based on the URL:
 *                /login    → defaultTab="login"
 *                /register → defaultTab="register"
 *
 * Key State groups:
 *   activeTab           — which tab is currently visible ('login' | 'register')
 *   loginIdentifier /
 *   loginPassword       — Login form field values
 *   regName / regEmail /
 *   regPhone / regPassword /
 *   regConfirmPassword  — Registration form field values
 *   errors              — object mapping field names to validation error strings
 *   authError           — server-level error (e.g. wrong password)
 *   authSuccess         — success message shown before redirect
 *   isSubmitting        — true while form is being processed (disables button)
 *   showForgotModal     — controls whether the "Forgot Password" modal is visible
 *
 * Validation:
 *   Both forms validate locally (client-side) before calling AuthContext functions.
 *   Errors are collected into a newErrors object; if it has any keys, submission stops.
 *
 * Flow (Login):
 *   1. User fills email + password → clicks Sign In
 *   2. handleLoginSubmit validates fields
 *   3. Calls login() from AuthContext → if successful, redirects to /ask
 *
 * Flow (Register):
 *   1. User fills all fields → clicks Create Free Account
 *   2. handleRegisterSubmit validates all fields
 *   3. Calls register() from AuthContext → if successful, redirects to /ask
 */

import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import {
  Scale,
  Lock,
  Mail,
  Phone,
  User,
  Eye,
  EyeOff,
  ShieldCheck,
  CheckCircle2,
  AlertCircle,
  ArrowRight,
  HelpCircle,
  X
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Auth({ defaultTab = 'login' }) {
  // Get auth functions and navigate helper
  const { login, register, isAuthenticated, user } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  // ProtectedRoute sends visitors here with the page they wanted; after signing in we take them back to it.
  const redirectTo = location.state?.from?.pathname || '/';
  const cameFromProtectedPage = !!location.state?.from;

  // Read the optional ?tab=login or ?tab=register query parameter from the URL
  const queryTab = new URLSearchParams(location.search).get('tab');

  // activeTab controls which form (login / register) is shown
  const [activeTab, setActiveTab] = useState(queryTab || defaultTab || 'login');

  // Sync tab if the user navigates directly to ?tab=register etc.
  useEffect(() => {
    if (queryTab && (queryTab === 'login' || queryTab === 'register')) {
      setActiveTab(queryTab);
    }
  }, [queryTab]);

  // ── Login form state ──
  const [loginIdentifier, setLoginIdentifier] = useState(''); // email or phone
  const [loginPassword, setLoginPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(true);
  const [showLoginPassword, setShowLoginPassword] = useState(false); // toggle password visibility

  // ── Registration form state ──
  const [regName, setRegName] = useState('');
  const [regEmail, setRegEmail] = useState('');
  const [regPhone, setRegPhone] = useState('');
  const [regPassword, setRegPassword] = useState('');
  const [regConfirmPassword, setRegConfirmPassword] = useState('');
  const [showRegPassword, setShowRegPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [agreeTerms, setAgreeTerms] = useState(false);

  // Wipe every field whenever the active tab changes (and on first mount),
  // so credentials typed earlier never reappear when switching Sign In / Register.
  useEffect(() => {
    setLoginIdentifier('');
    setLoginPassword('');
    setShowLoginPassword(false);
    setRegName('');
    setRegEmail('');
    setRegPhone('');
    setRegPassword('');
    setRegConfirmPassword('');
    setShowRegPassword(false);
    setShowConfirmPassword(false);
    setAgreeTerms(false);
  }, [activeTab]);

  // ── Shared UI state ──
  const [errors, setErrors] = useState({});  // field-level validation errors
  const [authError, setAuthError] = useState('');  // API-level error message
  const [authSuccess, setAuthSuccess] = useState('');  // success message before redirect
  const [isSubmitting, setIsSubmitting] = useState(false); // disables the submit button
  const [showForgotModal, setShowForgotModal] = useState(false); // forgot-password modal
  const [forgotInput, setForgotInput] = useState('');  // email/phone entered in modal
  const [forgotSubmitted, setForgotSubmitted] = useState(false); // shows the "check your email" message

  /**
   * getPasswordStrength(password) — Scores the password from 0–3.
   *
   * Checks:
   *   +1 if at least 8 characters
   *   +1 if contains an uppercase letter
   *   +1 if contains a number
   *   +1 if contains a special character
   *
   * Returns an object: { score, label, color }
   * where score 1 = Weak, 2 = Moderate, 3 = Strong
   */
  function getPasswordStrength(password) {
    if (!password) return { score: 0, label: 'None', color: 'bg-neutral-border' };
    let score = 0;
    if (password.length >= 8) score++; // At least 8 chars
    if (/[A-Z]/.test(password)) score++; // Has uppercase
    if (/[0-9]/.test(password)) score++; // Has a digit
    if (/[^A-Za-z0-9]/.test(password)) score++; // Has special char

    if (score <= 1) return { score: 1, label: 'Weak', color: 'bg-danger' };
    if (score <= 3) return { score: 2, label: 'Moderate', color: 'bg-accent' };
    return { score: 3, label: 'Strong', color: 'bg-primary' };
  }

  // Recalculate password strength whenever the password field changes
  const passwordStrength = getPasswordStrength(regPassword);

  // Form handlers
  const handleLoginSubmit = async (e) => {
    e.preventDefault();
    setAuthError('');
    setAuthSuccess('');

    const newErrors = {};
    if (!loginIdentifier.trim()) {
      newErrors.loginIdentifier = 'Please enter your email address.';
    }
    if (!loginPassword) {
      newErrors.loginPassword = 'Password is required.';
    }

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    setErrors({});
    setIsSubmitting(true);

    try {
      const signedInUser = await login(loginIdentifier, loginPassword);
      setAuthSuccess(`Welcome back, ${signedInUser.name}!`);
      setTimeout(() => {
        navigate(redirectTo, { replace: true });
      }, 700);
    } catch (err) {
      setAuthError(err.message || 'Failed to sign in. Please verify your details.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleRegisterSubmit = async (e) => {
    e.preventDefault();
    setAuthError('');
    setAuthSuccess('');

    const newErrors = {};
    if (!regName.trim()) {
      newErrors.regName = 'Please provide your full name.';
    }
    if (!regEmail.trim() || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(regEmail.trim())) {
      newErrors.regEmail = 'Please provide a valid email address.';
    }
    const cleanPhone = regPhone.replace(/\D/g, '');
    if (!cleanPhone || cleanPhone.length < 10) {
      newErrors.regPhone = 'Please enter a valid 10-digit mobile number.';
    }
    if (!regPassword || regPassword.length < 6) {
      newErrors.regPassword = 'Password must be at least 6 characters long.';
    }
    if (regPassword !== regConfirmPassword) {
      newErrors.regConfirmPassword = 'Passwords do not match.';
    }
    if (!agreeTerms) {
      newErrors.agreeTerms = 'You must agree to the Terms of Legal Guidance & Privacy Policy.';
    }

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    setErrors({});
    setIsSubmitting(true);

    try {
      const registeredUser = await register({
        name: regName,
        email: regEmail,
        phone: regPhone,
        password: regPassword,
      });

      setAuthSuccess(`Account created successfully! Welcome, ${registeredUser.name}.`);
      setTimeout(() => {
        navigate(redirectTo, { replace: true });
      }, 800);
    } catch (err) {
      setAuthError(err.message || 'Registration failed. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-[calc(100vh-120px)] bg-neutral-bg py-8 sm:py-12 px-4 sm:px-6 flex items-center justify-center">
      <div className="w-full max-w-md bg-neutral-surface rounded-2xl p-6 sm:p-8 shadow-card border border-neutral-border animate-fadeIn">

        {/* Header Branding */}
        <div className="text-center mb-6">
          <Link to="/" className="inline-flex items-center gap-2 mb-3 group">
            <div className="w-10 h-10 rounded-xl bg-primary flex items-center justify-center shadow-sm group-hover:bg-primary-600 transition-colors">
              <Scale size={20} className="text-white" />
            </div>
            <span className="font-bold text-2xl text-neutral-heading tracking-tight">
              Nyaya <span className="text-primary">Mitra</span>
            </span>
          </Link>
          <h1 className="text-xl sm:text-2xl font-bold text-neutral-heading tracking-tight">
            {activeTab === 'login' ? 'Sign In to Your Account' : 'Create Your Account'}
          </h1>
          <p className="text-xs sm:text-sm text-neutral-muted mt-1">
            {activeTab === 'login'
              ? 'Access your saved fraud cases & AI legal guidance'
              : 'Get free, confidential AI legal assistance for cybercrime'}
          </p>
        </div>

        {/* Tab switchers */}
        <div className="flex items-center p-1 bg-neutral-bg rounded-xl border border-neutral-border mb-5">
          <button
            type="button"
            onClick={() => {
              setActiveTab('login');
              setAuthError('');
              setAuthSuccess('');
              setErrors({});
            }}
            className={`flex-1 py-2 rounded-lg text-xs sm:text-sm font-semibold transition-all duration-150 flex items-center justify-center gap-2 ${activeTab === 'login'
              ? 'bg-white text-primary shadow-sm border border-neutral-border/60'
              : 'text-neutral-muted hover:text-neutral-body'
              }`}
          >
            <User size={15} />
            Sign In
          </button>

          <button
            type="button"
            onClick={() => {
              setActiveTab('register');
              setAuthError('');
              setAuthSuccess('');
              setErrors({});
            }}
            className={`flex-1 py-2 rounded-lg text-xs sm:text-sm font-semibold transition-all duration-150 flex items-center justify-center gap-2 ${activeTab === 'register'
              ? 'bg-white text-primary shadow-sm border border-neutral-border/60'
              : 'text-neutral-muted hover:text-neutral-body'
              }`}
          >
            <ShieldCheck size={15} />
            Register
          </button>
        </div>

        {/* Shown when a signed-out visitor tried to open the chat, the library or the helplines */}
        {cameFromProtectedPage && !authSuccess && (
          <p className="mb-5 p-3.5 rounded-xl bg-neutral-bg border border-neutral-border text-sm text-neutral-body">
            Please sign in or create a free account to use Ask Nyaya, the Legal Library and the Helplines.
          </p>
        )}

        {/* Error banner */}
        {authError && (
          <div className="mb-5 p-3.5 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm flex items-start gap-2.5 animate-fadeIn">
            <AlertCircle size={18} className="flex-shrink-0 mt-0.5 text-danger" />
            <span className="font-medium">{authError}</span>
          </div>
        )}

        {/* Success banner */}
        {authSuccess && (
          <div className="mb-5 p-3.5 rounded-xl bg-primary-50 border border-primary-200 text-primary-800 text-sm flex items-start gap-2.5 animate-fadeIn">
            <CheckCircle2 size={18} className="flex-shrink-0 mt-0.5 text-primary" />
            <span className="font-medium">{authSuccess}</span>
          </div>
        )}

        {/* LOGIN FORM */}
        {activeTab === 'login' && (
          <form onSubmit={handleLoginSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-semibold text-neutral-heading uppercase tracking-wider mb-1.5">
                Email Address
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-neutral-muted">
                  <Mail size={17} />
                </div>
                <input
                  type="text"
                  name="login-identifier"
                  autoComplete="off"
                  value={loginIdentifier}
                  onChange={(e) => setLoginIdentifier(e.target.value)}
                  placeholder="name@example.com "
                  className={`w-full pl-10 pr-4 py-2.5 rounded-lg border text-sm transition-all focus:outline-none focus:ring-2 ${errors.loginIdentifier
                    ? 'border-danger focus:ring-red-200 bg-red-50/20'
                    : 'border-neutral-border focus:border-primary focus:ring-primary-100 bg-white'
                    }`}
                />
              </div>
              {errors.loginIdentifier && (
                <p className="mt-1 text-xs text-danger font-medium">{errors.loginIdentifier}</p>
              )}
            </div>
            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="block text-xs font-semibold text-neutral-heading uppercase tracking-wider">
                  Password
                </label>
                <button
                  type="button"
                  onClick={() => setShowForgotModal(true)}
                  className="text-xs text-primary hover:text-primary-700 font-medium hover:underline"
                >
                  Forgot password?
                </button>
              </div>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-neutral-muted">
                  <Lock size={17} />
                </div>
                <input
                  type={showLoginPassword ? 'text' : 'password'}
                  name="login-password"
                  autoComplete="new-password"
                  value={loginPassword}
                  onChange={(e) => setLoginPassword(e.target.value)}
                  placeholder="Enter your password"
                  className={`w-full pl-10 pr-11 py-2.5 rounded-lg border text-sm transition-all focus:outline-none focus:ring-2 ${errors.loginPassword
                    ? 'border-danger focus:ring-red-200 bg-red-50/20'
                    : 'border-neutral-border focus:border-primary focus:ring-primary-100 bg-white'
                    }`}
                />
                <button
                  type="button"
                  onClick={() => setShowLoginPassword(!showLoginPassword)}
                  className="absolute inset-y-0 right-0 pr-3.5 flex items-center text-neutral-muted hover:text-neutral-body"
                >
                  {showLoginPassword ? <EyeOff size={17} /> : <Eye size={17} />}
                </button>
              </div>
              {errors.loginPassword && (
                <p className="mt-1 text-xs text-danger font-medium">{errors.loginPassword}</p>
              )}
            </div>

            <div className="flex items-center justify-between pt-1">
              <label className="flex items-center gap-2 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(e) => setRememberMe(e.target.checked)}
                  className="w-4 h-4 rounded text-primary focus:ring-primary border-neutral-border"
                />
                <span className="text-xs text-neutral-body">Keep me signed in</span>
              </label>
            </div>

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full btn-primary mt-2 flex items-center justify-center gap-2 font-semibold shadow-sm"
            >
              {isSubmitting ? (
                <span className="inline-block w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
              ) : (
                <>
                  <span>Sign In</span>
                  <ArrowRight size={17} />
                </>
              )}
            </button>
          </form>
        )}

        {/* REGISTER FORM */}
        {activeTab === 'register' && (
          <form onSubmit={handleRegisterSubmit} className="space-y-3.5">
            {/* Full Name */}
            <div>

              <label className="block text-xs font-semibold text-neutral-heading uppercase tracking-wider mb-1">
                Full Name *
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-neutral-muted">
                  <User size={17} />
                </div>
                <input
                  type="text"
                  name="reg-name"
                  autoComplete="off"
                  value={regName}
                  onChange={(e) => setRegName(e.target.value)}
                  placeholder="e.g. Aakash Sharma"
                  className={`w-full pl-10 pr-4 py-2.5 rounded-lg border text-sm transition-all focus:outline-none focus:ring-2 ${errors.regName
                    ? 'border-danger focus:ring-red-200 bg-red-50/20'
                    : 'border-neutral-border focus:border-primary focus:ring-primary-100 bg-white'
                    }`}
                />
              </div>
              {errors.regName && (
                <p className="mt-1 text-xs text-danger font-medium">{errors.regName}</p>
              )}
            </div>

            {/* Email */}
            <div>
              <label className="block text-xs font-semibold text-neutral-heading uppercase tracking-wider mb-1">
                Email Address *
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-neutral-muted">
                  <Mail size={17} />
                </div>
                <input
                  type="email"
                  name="reg-email"
                  autoComplete="off"
                  value={regEmail}
                  onChange={(e) => setRegEmail(e.target.value)}
                  placeholder="e.g. aakash@example.com"
                  className={`w-full pl-10 pr-4 py-2.5 rounded-lg border text-sm transition-all focus:outline-none focus:ring-2 ${errors.regEmail
                    ? 'border-danger focus:ring-red-200 bg-red-50/20'
                    : 'border-neutral-border focus:border-primary focus:ring-primary-100 bg-white'
                    }`}
                />
              </div>
              {errors.regEmail && (
                <p className="mt-1 text-xs text-danger font-medium">{errors.regEmail}</p>
              )}
            </div>

            {/* Mobile Number */}
            <div>
              <label className="block text-xs font-semibold text-neutral-heading uppercase tracking-wider mb-1">
                Mobile Number *
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-neutral-muted">
                  <Phone size={17} />
                </div>
                <input
                  type="tel"
                  name="reg-phone"
                  autoComplete="off"
                  value={regPhone}
                  onChange={(e) => setRegPhone(e.target.value)}
                  placeholder="e.g. 9876543210"
                  className={`w-full pl-10 pr-4 py-2.5 rounded-lg border text-sm transition-all focus:outline-none focus:ring-2 ${errors.regPhone
                    ? 'border-danger focus:ring-red-200 bg-red-50/20'
                    : 'border-neutral-border focus:border-primary focus:ring-primary-100 bg-white'
                    }`}
                />
              </div>
              {errors.regPhone && (
                <p className="mt-1 text-xs text-danger font-medium">{errors.regPhone}</p>
              )}
            </div>

            {/* Password */}
            <div>
              <label className="block text-xs font-semibold text-neutral-heading uppercase tracking-wider mb-1">
                Password *
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-neutral-muted">
                  <Lock size={17} />
                </div>
                <input
                  type={showRegPassword ? 'text' : 'password'}
                  name="reg-password"
                  autoComplete="new-password"
                  value={regPassword}
                  onChange={(e) => setRegPassword(e.target.value)}
                  placeholder="Enter your password"
                  className={`w-full pl-10 pr-10 py-2.5 rounded-lg border text-sm transition-all focus:outline-none focus:ring-2 ${errors.regPassword
                    ? 'border-danger focus:ring-red-200 bg-red-50/20'
                    : 'border-neutral-border focus:border-primary focus:ring-primary-100 bg-white'
                    }`}
                />
                <button
                  type="button"
                  onClick={() => setShowRegPassword(!showRegPassword)}
                  className="absolute inset-y-0 right-0 pr-3 flex items-center text-neutral-muted hover:text-neutral-body"
                >
                  {showRegPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            {/* Confirm Password */}
            <div>
              <label className="block text-xs font-semibold text-neutral-heading uppercase tracking-wider mb-1">
                Confirm Password *
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-neutral-muted">
                  <Lock size={17} />
                </div>
                <input
                  type={showConfirmPassword ? 'text' : 'password'}
                  name="reg-confirm-password"
                  autoComplete="new-password"
                  value={regConfirmPassword}
                  onChange={(e) => setRegConfirmPassword(e.target.value)}
                  placeholder="Re-enter your password"
                  className={`w-full pl-10 pr-10 py-2.5 rounded-lg border text-sm transition-all focus:outline-none focus:ring-2 ${errors.regConfirmPassword
                    ? 'border-danger focus:ring-red-200 bg-red-50/20'
                    : 'border-neutral-border focus:border-primary focus:ring-primary-100 bg-white'
                    }`}
                />
                <button
                  type="button"
                  onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                  className="absolute inset-y-0 right-0 pr-3 flex items-center text-neutral-muted hover:text-neutral-body"
                >
                  {showConfirmPassword ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            {/* Password strength meter */}
            {regPassword && (
              <div className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-neutral-muted">Password Strength:</span>
                  <span className="font-semibold text-neutral-heading">{passwordStrength.label}</span>
                </div>
                <div className="h-1.5 w-full bg-neutral-border rounded-full overflow-hidden flex gap-1">
                  <div className={`h-full flex-1 rounded-full ${passwordStrength.score >= 1 ? passwordStrength.color : 'bg-transparent'}`} />
                  <div className={`h-full flex-1 rounded-full ${passwordStrength.score >= 2 ? passwordStrength.color : 'bg-transparent'}`} />
                  <div className={`h-full flex-1 rounded-full ${passwordStrength.score >= 3 ? passwordStrength.color : 'bg-transparent'}`} />
                </div>
              </div>
            )}

            {(errors.regPassword || errors.regConfirmPassword) && (
              <p className="text-xs text-danger font-medium">
                {errors.regPassword || errors.regConfirmPassword}
              </p>
            )}

            {/* Terms */}
            <div>
              <label className="flex items-start gap-2 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={agreeTerms}
                  onChange={(e) => setAgreeTerms(e.target.checked)}
                  className="w-4 h-4 mt-0.5 rounded text-primary focus:ring-primary border-neutral-border"
                />
                <span className="text-xs text-neutral-body leading-relaxed">
                  I agree to the Terms of Legal Guidance &amp; Privacy Policy.
                </span>
              </label>
              {errors.agreeTerms && (
                <p className="mt-1 text-xs text-danger font-medium">{errors.agreeTerms}</p>
              )}
            </div>

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full btn-primary mt-2 flex items-center justify-center gap-2 font-semibold shadow-sm"
            >
              {isSubmitting ? (
                <span className="inline-block w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
              ) : (
                <>
                  <span>Create Free Account</span>
                  <ArrowRight size={17} />
                </>
              )}
            </button>
          </form>
        )}

        {/* Bottom Switch Tab Footer */}
        <div className="pt-5 mt-5 border-t border-neutral-border text-center text-sm text-neutral-body">
          {activeTab === 'login' ? (
            <p>
              Don't have an account?{' '}
              <button
                type="button"
                onClick={() => {
                  setActiveTab('register');
                  setAuthError('');
                  setAuthSuccess('');
                  setErrors({});
                }}
                className="text-primary hover:text-primary-700 font-bold hover:underline ml-1"
              >
                Register
              </button>
            </p>
          ) : (
            <p>
              Already have an account?{' '}
              <button
                type="button"
                onClick={() => {
                  setActiveTab('login');
                  setAuthError('');
                  setAuthSuccess('');
                  setErrors({});
                }}
                className="text-primary hover:text-primary-700 font-bold hover:underline ml-1"
              >
                Sign In
              </button>
            </p>
          )}
        </div>
      </div>

      {/* Forgot Password Modal */}
      {showForgotModal && (
        <div className="fixed inset-0 z-50 bg-black/50 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl p-6 max-w-md w-full shadow-2xl border border-neutral-border relative animate-fadeIn">
            <button
              onClick={() => {
                setShowForgotModal(false);
                setForgotSubmitted(false);
                setForgotInput('');
              }}
              className="absolute top-4 right-4 p-1.5 rounded-lg text-neutral-muted hover:text-neutral-body hover:bg-neutral-bg"
            >
              <X size={20} />
            </button>

            <div className="flex items-center gap-3 mb-4">
              <div className="w-10 h-10 rounded-xl bg-primary-50 text-primary flex items-center justify-center">
                <HelpCircle size={22} />
              </div>
              <div>
                <h3 className="text-lg font-bold text-neutral-heading">Account Recovery</h3>
                <p className="text-xs text-neutral-muted">Reset your password or recover case records</p>
              </div>
            </div>

            {forgotSubmitted ? (
              <div className="space-y-4">
                <div className="p-3.5 rounded-xl bg-primary-50 border border-primary-200 text-primary-800 text-xs leading-relaxed">
                  <CheckCircle2 size={16} className="inline mr-1.5 text-primary mb-0.5" />
                  If an account is associated with <strong>{forgotInput}</strong>, a recovery link with one-time verification OTP has been generated.
                </div>
                <p className="text-xs text-neutral-muted">
                  Note: For security reasons in cyber fraud cases, case files are also retrievable directly via your official police complaint acknowledgment number.
                </p>
                <button
                  onClick={() => setShowForgotModal(false)}
                  className="w-full btn-primary"
                >
                  Close
                </button>
              </div>
            ) : (
              <div className="space-y-4">
                <p className="text-xs text-neutral-body leading-relaxed">
                  Enter your registered email address.
                </p>
                <div>
                  <input
                    type="text"
                    value={forgotInput}
                    onChange={(e) => setForgotInput(e.target.value)}
                    placeholder="Enter    email or mobile number"
                    className="w-full px-3.5 py-2.5 rounded-lg border border-neutral-border text-sm focus:border-primary focus:ring-2 focus:ring-primary-100"
                  />
                </div>
                <div className="flex gap-2">
                  <button
                    type="button"
                    onClick={() => setShowForgotModal(false)}
                    className="flex-1 btn-secondary"
                  >
                    Cancel
                  </button>
                  <button
                    type="button"
                    disabled={!forgotInput.trim()}
                    onClick={() => setForgotSubmitted(true)}
                    className="flex-1 btn-primary disabled:opacity-50"
                  >
                    Send Recovery OTP
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}


