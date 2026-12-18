/**
 * App.jsx — Root Component & Routing Setup
 *
 * This file does two important things:
 *   1. Wraps the entire app in <AuthProvider> so that login/logout state
 *      is available everywhere (like a global store for user info).
 *   2. Sets up <BrowserRouter> for client-side navigation (URL changes
 *      without full page reloads).
 *
 * The inner <Layout> component decides which page to show based on the URL,
 * and also controls whether the Footer is visible on a given page.
 */

import React from 'react';
// BrowserRouter  — enables URL-based navigation
// Routes / Route — maps a URL path to a specific page component
// useLocation    — lets us read the current URL path
import { BrowserRouter, Routes, Route, useLocation } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext'; // Provides login/logout state to all children
import Navbar from './components/Navbar';             // Top navigation bar (shown on every page)
import Footer from './components/Footer';             // Bottom footer (hidden on the /ask chat page)
import ProtectedRoute from './components/ProtectedRoute'; // Sends visitors who are not signed in to /login
import AuthGate from './components/AuthGate';             // "Please sign in" popup when a signed-out visitor clicks a protected link

// Page-level components — each one represents a full page/screen
import Home from './pages/Home';
import AskNyaya from './pages/AskNyaya';
import ActionPlan from './pages/ActionPlan';
import LegalLibrary from './pages/LegalLibrary';
import Helplines from './pages/Helplines';
import LawyerFinder from './pages/LawyerFinder';
import About from './pages/About';
import Auth from './pages/Auth';

/**
 * Layout — Shared page shell (Navbar + Page content + Footer)
 *
 * This component is rendered for every URL. It:
 *   - Always shows the Navbar at the top
 *   - Renders the correct page component in the middle based on the URL
 *   - Shows the Footer at the bottom UNLESS we are on the /ask (chat) page,
 *     where the footer would get in the way of the chat input.
 */
function Layout() {
  // useLocation gives us the current URL path, e.g. '/ask' or '/about'
  const { pathname } = useLocation();

  // Hide footer on the chat page so the input bar stays at the bottom
  const hideFooter = pathname === '/ask';

  return (
    // flex flex-col min-h-screen — makes the page fill the full screen height.
    // On the chat page the shell is exactly one screen tall (no page scroll), so the
    // chat fills whatever space is left below the Navbar and its input stays visible.
    <div className={`flex flex-col ${hideFooter ? 'h-screen supports-[height:100dvh]:h-dvh overflow-hidden' : 'min-h-screen'}`}>
      {/* Top navigation bar — always visible */}
      <Navbar />

      {/* Popup that asks a signed-out visitor to sign in (stays on the current page) */}
      <AuthGate />

      {/* Main content area — grows to fill remaining space (flex-1) */}
      <main className={`flex-1 ${hideFooter ? 'min-h-0 flex flex-col' : ''}`}>
        {/* Routes renders only the first <Route> whose path matches the URL */}
        <Routes>
          <Route path="/"          element={<Home />} />
          {/* The chat, the Legal Library and the Helplines are for registered users only */}
          <Route path="/ask"       element={<ProtectedRoute><AskNyaya /></ProtectedRoute>} />
          <Route path="/plan"      element={<ActionPlan />} />
          <Route path="/library"   element={<ProtectedRoute><LegalLibrary /></ProtectedRoute>} />
          <Route path="/helplines" element={<ProtectedRoute><Helplines /></ProtectedRoute>} />
          <Route path="/lawyers"   element={<ProtectedRoute><LawyerFinder /></ProtectedRoute>} />
          <Route path="/about"     element={<About />} />
          {/* Both /login and /register use the same Auth component;  */}
          {/* defaultTab tells it which tab to open first */}
          <Route path="/login"     element={<Auth defaultTab="login" />} />
          <Route path="/register"  element={<Auth defaultTab="register" />} />
        </Routes>
      </main>

      {/* Show the footer on every page EXCEPT the /ask chat page */}
      {!hideFooter && <Footer />}
    </div>
  );
}

/**
 * App — The root component
 *
 * Wraps everything in:
 *   <AuthProvider>  — makes user login state available everywhere
 *   <BrowserRouter> — enables React Router navigation
 */
export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Layout />
      </BrowserRouter>
    </AuthProvider>
  );
}

