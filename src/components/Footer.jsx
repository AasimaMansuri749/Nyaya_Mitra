import React from 'react';
import { Link } from 'react-router-dom';
import { Scale, ExternalLink } from 'lucide-react';

export default function Footer() {
  return (
    <footer className="bg-neutral-heading text-white mt-16">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-10">
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-8 mb-8">
          {/* Brand */}
          <div>
            <div className="flex items-center gap-2 mb-3">
              <div className="w-7 h-7 rounded-lg bg-primary flex items-center justify-center">
                <Scale size={14} className="text-white" />
              </div>
              <span className="font-semibold text-lg">Nyaya <span className="text-primary-300">Mitra</span></span>
            </div>
            <p className="text-sm text-white/70 leading-relaxed">AI-powered cybercrime legal guidance for India</p>
          </div>

          {/* Quick links */}
          <div>
            <h3 className="font-semibold mb-3 text-white/90">Quick Links</h3>
            <ul className="space-y-2 text-sm text-white/70">
              <li><Link to="/ask" className="hover:text-white transition-colors">Ask Nyaya Mitra</Link></li>
              {/* <li><Link to="/report" className="hover:text-white transition-colors">Report Fraud</Link></li> */}
              <li><Link to="/library" className="hover:text-white transition-colors">Legal Library</Link></li>
              <li><Link to="/helplines" className="hover:text-white transition-colors">Helplines</Link></li>
            </ul>
          </div>

          {/* Official portals */}
          <div>
            <h3 className="font-semibold mb-3 text-white/90">Official Portals</h3>
            <ul className="space-y-2 text-sm text-white/70">
              <li>
                <a href="https://cybercrime.gov.in" target="_blank" rel="noopener noreferrer"
                  className="hover:text-white transition-colors flex items-center gap-1">
                  cybercrime.gov.in <ExternalLink size={11} />
                </a>
              </li>
              <li>
                <a href="https://www.rbi.org.in" target="_blank" rel="noopener noreferrer"
                  className="hover:text-white transition-colors flex items-center gap-1">
                  rbi.org.in <ExternalLink size={11} />
                </a>
              </li>
            </ul>
          </div>
        </div>

        <div className="border-t border-white/10 pt-6 flex flex-col sm:flex-row justify-between items-center gap-2 text-xs text-white/50">
          <span>© 2026 Nyaya Mitra. Built for Indian cybercrime victims.</span>
          <span className="text-center">Not legal advice. For informational purposes only.</span>
        </div>
      </div>
    </footer>
  );
}

