/**
 * LegalLibrary.jsx — Legal Reference Library
 *
 * A reading room that helps citizens understand cybercrime law and spot scams.
 * Content is split into five tabs:
 *   1. Laws & Acts      — the main laws, with their most relevant sections
 *   2. Section guide    — individual sections with punishment (from legalData.js)
 *   3. Scam awareness   — how common scams work, red flags and what to do
 *   4. What to do       — step-by-step reporting guide and an evidence checklist
 *   5. Resources        — official portals, helplines and recommended books
 *
 * State used:
 *   tab       — which tab is open
 *   query     — the search text (applies to tabs 1–3)
 *   category  — the category filter on the Section guide tab
 *   openLaw / openScam — which law / scam card is expanded
 *
 * Data comes from src/mock/legalData.js and src/mock/libraryData.js.
 */

import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Scale, Gavel, ShieldAlert, Siren, BookOpen, Search, ExternalLink, ChevronDown,
  CheckCircle2, AlertTriangle, Phone, Landmark, MessageCircle, X
} from 'lucide-react';
import { legalEntries, categories } from '../mock/legalData';
import {
  keyLaws, scamGuides, reportingSteps, evidenceChecklist, officialResources, readingList
} from '../mock/libraryData';

// The tabs shown under the header. "search" says whether the search box applies.
const TABS = [
  { id: 'laws',      label: 'Laws & Acts',        icon: Scale,       search: true  },
  { id: 'sections',  label: 'Section guide',      icon: Gavel,       search: true  },
  { id: 'scams',     label: 'Scam awareness',     icon: ShieldAlert, search: true  },
  { id: 'report',    label: 'What to do',         icon: Siren,       search: false },
  { id: 'resources', label: 'Resources & books',  icon: BookOpen,    search: false },
];

// Badge colours for the severity of an offence
const SEVERITY_STYLES = {
  High:   'bg-nm-danger-soft text-nm-danger',
  Medium: 'bg-accent-50 text-accent-700',
  Low:    'bg-nm-accent-soft text-nm-accent',
};

// Shared compact styles (sizes come from the nm-* tokens in index.css)
const CARD  = 'bg-nm-surface border border-nm-border rounded-nm-lg';
const CHIP  = 'inline-flex items-center px-nm-3 py-nm-0 rounded-nm-sm text-nm-xs font-medium';
const FOCUS = 'focus:outline-none focus-visible:ring-2 focus-visible:ring-nm-focus';
const H2    = 'text-nm-base font-semibold text-nm-text';

// Case-insensitive "does any of these strings contain the search text?"
const matches = (query, ...fields) => {
  const q = query.trim().toLowerCase();
  return !q || fields.some((f) => String(f).toLowerCase().includes(q));
};

// Shown when a search or filter finds nothing
function EmptyState({ onClear }) {
  return (
    <div className={`${CARD} text-center py-nm-8 px-nm-6`}>
      <p className="text-nm-base font-medium text-nm-text">Nothing matches your search.</p>
      <p className="text-nm-sm text-nm-muted mt-nm-1">Try a different word, or clear the filters.</p>
      <button type="button" onClick={onClear} className={`mt-nm-5 text-nm-sm font-semibold text-nm-accent hover:underline rounded ${FOCUS}`}>
        Clear search
      </button>
    </div>
  );
}

