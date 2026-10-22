/**
 * Footer.jsx — Site-wide Footer Component
 *
 * Displayed at the bottom of every page EXCEPT the /ask chat page.
 * It contains three columns:
 *   1. Brand — logo and tagline
 *   2. Quick Links — internal navigation links (react-router <Link>)
 *   3. Official Portals — external government links (open in a new tab)
 *
 * Icons used:
 *   Scale       — justice/law icon from the lucide-react library
 *   ExternalLink— small arrow icon that signals a link opens externally
 */

import React from 'react';
// Link     — React Router component for navigating to internal pages
import { Link } from 'react-router-dom';
// Icons from the lucide-react icon library
import { Scale, ExternalLink } from 'lucide-react';

/**
 * Footer renders a dark footer with three sections and a copyright strip.
 * It takes no props — all content is hard-coded inside.
 */
export default function Footer() {
  return (
    // <footer> is a semantic HTML5 tag that tells browsers this is the footer
    <footer className="bg-neutral-heading text-white mt-16">

      {/* Centered container with responsive horizontal padding */}
      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-10">

        {/* 3-column grid: 1 column on mobile, 3 columns on sm+ screens */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-8 mb-8">

          {/* ── Column 1: Brand / Logo ── */}
          <div>
            {/* Logo row: icon + app name */}
            <div className="flex items-center gap-2 mb-3">
              <div className="w-7 h-7 rounded-lg bg-primary flex items-center justify-center">
                <Scale size={14} className="text-white" />
              </div>
              <span className="font-semibold text-lg">
                Nyaya <span className="text-primary-300">Mitra</span>
              </span>
            </div>
            {/* Short tagline below the logo */}
            <p className="text-sm text-white/70 leading-relaxed">
              AI-powered cybercrime legal guidance for India
            </p>
          </div>

          {/* ── Column 2: Quick Links (internal pages) ── */}
          <div>
            <h3 className="font-semibold mb-3 text-white/90">Quick Links</h3>
            <ul className="space-y-2 text-sm text-white/70">
              {/* <Link to="..."> navigates without a full page reload */}
              <li><Link to="/ask" className="hover:text-white transition-colors">Ask Nyaya Mitra</Link></li>
              {/* Report Fraud link is commented out (feature not yet ready) */}
              {/* <li><Link to="/report" className="hover:text-white transition-colors">Report Fraud</Link></li> */}
              <li><Link to="/library" className="hover:text-white transition-colors">Legal Library</Link></li>
              <li><Link to="/helplines" className="hover:text-white transition-colors">Helplines</Link></li>
            </ul>
          </div>
        </div>

        {/* ── Bottom bar: copyright + disclaimer ── */}
        <div className="border-t border-white/10 pt-6 flex flex-col sm:flex-row justify-between items-center gap-2 text-xs text-white/50">
          <span>&copy; 2026 Nyaya Mitra. Built for Indian cybercrime victims.</span>
          <span className="text-center">Not legal advice. For informational purposes only.</span>
        </div>
      </div>
    </footer>
  );
}
