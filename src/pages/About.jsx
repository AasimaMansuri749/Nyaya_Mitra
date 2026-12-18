/**
 * About.jsx — About Page
 *
 * Provides context about the Nyaya Mitra project to users:
 *   - Mission & vision
 *   - Four core pillars (values/features)
 *   - Pointers to where the details live (Legal Library, Helplines)
 *   - FAQs
 *   - A legal disclaimer
 *   - A final CTA (call-to-action) section
 *
 * Where details live (so they are not repeated here):
 *   - Laws, sections and scam guides: /library
 *   - Helpline numbers and reporting portals: /helplines
 *
 * This is a purely static page — no state, no side effects, no API calls.
 * All data is defined at the top level in the CORE_PILLARS and FAQS arrays
 * to keep the JSX clean and easy to update.
 */

import React from 'react';
import { Link } from 'react-router-dom';
import {
  Scale,
  ShieldCheck,
  BookOpen,
  HelpCircle,
  ArrowRight,
  Lock,
  AlertTriangle,
  Phone,
  Zap,
} from 'lucide-react';
import Button from '../components/Button';
import Card from '../components/Card';

/**
 * CORE_PILLARS — Data for the "Core Pillars of Nyaya Mitra" section.
 * Each pillar represents a guiding principle/feature of the app.
 */

const CORE_PILLARS = [
  {
    icon: ShieldCheck,
    title: 'Victim-Centric Legal Empowerment',
    desc: 'Designed specifically to help individuals navigate complex cyber fraud, financial scams, identity theft, and harassment without legal jargon.',
    color: 'bg-blue-50 text-blue-600 border-blue-100',
  },
  {
    icon: BookOpen,
    title: 'Grounded in BNS 2023 & IT Act',
    desc: 'Every response matches offences to relevant sections of Bharatiya Nyaya Sanhita (BNS) 2023 and the Information Technology Act 2000, with a clear citation.',
    color: 'bg-emerald-50 text-emerald-600 border-emerald-100',
  },
  {
    icon: Zap,
    title: 'Golden Hour Action Plans',
    desc: 'Provides structured step-by-step checklists to report within the critical first 2 hours to maximize chances of fund recovery.',
    color: 'bg-amber-50 text-amber-600 border-amber-100',
  },
  {
    icon: Lock,
    title: 'Privacy & Security Focused',
    desc: 'No personal sensitive banking data or passwords required. Complete confidentiality for cybercrime victims seeking guidance.',
    color: 'bg-purple-50 text-purple-600 border-purple-100',
  },
];

/**
 * FAQS — Frequently asked questions displayed in the FAQ section.
 * Each entry has:
 *   q — the question text
 *   a — the answer (text or JSX, so it can link to the page with the details)
 */
const FAQS = [
  {
    q: 'What should I do immediately after losing money in a cyber fraud?',
    a: (
      <>
        Call 1930 straight away and tell your bank to block your cards and UPI. Keep all screenshots,
        transaction IDs and SMS. Step-by-step help is in the{' '}
        <Link to="/library" className="text-primary font-medium underline underline-offset-2">Legal Library</Link>
        {' '}and all official contacts are on the{' '}
        <Link to="/helplines" className="text-primary font-medium underline underline-offset-2">Helplines</Link> page.
      </>
    ),
  },
  {
    q: 'How does Nyaya Mitra handle my query?',
    a: 'You describe the incident in your own words. Nyaya Mitra matches it to the relevant sections of Indian law and gives you a step-by-step action plan. Please do not share passwords, OTPs or card numbers.',
  },
  {
    q: 'Is Nyaya Mitra free to use?',
    a: 'Yes, Nyaya Mitra is an open legal awareness initiative dedicated to empowering citizens of India against digital crimes.',
  },
];

