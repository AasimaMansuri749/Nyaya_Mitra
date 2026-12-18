/**
 * LawyerFinder.jsx — Cyber-crime lawyers in the visitor's city
 *
 * Registered users only (ProtectedRoute in App.jsx; the server also needs the sign-in token).
 * Asks the browser for its position once, then calls GET /api/lawyers/nearby. The server finds the city from the
 * coordinates and returns { city, source, lawyers: [{ name, profile_url, address, rating, reviews, experience,
 * speciality, practice_areas, courts }] }. Each card links to the lawyer's profile, where contact details are.
 */

import React, { useEffect, useState } from 'react';
import { ExternalLink, LocateFixed, MapPin, Star } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';
const PROFILE_HOST = 'https://lawrato.com';

// Only http(s) links are shown, whatever the scraped page contained.
function profileLink(href) {
  try {
    const url = new URL(href, PROFILE_HOST);
    return url.protocol === 'https:' || url.protocol === 'http:' ? url.href : null;
  } catch {
    return null;
  }
}

// "Adv. Brijendra Singh" -> "BS" for the avatar circle (the title is skipped).
function initials(name) {
  const words = name.replace(/^Adv\.?\s+/i, '').split(/\s+/).filter(Boolean);
  return ((words[0]?.[0] ?? '') + (words.length > 1 ? words[words.length - 1][0] : '')).toUpperCase() || '?';
}

export default function LawyerFinder() {
  const { token, logout } = useAuth();
  const [result, setResult] = useState(null); // { city, source, lawyers }
  const [status, setStatus] = useState('locating'); // locating | loading | done | error
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    const fail = (message) => {
      if (cancelled) return;
      setError(message);
      setStatus('error');
    };

    if (!navigator.geolocation) {
      fail('Your browser does not support location.');
      return undefined;
    }

    navigator.geolocation.getCurrentPosition(
      async ({ coords }) => {
        if (cancelled) return;
        setStatus('loading');
        try {
          const res = await fetch(
            `${API_BASE_URL}/api/lawyers/nearby?lat=${coords.latitude}&lon=${coords.longitude}&limit=5`,
            { headers: token ? { Authorization: `Bearer ${token}` } : {} }
          );
          if (res.status === 401) {
            // Expired sign-in: log out, and ProtectedRoute sends the user to the sign-in page.
            logout();
            return;
          }
          if (!res.ok) {
            const data = await res.json().catch(() => ({}));
            throw new Error(typeof data.detail === 'string' ? data.detail : 'Could not load lawyers. Please try again.');
          }
          const data = await res.json();
          if (cancelled) return;
          setResult(data);
          setStatus('done');
        } catch (err) {
          fail(err instanceof TypeError ? 'Cannot reach the Nyaya Mitra server. Please check that the backend is running.' : err.message);
        }
      },
      () => fail('Location permission was denied. Allow location access in your browser and reload.'),
      { timeout: 10000 }
    );

    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps -- look up once per visit; the token does not change the search
  }, []);

  const lawyers = result?.lawyers ?? [];

  return (
    <div className="nm-lawyers bg-nm-bg font-nm text-nm-base text-nm-text">
      <section className="bg-gradient-to-br from-primary-900 via-primary-800 to-primary-700 text-white py-nm-8 px-nm-6">
        <div className="max-w-nm-wide mx-auto">
          <h1 className="text-nm-title font-semibold text-white">Lawyer Finder</h1>
          <p className="text-nm-sm text-white/80 mt-nm-1 max-w-xl">
            {status === 'done' && result?.city
              ? `Lawyers in ${result.city} who handle cybercrime and financial fraud.`
              : 'Lawyers in your city who handle cybercrime and financial fraud.'}
          </p>
        </div>
      </section>

      <div className="max-w-nm-wide mx-auto px-nm-6 py-nm-7 overflow-y-auto">
        {(status === 'locating' || status === 'loading') && (
          <p className="flex items-center gap-nm-3 text-nm-sm text-nm-muted" role="status">
            <LocateFixed size={16} className="animate-pulse" />
            {status === 'locating' ? 'Waiting for your location…' : 'Finding lawyers near you…'}
          </p>
        )}
        {status === 'error' && <p className="text-nm-sm text-nm-danger" role="alert">{error}</p>}
        {status === 'done' && lawyers.length === 0 && <p className="text-nm-sm text-nm-muted">No lawyers found.</p>}

        <div className="grid gap-nm-5 sm:grid-cols-2 lg:grid-cols-3">
          {lawyers.map((l) => {
            const link = profileLink(l.profile_url);
            return (
              <article
                key={l.profile_url || l.name}
                className="bg-nm-surface border border-nm-border rounded-nm-lg p-nm-7 flex flex-col gap-nm-5 transition-all duration-nm hover:border-nm-accent hover:shadow-nm-pop"
              >
                <header className="flex items-start gap-nm-5">
                  <span
                    className="w-10 h-10 shrink-0 rounded-full bg-nm-accent-soft text-nm-accent flex items-center justify-center text-nm-base font-semibold"
                    aria-hidden="true"
                  >
                    {initials(l.name)}
                  </span>
                  <div className="min-w-0">
                    <h3 className="text-nm-base font-semibold text-nm-text leading-snug">{l.name}</h3>
                    {l.speciality && <p className="text-nm-sm text-nm-muted">{l.speciality}</p>}
                  </div>
                </header>

                <div className="flex flex-wrap items-center gap-x-nm-5 gap-y-nm-1 text-nm-sm">
                  {l.rating > 0 && (
                    <span
                      className="inline-flex items-center gap-nm-1 px-nm-3 py-nm-0 rounded-full bg-nm-accent-soft text-nm-accent font-medium"
                      aria-label={`Rating ${l.rating} out of 5${l.reviews > 0 ? `, ${l.reviews} ratings` : ''}`}
                    >
                      <Star size={12} fill="currentColor" aria-hidden="true" />
                      {l.rating.toFixed(1)}
                      {l.reviews > 0 && <span className="font-normal text-nm-muted">({l.reviews})</span>}
                    </span>
                  )}
                  {l.experience && <span className="text-nm-muted">{l.experience}</span>}
                </div>

                {l.address && (
                  <p className="flex items-start gap-nm-3 text-nm-sm text-nm-text-2">
                    <MapPin size={14} className="mt-0.5 shrink-0 text-nm-muted" aria-hidden="true" />
                    {l.address}
                  </p>
                )}

                {l.practice_areas?.length > 0 && (
                  <ul className="flex flex-wrap gap-nm-2">
                    {l.practice_areas.slice(0, 3).map((area) => (
                      <li key={area} className="px-nm-3 py-nm-0 rounded-nm-sm bg-nm-subtle text-nm-xs text-nm-text-2">{area}</li>
                    ))}
                  </ul>
                )}

                {link && (
                  <a
                    href={link}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="mt-auto inline-flex items-center justify-center gap-nm-2 h-nm-control-sm rounded-nm-md border border-nm-border-strong text-nm-sm font-medium text-nm-text transition-colors duration-nm hover:bg-nm-accent hover:border-nm-accent hover:text-nm-on-accent focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-nm-focus"
                  >
                    View profile <ExternalLink size={14} aria-hidden="true" />
                  </a>
                )}
              </article>
            );
          })}
        </div>

        {status === 'done' && result?.source && (
          <p className="mt-nm-6 text-nm-sm text-nm-muted">
            Listings from {result.source}. Nyaya Mitra does not endorse any lawyer; check credentials before hiring.
          </p>
        )}
      </div>
    </div>
  );
}
