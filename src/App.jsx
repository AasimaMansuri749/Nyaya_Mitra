import React from 'react';
import { BrowserRouter, Routes, Route, useLocation } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import Navbar from './components/Navbar';
import Footer from './components/Footer';

import Home from './pages/Home';
import AskNyaya from './pages/AskNyaya';
import ActionPlan from './pages/ActionPlan';
import LegalLibrary from './pages/LegalLibrary';
import Helplines from './pages/Helplines';
import About from './pages/About';
import Auth from './pages/Auth';

function Layout() {
  const { pathname } = useLocation();
  const hideFooter = pathname === '/ask';

  return (
    <div className="flex flex-col min-h-screen">
      <Navbar />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/ask" element={<AskNyaya />} />
          <Route path="/plan" element={<ActionPlan />} />
          <Route path="/library" element={<LegalLibrary />} />
          <Route path="/helplines" element={<Helplines />} />
          <Route path="/about" element={<About />} />
          <Route path="/login" element={<Auth defaultTab="login" />} />
          <Route path="/register" element={<Auth defaultTab="register" />} />
        </Routes>
      </main>
      {!hideFooter && <Footer />}
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Layout />
      </BrowserRouter>
    </AuthProvider>
  );
}

