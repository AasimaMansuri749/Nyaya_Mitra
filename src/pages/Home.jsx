/**
 * Home.jsx — Landing / Home Page
 *
 * This is the first page users see when they visit the app.
 * It is divided into four visual sections:
 *   1. Hero banner — main headline and the main call-to-action
 *   2. "How it works" section — 3-step numbered flow
 *   3. Fraud types section — cards that open the matching scam guides in the Legal Library
 *   4. Bottom CTA banner — final call-to-action with two buttons
 *
 * Where details live (so they are not repeated here):
 *   - Helpline numbers and reporting portals: the strip above the page and /helplines
 *   - Laws, sections and scam guides: /library
 *
 * No state or side effects are used here — it is a "pure" presentational page.
 */

import React from 'react';
import { Link } from 'react-router-dom'; // Link navigates without a full page reload
import {
  MessageSquare,
  Phone,
  ArrowRight,
} from 'lucide-react'; // Icon library — each import is a React SVG icon component
import Button from '../components/Button'; // Our reusable styled button
import Card from '../components/Card';     // Our reusable card wrapper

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
    desc: 'Nyaya Mitra matches your situation to the relevant sections of Indian law and explains them clearly.',
  },
  {
    step: '3',
    title: 'Follow your action plan',
    desc: 'Receive a step-by-step checklist: whom to call, where to report, and what evidence to preserve.',
  },
];

/**
 * FRAUD_TYPES — The cards in the "Common fraud types" section.
 * Each one opens the scam guides in the Legal Library, where the details live.
 */
const FRAUD_TYPES = [
  {
    title: 'Banking & OTP Fraud',
    example: 'Caller claiming to be bank official asks for OTP',
    icon: '🏦',
  },
  {
    title: 'UPI Payment Fraud',
    example: 'UPI payment of ₹5,000 sent to unknown ID after prize message',
    icon: '📱',
  },
  {
    title: 'Fake Loan App Fraud',
    example: 'Paid ₹2,000 processing fee; app disappeared',
    icon: '💸',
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

        <div className="relative max-w-5xl mx-auto px-4 sm:px-6 py-16 sm:py-20">
          <h1 className="text-3xl sm:text-4xl lg:text-5xl font-bold mb-5 leading-tight text-white max-w-3xl">
            Empowering cybercrime victims with instant, trustworthy legal guidance.
          </h1>
          <p className="text-lg sm:text-xl text-white/80 leading-relaxed mb-8 max-w-2xl">
            Understand your rights, know the applicable laws, and take the right steps.
          </p>

          <div className="flex flex-col sm:flex-row gap-3">
            <Link to="/ask" id="cta-ask-nyay-mitra">
              <Button variant="accent" size="lg" className="w-full sm:w-auto">
                <MessageSquare size={16} />
                Ask Nyaya Mitra
                <ArrowRight size={16} />
              </Button>
            </Link>
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="py-14 bg-primary-50 border-b border-primary-100">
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
      <section className="py-14 px-4 sm:px-6 max-w-5xl mx-auto">
        <div className="text-center mb-10">
          <h2 className="section-heading text-2xl sm:text-3xl">Common fraud types</h2>
          <p className="text-neutral-body">
            Learn how these scams work, or <Link to="/ask" className="text-primary font-medium underline underline-offset-2">just ask Nyaya Mitra</Link>.
          </p>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          {FRAUD_TYPES.map(({ title, example, icon }) => (
            <Link key={title} to="/library?tab=scams" className="group">
              <Card className="h-full flex items-start gap-4 hover:shadow-card hover:border-primary/30 transition-all duration-200 cursor-pointer">
                <span className="text-2xl">{icon}</span>
                <div className="flex-1 min-w-0">
                  <h3 className="font-semibold text-neutral-heading group-hover:text-primary transition-colors mb-1">
                    {title}
                  </h3>
                  <p className="text-sm text-neutral-muted">{example}</p>
                </div>
                <ArrowRight size={16} className="text-neutral-muted group-hover:text-primary transition-colors shrink-0 mt-0.5" />
              </Card>
            </Link>
          ))}
        </div>
      </section>

      {/* Bottom CTA banner */}
      <section className="bg-primary py-12 px-4 text-center text-white">
        <h2 className="text-2xl sm:text-3xl font-bold text-white mb-3">Lost money to a scam? Start here.</h2>
        <p className="text-white/80 mb-6 max-w-lg mx-auto">
          Get instant guidance on your legal rights and exact next steps.
        </p>
        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          <Link to="/ask" id="cta-bottom-ask">
            <Button variant="accent" size="lg" className="w-full sm:w-auto">
              <MessageSquare size={16} />
              Ask Nyaya Mitra now
            </Button>
          </Link>
          <Link to="/helplines" id="cta-bottom-helplines">
            <Button
              variant="secondary"
              size="lg"
              className="w-full sm:w-auto bg-white/10 border-white/30 text-white hover:bg-white/20 hover:text-white"
            >
              <Phone size={16} />
              See helplines
            </Button>
          </Link>
        </div>
      </section>
    </div>
  );
}
