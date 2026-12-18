/**
 * Helplines.jsx — Official helplines and reporting channels
 *
 * Shows the authorised numbers and websites where a victim of cybercrime can
 * call, report and get help. Layout, top to bottom:
 *   1. Header
 *   2. Three quick actions: call 1930, report online, call 112
 *   3. Directory of helplines with category filter chips
 *   4. A "before you call" pointer to the Legal Library and a fake-helpline warning
 *
 * State used:
 *   category — the selected filter chip
 *
 * Data comes from src/mock/helplineData.js. Styling uses the compact "nm-*"
 * tokens (see src/index.css, .nm-helplines).
 */

import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Phone, Globe, Mail, ExternalLink, Clock, ShieldAlert, MessageCircle, BookOpen, ArrowRight
} from 'lucide-react';
import {
  helplineCategories, quickActions, helplines, fakeHelplineTips
} from '../mock/helplineData';

// Shared compact styles (sizes come from the nm-* tokens)
const CARD  = 'bg-nm-surface border border-nm-border rounded-nm-lg';
const FOCUS = 'focus:outline-none focus-visible:ring-2 focus-visible:ring-nm-focus';
const H2    = 'text-nm-base font-semibold text-nm-text';
const BTN   = `inline-flex items-center justify-center gap-nm-3 h-nm-control-sm px-nm-5 rounded-nm-md text-nm-sm font-medium transition-colors duration-nm ${FOCUS}`;

// Styling for each quick-action tone
const TONES = {
  primary: 'bg-nm-accent text-nm-on-accent hover:bg-nm-accent-hover',
  outline: 'bg-nm-surface text-nm-text border border-nm-border-strong hover:bg-nm-subtle',
  danger:  'bg-nm-danger text-nm-on-accent hover:opacity-90',
};

// A phone value is only dialable if it is all digits (the bank entry is an instruction)
const isDialable = (phone) => /^\d+$/.test(phone || '');

