/**
 * Home.jsx — Landing / Home Page
 *
 * This is the first page users see when they visit the app.
 * It is divided into five visual sections:
 *   1. Hero banner — main headline, CTA button, helpline number
 *   2. Features section — three cards explaining what Nyaya Mitra does
 *   3. "How it works" section — 3-step numbered flow
 *   4. Fraud categories section — clickable cards for common fraud types
 *   5. Bottom CTA banner — final call-to-action with two buttons
 *
 * No state or side effects are used here — it is a "pure" presentational page.
 * All data is defined in the FEATURES, HOW_STEPS, and inline arrays below.
 */

import React from 'react';
import { Link } from 'react-router-dom'; // Link navigates without a full page reload
import {
  MessageSquare,
  BookOpen,
  ListChecks,
  Phone,
  ArrowRight,
  ShieldCheck,
} from 'lucide-react'; // Icon library — each import is a React SVG icon component
import Button from '../components/Button'; // Our reusable styled button
import Card from '../components/Card';     // Our reusable card wrapper

/**
 * FEATURES — Data for the "How Nyaya Mitra helps you" section.
 * Each entry describes one feature card shown in the 3-column grid.
 *   icon  — a lucide-react component (used as a JSX element below)
 *   title — the card heading
 *   desc  — the card body text
 *   color — Tailwind utility classes for the icon background and text colour
 */
const FEATURES = [
  {
    icon: ShieldCheck,
    title: 'Instant AI Guidance',
    desc: 'Get fast, AI-powered legal guidance based on BNS 2023 and IT Act 2000.',
    color: 'bg-blue-50 text-blue-600',
  },
  {
    icon: BookOpen,
    title: 'BNS & IT Act Citations',
    desc: 'Every answer cites the exact legal section so you know it\'s grounded in law, not opinion.',
    color: 'bg-primary-50 text-primary',
  },
  {
    icon: ListChecks,
    title: 'Step-by-Step Action Plan',
    desc: 'Know exactly what to do next: whom to call, what to report, and how to preserve evidence.',
    color: 'bg-amber-50 text-amber-600',
  },
];

/**
 * HOW_STEPS — Data for the "How it works" numbered step section.
 * Each entry has a step number, title, and description.
 */
const HOW_STEPS = [
  {
    step: '1',
    title: 'Describe what happened',
    desc: 'Type a brief description of the fraud in your own words.',
  },
  {
    step: '2',
    title: 'Get instant legal guidance',
    desc: 'Nyaya Mitra matches your situation to the applicable BNS and IT Act sections and explains them clearly.',
  },
  {
    step: '3',
    title: 'Follow your action plan',
    desc: 'Receive a step-by-step checklist: whom to call, where to report, and what evidence to preserve.',
  },
];

