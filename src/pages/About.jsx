/**
 * About.jsx — About Page
 *
 * Provides full context about the Nyaya Mitra project to users:
 *   - Mission & vision
 *   - Four core pillars (values/features)
 *   - The Indian statutory laws that power the AI responses
 *   - Technical architecture
 *   - FAQs
 *   - A legal disclaimer
 *   - A final CTA (call-to-action) section
 *
 * This is a purely static page — no state, no side effects, no API calls.
 * All data is defined at the top level in the CORE_PILLARS, LEGAL_FRAMEWORK,
 * and FAQS arrays to keep the JSX clean and easy to update.
 */

import React from 'react';
import { Link } from 'react-router-dom';
import {
  Scale,
  ShieldCheck,
  BookOpen,
  Cpu,
  CheckCircle2,
  HelpCircle,
  ArrowRight,
  Lock,
  FileText,
  AlertTriangle,
  Phone,
  ExternalLink,
  Users,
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
    title: 'Victom-Centric Legal Empowerment',
    desc: 'Designed specifically to help individuals navigate complex cyber fraud, financial scams, identity theft, and harassment without legal jargon.',
    color: 'bg-blue-50 text-blue-600 border-blue-100',
  },
  {
    icon: BookOpen,
    title: 'Grounded in BNS 2023 & IT Act',
    desc: 'Every response matches offences to relevant sections of Bharatiya Nyaya Sanhita (BNS) 2023 and the Information Technology Act 2000.',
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
 * LEGAL_FRAMEWORK — Data for the "Statutory Laws Covered" section.
 * An array of law-act objects, each containing an array of specific sections.
 * This mirrors the structure of legalData.js but is embedded here for the About page.
 */
const LEGAL_FRAMEWORK = [
  {
    title: 'Bharatiya Nyaya Sanhita (BNS) 2023',
    sections: [
      { code: 'Section 318(4)', name: 'Cheating & Dishonestly Inducing Delivery of Property', detail: 'Financial frauds, UPI scams, fake investment portals' },
      { code: 'Section 319', name: 'Cheating by Personation', detail: 'Fake bank calls, spoofed customer care, impersonating officials' },
      { code: 'Section 336', name: 'Forgery for Purpose of Cheating', detail: 'Fake documents, altered payment screenshots, counterfeit loans' },
      { code: 'Section 308', name: 'Extortion', detail: 'Blackmail via compromised media, fake loan app harassment' },
    ],
  },
  {
    title: 'Information Technology Act (IT Act) 2000',
    sections: [
      { code: 'Section 66D', name: 'Punishment for Cheating by Personation using Computer Resource', detail: 'Phishing, spoofed websites, identity fraud online' },
      { code: 'Section 66C', name: 'Identity Theft & Password Theft', detail: 'Stolen login credentials, compromised OTPs, SIM swapping' },
      { code: 'Section 43', name: 'Penalty for Damage to Computer System', detail: 'Malware infection, unauthorized access, ransomware' },
      { code: 'Section 67', name: 'Publishing Obscene Material electronically', detail: 'Cyberstalking, non-consensual image sharing, harassment' },
    ],
  },
];

/**
 * FAQS — Frequently asked questions displayed in the FAQ accordion section.
 * Each entry has:
 *   q — the question text
 *   a — the answer text
 */
const FAQS = [
  {
    q: 'Is Nyay Mitra a substitute for a lawyer or legal counsel?',
    a: 'No. Nyay Mitra provides instant AI-powered legal awareness, statutory citations, and action steps for cybercrime victims. For representation in court or formal legal proceedings, please consult a registered advocate.',
  },
  {
    q: 'What should I do immediately after losing money in a cyber fraud?',
    a: 'Dial 1930 immediately to register a complaint with the National Cyber Crime Reporting Portal within the "Golden Hour". Contact your bank to block your cards/UPI handles and preserve all screenshots, transaction IDs, and SMS logs.',
  },
  {
    q: 'How does Nyay Mitra handle my query?',
    a: 'Nyay Mitra uses AI legal models trained on Indian statutory law (BNS 2023, IT Act 2000, RBI Guidelines) to analyze your description, pinpoint applicable legal remedies, and generate a customized action plan.',
  },
  {
    q: 'Is Nyay Mitra free to use?',
    a: 'Yes, Nyay Mitra is an open legal awareness initiative dedicated to empowering citizens of India against digital crimes.',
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
            <span>About Nyay Mitra</span>
          </div>

          <h1 className="text-3xl sm:text-5xl font-bold mb-6 text-white leading-tight">
            Democratizing Cyber Law Access for Every Indian Citizen
          </h1>

          <p className="text-lg sm:text-xl text-white/80 max-w-3xl mx-auto leading-relaxed mb-8">
            Nyay Mitra (न्याय मित्र) is an AI-driven digital legal assistant built to empower victims of cybercrime and online financial fraud with immediate, trustworthy, and actionable legal guidance under Indian law.
          </p>

          <div className="flex flex-wrap items-center justify-center gap-4 text-sm text-white/90">
            <div className="flex items-center gap-2 bg-white/10 px-3.5 py-1.5 rounded-lg border border-white/15">
              <CheckCircle2 size={16} className="text-emerald-400" /> BNS 2023 Compliant
            </div>
            <div className="flex items-center gap-2 bg-white/10 px-3.5 py-1.5 rounded-lg border border-white/15">
              <CheckCircle2 size={16} className="text-emerald-400" /> IT Act 2000 Grounded
            </div>
            <div className="flex items-center gap-2 bg-white/10 px-3.5 py-1.5 rounded-lg border border-white/15">
              <CheckCircle2 size={16} className="text-emerald-400" /> RBI Ombudsman Aligned
            </div>
          </div>
        </div>
      </section>

      {/* Mission & Vision */}
      <section className="py-14 px-4 sm:px-6 max-w-5xl mx-auto">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 items-center">
          <div>
            <span className="text-xs font-bold text-primary tracking-wider uppercase bg-primary-50 px-3 py-1 rounded-full border border-primary-100">
              Our Purpose
            </span>
            <h2 className="text-2xl sm:text-3xl font-bold text-neutral-heading mt-3 mb-4">
              Closing the Gap Between Cyber Crime & Legal Remedies
            </h2>
            <p className="text-neutral-body leading-relaxed mb-4">
              Every day, thousands of Indians fall victim to UPI frauds, fake loan apps, phishing, and online extortion. Most victims panic, unsure of which laws apply, how to report, or how to recover lost funds.
            </p>
            <p className="text-neutral-body leading-relaxed mb-6">
              Nyay Mitra bridge this awareness gap by translating complex statutory codes into plain language and structured step-by-step action plans in real-time.
            </p>

            <Link to="/ask">
              <Button variant="primary" size="md">
                Try Ask Nyay Mitra
                <ArrowRight size={16} />
              </Button>
            </Link>
          </div>

          <div className="bg-white p-6 sm:p-8 rounded-2xl border border-slate-200 shadow-sm space-y-4">
            <div className="flex items-start gap-4">
              <div className="w-10 h-10 rounded-xl bg-primary-50 text-primary flex items-center justify-center shrink-0 font-bold">
                01
              </div>
              <div>
                <h3 className="font-semibold text-neutral-heading mb-1">Instant Statute Citation</h3>
                <p className="text-sm text-neutral-body">Identifies exact sections of BNS 2023 and IT Act 2000 matching your complaint.</p>
              </div>
            </div>

            <div className="border-t border-slate-100 pt-4 flex items-start gap-4">
              <div className="w-10 h-10 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center shrink-0 font-bold">
                02
              </div>
              <div>
                <h3 className="font-semibold text-neutral-heading mb-1">Empowering Complaint Generation</h3>
                <p className="text-sm text-neutral-body">Generates structured formal complaint drafts ready to submit to 1930 / cybercrime.gov.in.</p>
              </div>
            </div>

            <div className="border-t border-slate-100 pt-4 flex items-start gap-4">
              <div className="w-10 h-10 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center shrink-0 font-bold">
                03
              </div>
              <div>
                <h3 className="font-semibold text-neutral-heading mb-1">Evidence Preservation Guide</h3>
                <p className="text-sm text-neutral-body">Teaches you what evidence (screenshots, headers, transaction IDs) is legally admissible.</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Four Pillars */}
      <section className="py-14 bg-white border-y border-slate-200">
        <div className="max-w-5xl mx-auto px-4 sm:px-6">
          <div className="text-center mb-10">
            <h2 className="section-heading text-2xl sm:text-3xl">Core Pillars of Nyay Mitra</h2>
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

      {/* Statutory Legal Coverage */}
      <section className="py-14 px-4 sm:px-6 max-w-5xl mx-auto">
        <div className="text-center mb-10">
          <h2 className="section-heading text-2xl sm:text-3xl">Statutory Laws Covered</h2>
          <p className="text-neutral-body max-w-2xl mx-auto">
            Nyay Mitra maps cyber offences to the latest codified laws of India.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {LEGAL_FRAMEWORK.map((framework) => (
            <div key={framework.title} className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
              <div className="flex items-center gap-2 mb-4 pb-3 border-b border-slate-100">
                <FileText size={20} className="text-primary" />
                <h3 className="font-bold text-neutral-heading text-lg">{framework.title}</h3>
              </div>
              <div className="space-y-4">
                {framework.sections.map((sec) => (
                  <div key={sec.code} className="bg-slate-50 p-3.5 rounded-xl border border-slate-100">
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-bold text-xs bg-primary-100 text-primary px-2.5 py-0.5 rounded-md">
                        {sec.code}
                      </span>
                    </div>
                    <h4 className="font-semibold text-sm text-neutral-heading mb-1">{sec.name}</h4>
                    <p className="text-xs text-neutral-body leading-relaxed">{sec.detail}</p>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Technical Architecture */}
      <section className="py-14 bg-slate-900 text-white">
        <div className="max-w-5xl mx-auto px-4 sm:px-6">
          <div className="text-center mb-10">
            <div className="inline-flex items-center gap-2 bg-white/10 px-3 py-1 rounded-full text-xs text-primary-200 mb-3">
              <Cpu size={14} /> Technology Stack
            </div>
            <h2 className="text-2xl sm:text-3xl font-bold text-white mb-3">How Nyay Mitra is Powered</h2>
            <p className="text-white/70 max-w-xl mx-auto text-sm">
              Modern asynchronous engineering coupled with domain-specific AI reasoning.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 text-center">
            <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
              <div className="w-12 h-12 rounded-xl bg-primary-500/20 text-primary-300 flex items-center justify-center mx-auto mb-4">
                <Cpu size={24} />
              </div>
              <h3 className="font-semibold text-white mb-2">FastAPI Backend</h3>
              <p className="text-xs text-white/70 leading-relaxed">
                Asynchronous Python microservices for high throughput query analysis and legal document search.
              </p>
            </div>

            <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
              <div className="w-12 h-12 rounded-xl bg-emerald-500/20 text-emerald-300 flex items-center justify-center mx-auto mb-4">
                <BookOpen size={24} />
              </div>
              <h3 className="font-semibold text-white mb-2">Legal RAG & Prompting</h3>
              <p className="text-xs text-white/70 leading-relaxed">
                Retrieval-Augmented Generation referencing official legal statutes (BNS 2023 & IT Act 2000).
              </p>
            </div>

            <div className="bg-white/5 border border-white/10 rounded-2xl p-6">
              <div className="w-12 h-12 rounded-xl bg-amber-500/20 text-amber-300 flex items-center justify-center mx-auto mb-4">
                <Zap size={24} />
              </div>
              <h3 className="font-semibold text-white mb-2">React & Vite Frontend</h3>
              <p className="text-xs text-white/70 leading-relaxed">
                Fast, responsive user interface with real-time streaming output and interactive action plans.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Frequently Asked Questions */}
      <section className="py-14 px-4 sm:px-6 max-w-4xl mx-auto">
        <div className="text-center mb-10">
          <h2 className="section-heading text-2xl sm:text-3xl">Frequently Asked Questions</h2>
          <p className="text-neutral-body">Common questions about Nyay Mitra and legal cyber assistance.</p>
        </div>

        <div className="space-y-4">
          {FAQS.map(({ q, a }) => (
            <div key={q} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
              <h3 className="font-semibold text-neutral-heading flex items-center gap-2 text-base mb-2">
                <HelpCircle size={18} className="text-primary shrink-0" />
                {q}
              </h3>
              <p className="text-sm text-neutral-body leading-relaxed pl-6">{a}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Important Disclaimer Banner */}
      <section className="max-w-4xl mx-auto px-4 sm:px-6 mb-14">
        <div className="bg-amber-50 border border-amber-200 rounded-2xl p-5 flex items-start gap-4">
          <AlertTriangle size={24} className="text-amber-600 shrink-0 mt-0.5" />
          <div className="text-xs text-amber-900 leading-relaxed">
            <span className="font-bold text-sm block mb-1">Official Legal Disclaimer</span>
            Nyay Mitra is an AI-powered legal information tool built for educational and immediate emergency guidance purposes. It does not constitute formal legal advice or create an attorney-client relationship. For formal legal proceedings, court representation, or detailed legal opinions, please consult a certified legal advocate.
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="bg-primary py-12 px-4 text-center text-white">
        <h2 className="text-2xl sm:text-3xl font-bold mb-3">Need Legal Guidance Right Now?</h2>
        <p className="text-white/80 mb-6 max-w-lg mx-auto text-sm sm:text-base">
          Describe your issue to Nyay Mitra and receive immediate statutory citations and your step-by-step action plan.
        </p>
        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          <Link to="/ask">
            <Button variant="accent" size="lg" className="w-full sm:w-auto shadow-lg">
              Ask Nyay Mitra Now
              <ArrowRight size={18} />
            </Button>
          </Link>
          <a href="https://cybercrime.gov.in" target="_blank" rel="noopener noreferrer">
            <Button variant="secondary" size="lg" className="w-full sm:w-auto bg-white/10 border-white/30 text-white hover:bg-white/20">
              National Cybercrime Portal <ExternalLink size={16} />
            </Button>
          </a>
        </div>
      </section>
    </div>
  );
}
