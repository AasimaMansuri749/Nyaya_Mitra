import React from 'react';
import { Outlet } from 'react-router-dom';

const MainLayout = () => {
  return (
    <div className="main-layout flex h-screen bg-gray-100 overflow-hidden">
      {/* Sidebar navigation */}
      <aside className="w-64 bg-slate-900 text-white flex flex-col">
        <div className="p-4 text-xl font-bold border-b border-slate-800">
          NyayaAI
        </div>
        <nav className="flex-1 p-4 space-y-2">
          {/* Navigation Links can be added here */}
          <div className="text-gray-400 text-sm">Navigation</div>
        </nav>
        <footer className="p-4 border-t border-slate-800 text-sm text-gray-400">
          Logged in as User
        </footer>
      </aside>

      {/* Main content area */}
      <main className="flex-1 flex flex-col overflow-hidden">
        <header className="bg-white border-b border-gray-200 p-4">
          <h2 className="text-lg font-semibold text-gray-800">Legal Assistant</h2>
        </header>
        <section className="flex-1 overflow-y-auto p-6">
          <Outlet />
        </section>
      </main>
    </div>
  );
};

export default MainLayout;