export default function Home() {
  return (
    <div className="min-h-screen">
      {/* Hero */}
      <section className="relative bg-gradient-to-br from-primary-900 via-primary-800 to-primary-700 text-white overflow-hidden">
        <div
          className="absolute inset-0 opacity-5"
          style={{
            backgroundImage:
              'radial-gradient(circle at 25% 50%, white 1px, transparent 1px), radial-gradient(circle at 75% 50%, white 1px, transparent 1px)',
            backgroundSize: '40px 40px',
          }}
        />

        <div className="relative max-w-5xl mx-auto px-4 sm:px-6 py-16 sm:py-24">
          {/* <div className="inline-flex items-center gap-2 bg-white/10 border border-white/20 rounded-full px-4 py-1.5 text-sm font-medium mb-6">
            <ShieldCheck size={15} className="text-primary-200" />
            <span>Powered by BNS 2023 & IT Act 2000</span>
          </div> */}

          <h1 className="text-3xl sm:text-4xl lg:text-5xl font-bold mb-5 leading-tight text-white max-w-3xl">
            Empowering cybercrime victims with instant, trustworthy legal guidance.
          </h1>
          <p className="text-lg sm:text-xl text-white/80 leading-relaxed mb-8 max-w-2xl">
            Understand your rights, know the applicable laws, and take the right steps.
          </p>

          <div className="flex flex-col sm:flex-row gap-3 mb-10">
            <Link to="/ask" id="cta-ask-nyay-mitra">
              <Button variant="accent" size="lg" className="w-full sm:w-auto shadow-lg">
                <MessageSquare size={20} />
                Ask Nyaya Mitra
                <ArrowRight size={18} />
              </Button>
            </Link>
          </div>

          <div className="inline-flex flex-wrap items-center gap-3 bg-white/10 border border-white/20 rounded-xl px-5 py-3.5">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-full bg-accent flex items-center justify-center">
                <Phone size={15} className="text-white" />
              </div>
              <div>
                <p className="text-xs text-white/70 leading-none">Emergency helpline:</p>
                <a href="tel:1930" className="text-2xl font-bold text-white hover:text-accent-200 transition-colors">
                  1930
                </a>
              </div>
            </div>
            <div className="hidden sm:block w-px h-8 bg-white/20" />
            <p className="text-sm text-white/70">National Cybercrime Reporting Portal</p>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-16 px-4 sm:px-6 max-w-5xl mx-auto">
        <div className="text-center mb-10">
          <h2 className="section-heading text-2xl sm:text-3xl">How Nyaya Mitra helps you</h2>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
          {FEATURES.map(({ icon: Icon, title, desc, color }) => (
            <Card key={title} className="hover:shadow-card transition-shadow duration-200">
              <div className={`w-10 h-10 rounded-xl ${color} flex items-center justify-center mb-4`}>
                <Icon size={20} />
              </div>
              <h3 className="font-semibold text-neutral-heading mb-2">{title}</h3>
              <p className="text-sm text-neutral-body leading-relaxed">{desc}</p>
            </Card>
          ))}
        </div>
      </section>

      {/* How it works */}
      <section className="py-16 bg-primary-50 border-y border-primary-100">
        <div className="max-w-5xl mx-auto px-4 sm:px-6">
          <div className="text-center mb-10">
            <h2 className="section-heading text-2xl sm:text-3xl">How it works</h2>
            <p className="text-neutral-body">Three steps to know your legal options and take action.</p>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
            {HOW_STEPS.map(({ step, title, desc }) => (
              <div key={step} className="relative">
                <div className="flex items-start gap-4">
                  <div className="w-10 h-10 rounded-full bg-primary text-white font-bold text-lg flex items-center justify-center shrink-0 shadow-sm">
                    {step}
                  </div>
                  <div>
                    <h3 className="font-semibold text-neutral-heading mb-1.5">{title}</h3>
                    <p className="text-sm text-neutral-body leading-relaxed">{desc}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Fraud categories quick access */}
      <section className="py-16 px-4 sm:px-6 max-w-5xl mx-auto">
        <div className="text-center mb-10">
          <h2 className="section-heading text-2xl sm:text-3xl">Common fraud types we cover</h2>
          <p className="text-neutral-body">Not sure which category fits? <Link to="/ask" className="text-primary font-medium underline underline-offset-2">Just ask Nyaya Mitra</Link>.</p>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {[
            {
              title: 'Banking & OTP Fraud',
              example: 'Caller claiming to be bank official asks for OTP',
              icon: '🏦',
              to: '/ask',
            },
            {
              title: 'UPI Payment Fraud',
              example: 'UPI payment of ₹5,000 sent to unknown ID after prize message',
              icon: '📱',
              to: '/ask',
            },
            {
              title: 'Fake Loan App Fraud',
              example: 'Paid ₹2,000 processing fee; app disappeared',
              icon: '💸',
              to: '/ask',
            },

          ].map(({ title, example, icon, to }) => (
            <Link key={title} to={to} className="group">
              <Card className="flex items-start gap-4 hover:shadow-card hover:border-primary/30 transition-all duration-200 cursor-pointer">
                <span className="text-2xl">{icon}</span>
                <div className="flex-1 min-w-0">
                  <h3 className="font-semibold text-neutral-heading group-hover:text-primary transition-colors mb-1">
                    {title}
                  </h3>
                  <p className="text-sm text-neutral-muted truncate">{example}</p>
                </div>
                <ArrowRight size={18} className="text-neutral-muted group-hover:text-primary transition-colors shrink-0 mt-0.5" />
              </Card>
            </Link>
          ))}
        </div>
      </section>

      {/* Bottom CTA banner */}
      <section className="bg-primary py-12 px-4 text-center text-white">
        <h2 className="text-2xl sm:text-3xl font-bold mb-3">Lost money to a scam? Start here.</h2>
        <p className="text-white/80 mb-6 max-w-lg mx-auto">
          Get instant AI-powered guidance on your legal rights and exact next steps.
        </p>
        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          <Link to="/ask" id="cta-bottom-helpline">
            <Button variant="accent" size="lg" className="w-full sm:w-auto shadow-lg">
              <MessageSquare size={20} />
              Ask Nyaya Mitra now
            </Button>
          </Link>
          <a href="tel:1930" id="cta-bottom-helpline">
            <Button
              variant="secondary"
              size="lg"
              className="w-full sm:w-auto bg-white/10 border-white/30 text-white hover:bg-white/20 hover:text-white"
            >
              <Phone size={20} />
              Call 1930
            </Button>
          </a>
        </div>
      </section>
    </div>
  );
}