export default function About() {
  return (
    <div className="min-h-screen bg-slate-50/50">
      {/* Hero Header */}
      <section className="bg-gradient-to-br from-primary-900 via-primary-800 to-primary-700 text-white py-16 sm:py-20 px-4 sm:px-6 relative overflow-hidden">
        <div
          className="absolute inset-0 opacity-10"
          style={{
            backgroundImage:
              'radial-gradient(circle at 30% 40%, white 1px, transparent 1px), radial-gradient(circle at 70% 60%, white 1px, transparent 1px)',
            backgroundSize: '32px 32px',
          }}
        />

        <div className="relative max-w-4xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 bg-white/10 border border-white/20 rounded-full px-4 py-1.5 text-sm font-medium mb-5">
            <Scale size={16} className="text-primary-300" />
            <span>About Nyaya Mitra</span>
          </div>

          <h1 className="text-3xl sm:text-5xl font-bold mb-6 text-white leading-tight">
            Democratizing Cyber Law Access for Every Indian Citizen
          </h1>

          <p className="text-lg sm:text-xl text-white/80 max-w-3xl mx-auto leading-relaxed">
            Nyaya Mitra (न्याय मित्र) is an AI-driven digital legal assistant built to empower victims of cybercrime and online financial fraud with immediate, trustworthy, and actionable legal guidance under Indian law.
          </p>
        </div>
      </section>

      {/* Mission & Vision */}
      <section className="py-14 px-4 sm:px-6 max-w-4xl mx-auto text-center">
        <span className="text-xs font-bold text-primary tracking-wider uppercase bg-primary-50 px-3 py-1 rounded-full border border-primary-100">
          Our Purpose
        </span>
        <h2 className="text-2xl sm:text-3xl font-bold text-neutral-heading mt-3 mb-4">
          Closing the Gap Between Cyber Crime & Legal Remedies
        </h2>
        <p className="text-neutral-body leading-relaxed mb-4">
          Every day, thousands of Indians fall victim to UPI frauds, fake loan apps, phishing, and online extortion. Most victims panic, unsure of which laws apply, how to report, or how to recover lost funds.
        </p>
        <p className="text-neutral-body leading-relaxed">
          Nyaya Mitra bridges this awareness gap by translating complex statutory codes into plain language and structured step-by-step action plans in real-time.
        </p>
      </section>

      {/* Four Pillars */}
      <section className="py-14 bg-white border-y border-slate-200">
        <div className="max-w-5xl mx-auto px-4 sm:px-6">
          <div className="text-center mb-10">
            <h2 className="section-heading text-2xl sm:text-3xl">Core Pillars of Nyaya Mitra</h2>
            <p className="text-neutral-body max-w-xl mx-auto">
              Built with precision to ensure every citizen gets accurate legal guidance when it matters most.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
            {CORE_PILLARS.map(({ icon: Icon, title, desc, color }) => (
              <Card key={title} className={`border ${color} transition-all duration-200`}>
                <div className="flex items-start gap-4">
                  <div className={`w-11 h-11 rounded-xl ${color} flex items-center justify-center shrink-0`}>
                    <Icon size={22} />
                  </div>
                  <div>
                    <h3 className="font-semibold text-neutral-heading text-lg mb-1.5">{title}</h3>
                    <p className="text-sm text-neutral-body leading-relaxed">{desc}</p>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </div>
      </section>





















      {/* Important Disclaimer Banner */}
      <section className="max-w-4xl mx-auto px-4 sm:px-6 mb-14">
        <div className="bg-amber-50 border border-amber-200 rounded-2xl p-5 flex items-start gap-4">
          <AlertTriangle size={24} className="text-amber-600 shrink-0 mt-0.5" />
          <div className="text-xs text-amber-900 leading-relaxed">
            <span className="font-bold text-sm block mb-1">Official Legal Disclaimer</span>
            Nyaya Mitra is an AI-powered legal information tool built for educational and immediate emergency guidance purposes. It does not constitute formal legal advice or create an attorney-client relationship. For formal legal proceedings, court representation, or detailed legal opinions, please consult a certified legal advocate.
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="bg-primary py-12 px-4 text-center text-white">
        <h2 className="text-2xl sm:text-3xl font-bold text-white mb-3">Need Legal Guidance Right Now?</h2>
        <p className="text-white/80 mb-6 max-w-lg mx-auto text-sm sm:text-base">
          Describe your issue to Nyaya Mitra and receive immediate statutory citations and your step-by-step action plan.
        </p>
        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          <Link to="/ask">
            <Button variant="accent" size="lg" className="w-full sm:w-auto">
              Ask Nyaya Mitra Now
              <ArrowRight size={16} />
            </Button>
          </Link>
          <Link to="/helplines">
            <Button variant="secondary" size="lg" className="w-full sm:w-auto bg-white/10 border-white/30 text-white hover:bg-white/20 hover:text-white">
              <Phone size={16} />
              See helplines
            </Button>
          </Link>
        </div>
      </section>
    </div>
  );
}