export default function Helplines() {
  const [category, setCategory] = useState('All');

  const visible = helplines.filter((h) => category === 'All' || h.category === category);

  return (
    <div className="nm-helplines bg-nm-bg font-nm text-nm-base text-nm-text">
      {/* Header band */}
      <section className="bg-gradient-to-br from-primary-900 via-primary-800 to-primary-700 text-white py-nm-8 px-nm-6">
        <div className="max-w-nm-wide mx-auto">
          <h1 className="text-nm-title font-semibold text-white">Helplines &amp; Reporting</h1>
          <p className="text-nm-sm text-white/80 mt-nm-1 max-w-xl">
            Official numbers and websites to call, report a cybercrime and get help. Only government bodies and regulators are listed.
          </p>
        </div>
      </section>

      <div className="max-w-nm-wide mx-auto px-nm-6 py-nm-7">

        {/* Quick actions */}
        <div className="grid sm:grid-cols-3 gap-nm-4">
          {quickActions.map((a) => (
            <a
              key={a.id}
              href={a.href}
              {...(a.external ? { target: '_blank', rel: 'noopener noreferrer' } : {})}
              className={`rounded-nm-lg px-nm-6 py-nm-5 transition-colors duration-nm ${FOCUS} ${TONES[a.tone]}`}
            >
              <span className="flex items-center gap-nm-3 text-nm-base font-semibold">
                {a.external ? <Globe size={16} /> : <Phone size={16} />}
                {a.label}
                {a.external && <ExternalLink size={13} />}
              </span>
              <span className={`block text-nm-xs mt-nm-1 ${a.tone === 'outline' ? 'text-nm-text-2' : 'text-white/90'}`}>
                {a.detail}
              </span>
            </a>
          ))}
        </div>

        {/* Directory */}
        <h2 className={`${H2} mt-nm-8 mb-nm-4`}>Who to contact</h2>
        <div className="flex flex-wrap gap-nm-2 mb-nm-5" role="group" aria-label="Filter by category">
          {helplineCategories.map((c) => (
            <button
              key={c}
              type="button"
              onClick={() => setCategory(c)}
              aria-pressed={category === c}
              className={`h-8 px-nm-5 rounded-full text-nm-xs font-medium border transition-colors duration-nm ${FOCUS} ${
                category === c
                  ? 'bg-nm-accent-soft border-nm-accent text-nm-accent'
                  : 'bg-nm-surface border-nm-border text-nm-text-2 hover:bg-nm-subtle'
              }`}
            >
              {c}
            </button>
          ))}
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-nm-4 items-stretch">
          {visible.map((h) => {
            const dialable = isDialable(h.phone);
            return (
              <article key={h.id} className={`${CARD} p-nm-6 flex flex-col`}>
                <h3 className="text-nm-sm font-semibold text-nm-text leading-snug">{h.name}</h3>
                <p className="text-nm-xs text-nm-muted mt-nm-0">{h.authority}</p>

                {h.phone && (
                  <p className={`mt-nm-4 ${dialable ? 'text-nm-title font-semibold text-nm-accent leading-none' : 'text-nm-sm font-medium text-nm-text'}`}>
                    {h.phone}
                  </p>
                )}
                {h.hours && (
                  <p className="text-nm-xs text-nm-muted flex items-center gap-nm-2 mt-nm-2">
                    <Clock size={12} /> {h.hours}
                  </p>
                )}

                <p className="text-nm-sm text-nm-text-2 mt-nm-3 flex-1">{h.forWhat}</p>

                {(dialable || h.website || h.email) && (
                  <div className="flex flex-wrap gap-nm-3 mt-nm-5 pt-nm-4 border-t border-nm-border">
                    {dialable && (
                      <a href={`tel:${h.phone}`} className={`${BTN} bg-nm-accent text-nm-on-accent hover:bg-nm-accent-hover`}>
                        <Phone size={14} /> Call
                      </a>
                    )}
                    {h.website && (
                      <a
                        href={h.website.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className={`${BTN} bg-nm-surface text-nm-text-2 border border-nm-border-strong hover:bg-nm-subtle`}
                      >
                        <Globe size={14} /> {h.website.label} <ExternalLink size={12} />
                      </a>
                    )}
                    {h.email && (
                      <a
                        href={`mailto:${h.email}`}
                        className={`${BTN} bg-nm-surface text-nm-text-2 border border-nm-border-strong hover:bg-nm-subtle`}
                      >
                        <Mail size={14} /> {h.email}
                      </a>
                    )}
                  </div>
                )}
              </article>
            );
          })}
        </div>

        {/* Before you call + fake helpline warning */}
        <div className="grid md:grid-cols-2 gap-nm-5 mt-nm-8 items-start">
          <Link to="/library" className={`${CARD} p-nm-6 group hover:border-nm-accent transition-colors duration-nm ${FOCUS}`}>
            <h2 className={`${H2} mb-nm-2 flex items-center justify-between`}>
              Before you call
              <ArrowRight size={16} className="text-nm-muted group-hover:text-nm-accent transition-colors duration-nm" />
            </h2>
            <p className="text-nm-sm text-nm-text-2">
              Keep your transaction ID, bank details, the scammer's number or UPI ID and screenshots ready.
              See the full evidence checklist and reporting steps in the Legal Library.
            </p>
          </Link>

          <div className="rounded-nm-lg bg-nm-danger-soft border border-nm-border p-nm-6">
            <h2 className={`${H2} mb-nm-4 flex items-center gap-nm-3`}>
              <ShieldAlert size={16} className="text-nm-danger" /> Beware of fake helplines
            </h2>
            <ul className="space-y-nm-3 list-disc pl-nm-7 marker:text-nm-danger">
              {fakeHelplineTips.map((tip) => (
                <li key={tip} className="text-nm-sm text-nm-text-2">{tip}</li>
              ))}
            </ul>
          </div>
        </div>

        {/* Next steps + disclaimer */}
        <div className="mt-nm-8 rounded-nm-lg bg-nm-accent-soft border border-nm-border px-nm-6 py-nm-5 flex flex-col sm:flex-row sm:items-center justify-between gap-nm-4">
          <div>
            <h2 className={H2}>Not sure what to do next?</h2>
            <p className="text-nm-sm text-nm-text-2 mt-nm-0">Get a step-by-step plan, or read how the law protects you.</p>
          </div>
          <div className="flex flex-wrap gap-nm-3 shrink-0">
            <Link to="/ask" className={`${BTN} bg-nm-accent text-nm-on-accent hover:bg-nm-accent-hover`}>
              <MessageCircle size={14} /> Ask Nyaya Mitra
            </Link>
            <Link to="/library" className={`${BTN} bg-nm-surface text-nm-text-2 border border-nm-border-strong hover:bg-nm-subtle`}>
              <BookOpen size={14} /> Legal Library
            </Link>
          </div>
        </div>

        <p className="mt-nm-5 text-nm-xs text-nm-muted text-center">
          Numbers and websites can change. Please confirm on the official website before sharing personal or payment details.
        </p>
      </div>
    </div>
  );
}
