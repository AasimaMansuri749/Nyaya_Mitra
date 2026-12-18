/**
 * ChatBubble.jsx — A Single Chat Message
 *
 * Plain, readable chat rendering (styled with the "nm-*" tokens):
 *   - User messages: right-aligned, light tinted bubble
 *   - AI messages: text on the background with a small avatar. When the question is about fraud the reply is
 *     a short guide, one heading per part, in this order:
 *       About this fraud · Your situation · Immediate steps · Who to contact · Documents to keep ready ·
 *       Important to know · Complaint templates (full text + copy button) · Legal provisions
 *   - Muted action icons on hover: copy, regenerate, read aloud, thumbs up / down
 *
 * Props:
 *   role         — 'user' or 'ai'
 *   message      — { text, steps?, citations?, followUp?, guide?, done?, links?, suggestions? }
 *                  guide = { title, explanation, steps, contacts, documents, documents_tip, key_info, templates }
 *                  links = [{ label, to }]  pages of this website the reply points to (shown as buttons)
 *                  suggestions = [question] questions the user can click to ask next (shown when onSuggest is given)
 *   onRegenerate — optional; when given, a Regenerate icon is shown
 *   onSuggest    — optional; called with the question text when a suggestion chip is clicked
 */

import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import MarkdownText from './MarkdownText'; // Renders lists, bold and code in AI replies
import {
  Bot, Copy, Check, RefreshCw, Volume2, VolumeX, ThumbsUp, ThumbsDown, ArrowUpRight
} from 'lucide-react';

// A heading with the content under it
function Section({ title, children }) {
  return (
    <section className="mt-nm-7">
      <h4 className="text-nm-sm font-semibold text-nm-text mb-nm-3">{title}</h4>
      {children}
    </section>
  );
}

// "Copy" button that confirms for two seconds
function CopyButton({ text, label = 'Copy text' }) {
  const [copied, setCopied] = useState(false);
  const handleCopy = () => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };
  return (
    <button
      type="button"
      onClick={handleCopy}
      className="inline-flex items-center gap-nm-2 h-nm-control-sm px-nm-5 rounded-nm-md border border-nm-border-strong bg-nm-surface text-nm-xs font-medium text-nm-text-2 hover:bg-nm-subtle hover:text-nm-text transition-colors duration-nm"
    >
      {copied ? <Check className="nm-icon-sm text-nm-accent" /> : <Copy className="nm-icon-sm" />}
      <span>{copied ? 'Copied' : label}</span>
    </button>
  );
}

// The guide as one block of plain text (used by the copy and read-aloud icons)
function guideToText(message) {
  const g = message.guide;
  const numbered = (items) => items.map((s, i) => `${i + 1}. ${s}`).join('\n');
  const bullets = (items) => items.map((s) => `- ${s}`).join('\n');
  const parts = [];
  if (g?.explanation) parts.push(g.explanation);
  if (message.text) parts.push(message.text);
  const steps = g?.steps || message.steps || [];
  if (steps.length) parts.push(`Immediate steps:\n${numbered(steps)}`);
  if (g?.contacts?.length) {
    parts.push(`Who to contact:\n${bullets(g.contacts.map((c) => `${c.name}: ${c.how}. ${c.when}`))}`);
  }
  if (g?.documents?.length) parts.push(`Documents to keep ready:\n${bullets(g.documents)}`);
  if (g?.key_info?.length) parts.push(`Important to know:\n${bullets(g.key_info)}`);
  return parts.join('\n\n');
}