export default function LegalLibrary() {
  const [tab, setTab] = useState('laws');
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('All Categories');
  const [openLaw, setOpenLaw] = useState(null);
  const [openScam, setOpenScam] = useState(null);

  const currentTab = TABS.find((t) => t.id === tab);

  // Switching tabs keeps the search text but closes any expanded card
  const changeTab = (id) => {
    setTab(id);
    setOpenLaw(null);
    setOpenScam(null);
  };

  const clearFilters = () => {
    setQuery('');
    setCategory('All Categories');
  };

  // --- Filtered lists for the three searchable tabs ---
  const laws = keyLaws.filter((l) =>
    matches(query, l.name, l.short, l.summary, l.useWhen, ...l.sections.flatMap((s) => [s.ref, s.title]))
  );

  const sections = legalEntries.filter((e) =>
    (category === 'All Categories' || e.category === category) &&
    matches(query, e.subtype, e.section, e.act, e.description, e.category)
  );

  const scams = scamGuides.filter((s) =>
    matches(query, s.title, s.how, ...s.redFlags, ...s.laws)
  );

  return (
    <div className="nm-library bg-nm-bg font-nm text-nm-base text-nm-text">
      {/* Header band */}
      <section className="bg-gradient-to-br from-primary-900 via-primary-800 to-primary-700 text-white py-nm-8 px-nm-6">
        <div className="max-w-nm-wide mx-auto">
          <h1 className="text-nm-title font-semibold text-white">Legal Library</h1>
          <p className="text-nm-sm text-white/80 mt-nm-1 max-w-xl">
            Know the law, spot the scam. Plain-language guides to the Indian laws, rights and official channels that protect you from cybercrime.
          </p>
        </div>
      </section>

      <div className="max-w-nm-wide mx-auto px-nm-6 py-nm-7">

        {/* Tabs */}
        <div role="tablist" aria-label="Library sections" className="flex gap-nm-2 overflow-x-auto pb-nm-1 -mx-nm-1 px-nm-1">
          {TABS.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              role="tab"
              id={`tab-${id}`}
              aria-selected={tab === id}
              aria-controls={`panel-${id}`}
              type="button"
              onClick={() => changeTab(id)}
              className={`shrink-0 inline-flex items-center gap-nm-3 h-nm-control-sm px-nm-6 rounded-nm-md text-nm-sm font-medium transition-colors duration-nm ${FOCUS} ${
                tab === id
                  ? 'bg-nm-accent text-nm-on-accent'
                  : 'bg-nm-surface border border-nm-border text-nm-text-2 hover:bg-nm-subtle hover:text-nm-text'
              }`}
            >
              <Icon size={15} />
              {label}
            </button>
          ))}
        </div>

        {/* Search (only on tabs where it makes sense) */}
        {currentTab.search && (
          <div className="relative mt-nm-5">
            <Search size={15} className="absolute left-nm-5 top-1/2 -translate-y-1/2 text-nm-muted pointer-events-none" />
            <input
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search laws, sections, scams…"
              aria-label="Search the library"
              className="w-full h-nm-control-sm rounded-nm-md border border-nm-border-strong bg-nm-surface pl-9 pr-9 text-nm-sm text-nm-text placeholder:text-nm-muted focus:outline-none focus:ring-2 focus:ring-nm-ring focus:border-nm-accent transition-colors duration-nm"
            />
            {query && (
              <button
                type="button"
                onClick={() => setQuery('')}
                aria-label="Clear search"
                className={`absolute right-nm-3 top-1/2 -translate-y-1/2 p-nm-1 rounded text-nm-muted hover:text-nm-text ${FOCUS}`}
              >
                <X size={14} />
              </button>
            )}
          </div>
        )}

        <div className="mt-nm-6" role="tabpanel" id={`panel-${tab}`} aria-labelledby={`tab-${tab}`}>

          {/* ---------- 1. Laws & Acts ---------- */}
          {tab === 'laws' && (
            laws.length === 0 ? <EmptyState onClear={clearFilters} /> : (
              <div className="grid md:grid-cols-2 gap-nm-5 items-start">
                {laws.map((law) => {
                  const isOpen = openLaw === law.id;
                  return (
                    <article key={law.id} className={`${CARD} p-nm-6`}>
                      <div className="flex items-center gap-nm-3 mb-nm-2">
                        <span className={`${CHIP} bg-nm-accent-soft text-nm-accent`}>{law.type}</span>
                        <span className="text-nm-xs text-nm-muted">{law.short}</span>
                      </div>
                      <h2 className={`${H2} leading-snug`}>{law.name}</h2>
                      <p className="text-nm-sm text-nm-text-2 mt-nm-2">{law.summary}</p>
                      <p className="text-nm-xs text-nm-muted mt-nm-3">
                        <span className="font-semibold text-nm-text-2">Useful when: </span>{law.useWhen}
                      </p>

                      <div className="flex items-center justify-between gap-nm-4 mt-nm-5 pt-nm-4 border-t border-nm-border">
                        <button
                          type="button"
                          onClick={() => setOpenLaw(isOpen ? null : law.id)}
                          aria-expanded={isOpen}
                          className={`inline-flex items-center gap-nm-2 text-nm-sm font-semibold text-nm-accent hover:text-nm-accent-hover rounded ${FOCUS}`}
                        >
                          Key provisions ({law.sections.length})
                          <ChevronDown size={16} className={`transition-transform duration-nm ${isOpen ? 'rotate-180' : ''}`} />
                        </button>
                        <a
                          href={law.source.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className={`inline-flex items-center gap-nm-2 text-nm-xs text-nm-muted hover:text-nm-accent rounded ${FOCUS}`}
                        >
                          {law.source.label} <ExternalLink size={12} />
                        </a>
                      </div>

                      {isOpen && (
                        <ul className="mt-nm-3 divide-y divide-nm-border">
                          {law.sections.map((s) => (
                            <li key={s.ref + s.title} className="py-nm-3 first:pt-0 last:pb-0">
                              <p className="text-nm-sm">
                                <span className="font-semibold text-nm-accent">{s.ref}</span>
                                <span className="text-nm-text"> · {s.title}</span>
                              </p>
                              <p className="text-nm-xs text-nm-muted mt-nm-0">{s.detail}</p>
                            </li>
                          ))}
                        </ul>
                      )}
                    </article>
                  );
                })}
              </div>
            )
          )}

          {/* ---------- 2. Section guide ---------- */}
          {tab === 'sections' && (
            <>
              <div className="flex flex-wrap gap-nm-2 mb-nm-5" role="group" aria-label="Filter by category">
                {categories.map((c) => (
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

              {sections.length === 0 ? <EmptyState onClear={clearFilters} /> : (
                <div className="grid md:grid-cols-2 gap-nm-5 items-start">
                  {sections.map((e) => (
                    <article key={e.id} className={`${CARD} p-nm-6`}>
                      <div className="flex items-start justify-between gap-nm-4">
                        <h2 className={`${H2} leading-snug`}>{e.subtype}</h2>
                        <span className={`${CHIP} shrink-0 ${SEVERITY_STYLES[e.severity]}`}>{e.severity}</span>
                      </div>
                      <div className="flex flex-wrap items-center gap-nm-2 mt-nm-2">
                        <span className={`${CHIP} bg-nm-accent-soft text-nm-accent`}>{e.section}</span>
                        <span className={`${CHIP} bg-nm-subtle text-nm-text-2`}>{e.act}</span>
                        <span className="text-nm-xs text-nm-muted">{e.category}</span>
                      </div>
                      <p className="text-nm-sm text-nm-text-2 mt-nm-3">{e.description}</p>
                      <p className="text-nm-xs text-nm-text-2 flex items-start gap-nm-2 border-t border-nm-border mt-nm-4 pt-nm-4">
                        <Gavel size={14} className="text-nm-muted mt-0.5 shrink-0" />
                        <span><span className="font-semibold text-nm-text">Punishment: </span>{e.punishment}</span>
                      </p>
                    </article>
                  ))}
                </div>
              )}
            </>
          )}

          {/* ---------- 3. Scam awareness ---------- */}
          {tab === 'scams' && (
            scams.length === 0 ? <EmptyState onClear={clearFilters} /> : (
              <div className="space-y-nm-3">
                {scams.map((s) => {
                  const isOpen = openScam === s.id;
                  return (
                    <article key={s.id} className={`${CARD} overflow-hidden`}>
                      <button
                        type="button"
                        onClick={() => setOpenScam(isOpen ? null : s.id)}
                        aria-expanded={isOpen}
                        className={`w-full flex items-center justify-between gap-nm-4 px-nm-6 py-nm-4 text-left hover:bg-nm-subtle transition-colors duration-nm ${FOCUS} focus-visible:ring-inset`}
                      >
                        <span className="flex items-center gap-nm-4 min-w-0">
                          <span className="w-nm-icon-box h-nm-icon-box rounded-nm-sm bg-nm-danger-soft text-nm-danger flex items-center justify-center shrink-0">
                            <AlertTriangle size={15} />
                          </span>
                          <h2 className={`${H2} leading-snug`}>{s.title}</h2>
                        </span>
                        <ChevronDown size={16} className={`shrink-0 text-nm-muted transition-transform duration-nm ${isOpen ? 'rotate-180' : ''}`} />
                      </button>

                      {isOpen && (
                        <div className="px-nm-6 pb-nm-6 pt-nm-5 border-t border-nm-border">
                          <p className="text-nm-sm text-nm-text-2">{s.how}</p>

                          <div className="grid sm:grid-cols-2 gap-nm-4 mt-nm-5">
                            <div className="rounded-nm-md bg-nm-danger-soft p-nm-5">
                              <h3 className="text-nm-sm font-semibold text-nm-text mb-nm-3 flex items-center gap-nm-2">
                                <AlertTriangle size={14} className="text-nm-danger" /> Red flags
                              </h3>
                              <ul className="space-y-nm-2 text-nm-sm text-nm-text-2 list-disc pl-nm-7 marker:text-nm-danger">
                                {s.redFlags.map((r) => <li key={r}>{r}</li>)}
                              </ul>
                            </div>
                            <div className="rounded-nm-md bg-nm-accent-soft p-nm-5">
                              <h3 className="text-nm-sm font-semibold text-nm-text mb-nm-3 flex items-center gap-nm-2">
                                <CheckCircle2 size={14} className="text-nm-accent" /> What to do
                              </h3>
                              <ul className="space-y-nm-2 text-nm-sm text-nm-text-2 list-disc pl-nm-7 marker:text-nm-accent">
                                {s.whatToDo.map((w) => <li key={w}>{w}</li>)}
                              </ul>
                            </div>
                          </div>

                          <p className="mt-nm-5 text-nm-xs text-nm-muted flex flex-wrap items-center gap-nm-2">
                            Laws that may apply:
                            {s.laws.map((l) => (
                              <span key={l} className={`${CHIP} bg-nm-accent-soft text-nm-accent`}>{l}</span>
                            ))}
                          </p>
                        </div>
                      )}
                    </article>
                  );
                })}
              </div>
            )
          )}

          {/* ---------- 4. What to do ---------- */}
          {tab === 'report' && (
            <div className="grid lg:grid-cols-3 gap-nm-6 items-start">
              <div className="lg:col-span-2">
                <h2 className={`${H2} mb-nm-4`}>If you have been defrauded, act in this order</h2>
                <ol className="space-y-nm-3">
                  {reportingSteps.map((step, i) => (
                    <li key={step.title} className={`${CARD} p-nm-5 flex gap-nm-5`}>
                      <span className="w-6 h-6 rounded-full bg-nm-accent text-nm-on-accent text-nm-xs font-semibold flex items-center justify-center shrink-0">
                        {i + 1}
                      </span>
                      <div>
                        <h3 className="text-nm-sm font-semibold text-nm-text">{step.title}</h3>
                        <p className="text-nm-sm text-nm-text-2 mt-nm-0">{step.body}</p>
                      </div>
                    </li>
                  ))}
                </ol>
              </div>

              <aside className="space-y-nm-4">
                <div className={`${CARD} p-nm-6`}>
                  <h2 className={`${H2} mb-nm-4`}>Evidence checklist</h2>
                  <ul className="space-y-nm-3">
                    {evidenceChecklist.map((item) => (
                      <li key={item} className="flex items-start gap-nm-3 text-nm-sm text-nm-text-2">
                        <CheckCircle2 size={15} className="text-nm-accent mt-0.5 shrink-0" />
                        <span>{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <a
                  href="tel:1930"
                  className={`flex items-center gap-nm-4 rounded-nm-lg bg-nm-accent text-nm-on-accent px-nm-6 py-nm-5 hover:bg-nm-accent-hover transition-colors duration-nm ${FOCUS}`}
                >
                  <Phone size={18} className="shrink-0" />
                  <span>
                    <span className="block text-nm-sm font-semibold">Call 1930 now</span>
                    <span className="block text-nm-xs text-white/90">National Cybercrime Helpline, 24×7</span>
                  </span>
                </a>
              </aside>
            </div>
          )}

          {/* ---------- 5. Resources & books ---------- */}
          {tab === 'resources' && (
            <>
              <h2 className={`${H2} mb-nm-4`}>Official portals and helplines</h2>
              <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-nm-4">
                {officialResources.map((r) => {
                  const external = r.url.startsWith('http');
                  return (
                    <a
                      key={r.name}
                      href={r.url}
                      {...(external ? { target: '_blank', rel: 'noopener noreferrer' } : {})}
                      className={`${CARD} p-nm-5 group hover:border-nm-accent transition-colors duration-nm ${FOCUS}`}
                    >
                      <div className="flex items-start gap-nm-4">
                        <span className="w-nm-icon-box h-nm-icon-box rounded-nm-sm bg-nm-accent-soft text-nm-accent flex items-center justify-center shrink-0">
                          <Landmark size={15} />
                        </span>
                        <div className="min-w-0">
                          <h3 className="text-nm-sm font-semibold text-nm-text group-hover:text-nm-accent transition-colors duration-nm leading-snug">
                            {r.name}
                          </h3>
                          <p className="text-nm-xs text-nm-text-2 mt-nm-1">{r.detail}</p>
                          <p className="text-nm-xs font-medium text-nm-accent mt-nm-2 flex items-center gap-nm-2">
                            {r.contact} {external && <ExternalLink size={12} />}
                          </p>
                        </div>
                      </div>
                    </a>
                  );
                })}
              </div>

              <h2 className={`${H2} mt-nm-8 mb-nm-1`}>Books for deeper reading</h2>
              <p className="text-nm-xs text-nm-muted mb-nm-4">
                Many older books still quote the Indian Penal Code and CrPC. Check you have a recent edition that covers the BNS, BNSS and BSA.
              </p>
              <ul className="grid sm:grid-cols-3 gap-nm-4">
                {readingList.map((b) => (
                  <li key={b.title} className={`${CARD} p-nm-5`}>
                    <BookOpen size={15} className="text-nm-accent mb-nm-2" />
                    <h3 className="text-nm-sm font-semibold text-nm-text leading-snug">{b.title}</h3>
                    <p className="text-nm-xs font-medium text-nm-muted mt-nm-1">{b.author}</p>
                    <p className="text-nm-xs text-nm-text-2 mt-nm-2">{b.note}</p>
                  </li>
                ))}
              </ul>
            </>
          )}
        </div>

        {/* Bottom call to action + disclaimer */}
        <div className="mt-nm-8 rounded-nm-lg bg-nm-accent-soft border border-nm-border px-nm-6 py-nm-5 flex flex-col sm:flex-row sm:items-center justify-between gap-nm-4">
          <div>
            <h2 className={H2}>Not sure which law applies to you?</h2>
            <p className="text-nm-sm text-nm-text-2 mt-nm-0">Describe what happened and get the relevant sections and a step-by-step plan.</p>
          </div>
          <Link
            to="/ask"
            className={`inline-flex items-center justify-center gap-nm-3 shrink-0 h-nm-control-sm px-nm-6 rounded-nm-md bg-nm-accent text-nm-on-accent text-nm-sm font-medium hover:bg-nm-accent-hover transition-colors duration-nm ${FOCUS}`}
          >
            <MessageCircle size={15} /> Ask Nyaya Mitra
          </Link>
        </div>

        <p className="mt-nm-5 text-nm-xs text-nm-muted text-center">
          General information only, not legal advice. Penalties are summarised; check the official text or consult a lawyer for your case.
        </p>
      </div>
    </div>
  );
}