export default function ChatBubble({ role, message, onRegenerate, onSuggest }) {
  const isUser = role === 'user';
  const isStreaming = message.done === false;

  const [copied, setCopied] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [feedback, setFeedback] = useState(null);

  // Copy the whole reply
  const handleCopy = () => {
    navigator.clipboard.writeText(guideToText(message));
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Text to Speech (reads the explanation, the situation and the steps, not the letters)
  const handleSpeak = () => {
    if (!('speechSynthesis' in window)) return;

    if (speaking) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }

    const steps = message.guide?.steps || message.steps || [];
    const textToSpeak = `${message.text}. ${steps.length ? 'Immediate steps: ' + steps.join('. ') : ''}`;

    const utterance = new SpeechSynthesisUtterance(textToSpeak);
    utterance.rate = 1.0;
    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(utterance);
  };

  if (isUser) {
    return (
      <div className="nm-rise flex justify-end mb-nm-7">
        <div className="max-w-[85%] bg-nm-accent-soft text-nm-text rounded-nm-lg px-nm-6 py-nm-4">
          <p className="text-nm-base whitespace-pre-wrap break-words">{message.text}</p>
        </div>
      </div>
    );
  }

  const guide = message.guide;
  const steps = guide?.steps || message.steps || [];
  // A follow-up reply carries only the part of the guide it needs (e.g. just the letters), without the
  // "About this fraud" explanation, which is shown once at the start of the chat.
  const showAbout = Boolean(guide?.explanation);

  return (
    <div className="nm-rise nm-msg flex items-start gap-nm-4 mb-nm-8">
      {/* Bot Avatar */}
      <div className="w-nm-icon-box h-nm-icon-box rounded-nm-sm bg-nm-accent-soft text-nm-accent flex items-center justify-center shrink-0">
        <Bot className="nm-icon-sm" />
      </div>

      <div className="flex-1 min-w-0">
        {/* What kind of fraud this is and how it works */}
        {showAbout && (
          <div className="pt-nm-1">
            <h4 className="text-nm-sm font-semibold text-nm-text mb-nm-3">About this fraud: {guide.title}</h4>
            <p className="text-nm-base text-nm-text">{guide.explanation}</p>
          </div>
        )}

        {/* The AI's answer from the legal sources, applied to this user */}
        <div className={showAbout ? 'mt-nm-7' : 'pt-nm-1'}>
          {showAbout && <h4 className="text-nm-sm font-semibold text-nm-text mb-nm-3">Your situation and your rights</h4>}
          <div className="text-nm-text text-nm-base">
            <MarkdownText text={message.text} />
            {isStreaming && (
              <span className="inline-block w-0.5 h-4 bg-nm-accent ml-0.5 align-middle animate-pulse" />
            )}
          </div>
        </div>

        {/* The agent needs one more fact to give a precise answer */}
        {message.followUp && (
          <div className="mt-nm-5 text-nm-base text-nm-text border-l-2 border-nm-accent pl-nm-5">
            <MarkdownText text={message.followUp} />
          </div>
        )}

        {/* Immediate steps — a plain numbered list */}
        {steps.length > 0 && (
          <Section title="Immediate steps">
            <ol className="list-decimal pl-nm-8 space-y-nm-3 text-nm-base text-nm-text">
              {steps.map((step, i) => (
                <li key={i} className="pl-nm-1 break-words">{step}</li>
              ))}
            </ol>
          </Section>
        )}

        {guide?.contacts?.length > 0 && (
          <Section title="Who to contact">
            <ul className="list-disc pl-nm-8 space-y-nm-3 text-nm-base text-nm-text">
              {guide.contacts.map((c) => (
                <li key={c.name} className="pl-nm-1 break-words">
                  <strong className="font-semibold">{c.name}</strong> — {c.how}.{' '}
                  <span className="text-nm-text-2">{c.when}</span>
                </li>
              ))}
            </ul>
          </Section>
        )}

        {guide?.documents?.length > 0 && (
          <Section title="Documents to keep ready for the FIR or complaint">
            <ul className="list-disc pl-nm-8 space-y-nm-2 text-nm-base text-nm-text">
              {guide.documents.map((d) => (
                <li key={d} className="pl-nm-1 break-words">{d}</li>
              ))}
            </ul>
            <p className="mt-nm-3 text-nm-sm text-nm-text-2">{guide.documents_tip}</p>
          </Section>
        )}

        {guide?.key_info?.length > 0 && (
          <Section title="Important to know">
            <ul className="list-disc pl-nm-8 space-y-nm-3 text-nm-base text-nm-text">
              {guide.key_info.map((k) => (
                <li key={k} className="pl-nm-1 break-words">{k}</li>
              ))}
            </ul>
          </Section>
        )}

        {/* Complaint templates — the full text is shown, with a button to copy it */}
        {guide?.templates?.length > 0 && (
          <Section title="Complaint templates">
            <p className="text-nm-sm text-nm-text-2 mb-nm-4">
              Fill in the parts in [square brackets], then print it or paste it into an email or the portal.
            </p>
            <div className="space-y-nm-6">
              {guide.templates.map((t) => (
                <div key={t.title}>
                  <div className="flex items-center justify-between gap-nm-3 flex-wrap mb-nm-3">
                    <h5 className="text-nm-sm font-medium text-nm-text">{t.title}</h5>
                    <CopyButton text={t.text} />
                  </div>
                  <pre className="whitespace-pre-wrap break-words font-nm text-nm-sm text-nm-text bg-nm-subtle border border-nm-border rounded-nm-md p-nm-5 select-text">
                    {t.text}
                  </pre>
                </div>
              ))}
            </div>
          </Section>
        )}

        {/* Legal provisions — a plain list */}
        {message.citations && message.citations.length > 0 && (
          <Section title={message.mode === 'guide_only' ? 'Related legal provisions' : 'Legal provisions this is based on'}>
            <ul className="list-disc pl-nm-8 space-y-nm-2 text-nm-sm text-nm-text">
              {message.citations.map((c, i) => (
                <li key={i} className="pl-nm-1 break-words">
                  <strong className="font-semibold">{c.section}</strong> ({c.act}) — {c.description}
                </li>
              ))}
            </ul>
          </Section>
        )}

        {/* Pages of this website that help with this reply */}
        {message.links?.length > 0 && (
          <div className="mt-nm-6 flex flex-wrap gap-nm-3">
            {message.links.map((l) => (
              <Link
                key={l.to}
                to={l.to}
                className="inline-flex items-center gap-nm-2 h-nm-control-sm px-nm-5 rounded-nm-md border border-nm-border-strong bg-nm-surface text-nm-xs font-medium text-nm-text-2 hover:bg-nm-subtle hover:text-nm-text transition-colors duration-nm"
              >
                <span>{l.label}</span>
                <ArrowUpRight className="nm-icon-sm" />
              </Link>
            ))}
          </div>
        )}

        {/* Questions to ask next — click to send (latest reply only) */}
        {onSuggest && message.suggestions?.length > 0 && (
          <div className="mt-nm-6">
            <p className="text-nm-xs text-nm-muted mb-nm-3">You can ask next</p>
            <div className="flex flex-col items-start gap-nm-3">
              {message.suggestions.map((q) => (
                <button
                  key={q}
                  type="button"
                  onClick={() => onSuggest(q)}
                  className="text-left px-nm-5 py-nm-3 rounded-nm-lg border border-nm-border bg-nm-surface text-nm-sm text-nm-text-2 hover:bg-nm-subtle hover:text-nm-text transition-colors duration-nm"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Reply actions — small, muted icons, revealed on hover (always visible on touch) */}
        <div className="nm-actions mt-nm-6 -ml-nm-3 flex items-center gap-nm-1">
          <button
            onClick={handleCopy}
            className="nm-action-btn"
            title="Copy"
            aria-label="Copy response"
          >
            {copied ? <Check className="nm-icon-sm text-nm-accent" /> : <Copy className="nm-icon-sm" />}
          </button>

          {onRegenerate && (
            <button
              onClick={onRegenerate}
              className="nm-action-btn"
              title="Regenerate"
              aria-label="Regenerate response"
            >
              <RefreshCw className="nm-icon-sm" />
            </button>
          )}

          <button
            onClick={handleSpeak}
            className={`nm-action-btn ${speaking ? 'text-nm-accent bg-nm-accent-soft' : ''}`}
            title={speaking ? 'Stop' : 'Read aloud'}
            aria-label={speaking ? 'Stop reading aloud' : 'Read response aloud'}
          >
            {speaking ? <VolumeX className="nm-icon-sm" /> : <Volume2 className="nm-icon-sm" />}
          </button>

          <button
            onClick={() => setFeedback(feedback === 'up' ? null : 'up')}
            className={`nm-action-btn ${feedback === 'up' ? 'text-nm-accent bg-nm-accent-soft' : ''}`}
            title="Helpful"
            aria-label="Helpful response"
            aria-pressed={feedback === 'up'}
          >
            <ThumbsUp className="nm-icon-sm" />
          </button>
          <button
            onClick={() => setFeedback(feedback === 'down' ? null : 'down')}
            className={`nm-action-btn ${feedback === 'down' ? 'text-nm-danger bg-nm-danger-soft' : ''}`}
            title="Not helpful"
            aria-label="Not helpful"
            aria-pressed={feedback === 'down'}
          >
            <ThumbsDown className="nm-icon-sm" />
          </button>
        </div>
      </div>
    </div>
  );
}
