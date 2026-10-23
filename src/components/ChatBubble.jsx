/**
 * ChatBubble.jsx — A Single Chat Message
 *
 * Compact, clean chat rendering (styled with the "nm-*" tokens):
 *   - User messages: right-aligned, light tinted bubble
 *   - AI messages: plain text on the background with a small avatar,
 *     markdown for lists / bold / code, a compact interactive action plan,
 *     statutory citation cards, and muted action icons shown on hover
 *     (copy, regenerate, read aloud, thumbs up / down)
 *
 * Props:
 *   role         — 'user' or 'ai'
 *   message      — { text, steps?, citations?, followUp?, done? }
 *   onRegenerate — optional; when given, a Regenerate icon is shown
 */

import React, { useState } from 'react';
import CitationBadge from './CitationBadge';
import MarkdownText from './MarkdownText'; // Renders lists, bold and code in AI replies
import {
  ShieldCheck, Bot, CheckCircle2, Copy, Check, RefreshCw,
  Volume2, VolumeX, ThumbsUp, ThumbsDown, FileText, ChevronDown, ChevronUp, Clock
} from 'lucide-react';

export default function ChatBubble({ role, message, onRegenerate }) {
  const isUser = role === 'user';
  const isStreaming = message.done === false;

  const [copied, setCopied] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [feedback, setFeedback] = useState(null);
  const [showPlan, setShowPlan] = useState(true);
  const [completedSteps, setCompletedSteps] = useState({});
  const [copiedDraft, setCopiedDraft] = useState(false);

  // Copy full AI response
  const handleCopy = () => {
    const fullText = `${message.text}\n\n${
      message.steps ? 'Action Steps:\n' + message.steps.map((s, i) => `${i + 1}. ${s}`).join('\n') : ''
    }`;
    navigator.clipboard.writeText(fullText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Text to Speech
  const handleSpeak = () => {
    if (!('speechSynthesis' in window)) return;

    if (speaking) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }

    const textToSpeak = `${message.text}. ${
      message.steps ? 'Immediate action steps: ' + message.steps.join('. ') : ''
    }`;

    const utterance = new SpeechSynthesisUtterance(textToSpeak);
    utterance.rate = 1.0;
    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(utterance);
  };

  // Toggle checklist step
  const toggleStep = (index) => {
    setCompletedSteps((prev) => ({
      ...prev,
      [index]: !prev[index],
    }));
  };

  const totalSteps = message.steps?.length || 0;
  const doneCount = Object.values(completedSteps).filter(Boolean).length;
  const progressPercent = totalSteps > 0 ? Math.round((doneCount / totalSteps) * 100) : 0;

  // Copy complaint letter template
  const handleCopyDraft = () => {
    const draftText = `To,
The Cybercrime Reporting Officer / Bank Nodal Officer
Subject: Formal Complaint Regarding Cyber Fraud

Respected Sir/Madam,

I wish to formally report a cybercrime incident that occurred recently:
Summary: ${message.text}

Statutory Violations Cited:
${(message.citations || []).map((c) => `- ${c.section} (${c.act}): ${c.description}`).join('\n') || '- BNS 2023 & IT Act 2000 Provisions'}

Action Taken So Far:
${(message.steps || []).map((s, i) => `${i + 1}. ${s}`).join('\n')}

I request your prompt intervention to trace the transaction, freeze fraudulent accounts, and assist in fund recovery under established cyber protocols.

Yours sincerely,
[Your Name / Contact Info]`;

    navigator.clipboard.writeText(draftText);
    setCopiedDraft(true);
    setTimeout(() => setCopiedDraft(false), 2500);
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

  return (
    <div className="nm-rise nm-msg flex items-start gap-nm-4 mb-nm-8">
      {/* Bot Avatar */}
      <div className="w-nm-icon-box h-nm-icon-box rounded-nm-sm bg-nm-accent-soft text-nm-accent flex items-center justify-center shrink-0">
        <Bot className="nm-icon-sm" />
      </div>

      <div className="flex-1 min-w-0">
        {/* Reply text — plain on the background, no box */}
        <div className="text-nm-text text-nm-base pt-nm-1">
          <MarkdownText text={message.text} />
          {isStreaming && (
            <span className="inline-block w-0.5 h-4 bg-nm-accent ml-0.5 align-middle animate-pulse" />
          )}
        </div>

        {/* The agent needs one more fact to give a precise answer */}
        {message.followUp && (
          <p className="mt-nm-4 text-nm-sm text-nm-text-2 border-l-2 border-nm-accent pl-nm-4">
            {message.followUp}
          </p>
        )}

        {/* IN-CHAT INTERACTIVE ACTION PLAN CONTAINER */}
        {message.steps && message.steps.length > 0 && (
          <div className="mt-nm-6 rounded-nm-md border border-nm-border bg-nm-surface overflow-hidden">

            {/* Action Plan Header Bar */}
            <div className="px-nm-5 py-nm-4 border-b border-nm-border flex items-center justify-between gap-nm-3 flex-wrap">
              <div className="flex items-center gap-nm-4">
                <div className="w-nm-icon-box h-nm-icon-box rounded-nm-sm bg-nm-accent-soft text-nm-accent flex items-center justify-center shrink-0">
                  <CheckCircle2 className="nm-icon-sm" />
                </div>
                <div>
                  <h4 className="text-nm-sm font-semibold text-nm-text">
                    Your Immediate Action Plan
                  </h4>
                  <p className="text-nm-xs text-nm-muted flex items-center gap-nm-1">
                    <Clock className="nm-icon-sm" /> Golden Hour Protocol
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-nm-3">
                {/* Progress Badge */}
                <span className="text-nm-xs font-medium bg-nm-accent-soft text-nm-accent px-nm-4 py-nm-1 rounded-nm-sm">
                  {doneCount}/{totalSteps} Completed ({progressPercent}%)
                </span>

                <button
                  onClick={() => setShowPlan(!showPlan)}
                  className="w-nm-icon-box h-nm-icon-box flex items-center justify-center text-nm-muted hover:text-nm-text rounded-nm-sm hover:bg-nm-subtle transition-colors"
                  aria-label={showPlan ? 'Collapse action plan' : 'Expand action plan'}
                >
                  {showPlan ? <ChevronUp className="nm-icon-md" /> : <ChevronDown className="nm-icon-md" />}
                </button>
              </div>
            </div>

            {/* Progress Bar Line */}
            <div className="w-full bg-nm-border h-1">
              <div
                className="bg-nm-accent h-1 transition-all duration-300"
                style={{ width: `${progressPercent}%` }}
              ></div>
            </div>

            {/* Expandable Action Plan Body */}
            {showPlan && (
              <div className="p-nm-5">
                <p className="text-nm-xs text-nm-muted mb-nm-4">
                  Follow and mark each step as you act:
                </p>

                <ul className="space-y-nm-3 mb-nm-5">
                  {message.steps.map((step, i) => {
                    const isDone = !!completedSteps[i];
                    return (
                      <li
                        key={i}
                        onClick={() => toggleStep(i)}
                        className={`flex items-start gap-nm-4 p-nm-5 rounded-nm-md border transition-colors cursor-pointer select-none ${isDone
                          ? 'bg-nm-accent-soft border-nm-border text-nm-muted'
                          : 'bg-nm-surface border-nm-border hover:border-nm-accent text-nm-text'
                          }`}
                      >
                        <input
                          type="checkbox"
                          checked={isDone}
                          onChange={() => { }} // handled by parent div onClick
                          className="mt-0.5 h-4 w-4 accent-nm-accent cursor-pointer shrink-0"
                        />
                        <div className="flex-1 min-w-0">
                          <span className={`text-nm-sm block break-words ${isDone ? 'line-through text-nm-muted' : 'text-nm-text-2'}`}>
                            <strong className="mr-1 text-nm-accent font-semibold">Step {i + 1}:</strong> {step}
                          </span>
                        </div>
                      </li>
                    );
                  })}
                </ul>

                {/* Copy Formal Complaint Draft Button inside Action Plan */}
                <div className="pt-nm-5 border-t border-nm-border flex items-center justify-between flex-wrap gap-nm-3">
                  <span className="text-nm-xs text-nm-muted">
                    Need a formal letter format for police or bank?
                  </span>

                  <button
                    onClick={handleCopyDraft}
                    className="inline-flex items-center gap-nm-3 h-nm-control-sm px-nm-6 rounded-nm-md bg-nm-accent hover:bg-nm-accent-hover text-nm-on-accent font-medium text-nm-xs transition-colors"
                  >
                    {copiedDraft ? <Check className="nm-icon-sm" /> : <FileText className="nm-icon-sm" />}
                    <span>{copiedDraft ? 'Complaint Draft Copied!' : 'Copy Complaint Draft'}</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Legal Citations */}
        {message.citations && message.citations.length > 0 && (
          <div className="mt-nm-6">
            <p className="text-nm-xs font-semibold text-nm-muted uppercase tracking-wider mb-nm-4 flex items-center gap-nm-3">
              <ShieldCheck className="nm-icon-sm text-nm-accent" /> Applicable Legal Provisions
            </p>
            <div className="space-y-nm-3">
              {message.citations.map((c, i) => (
                <CitationBadge
                  key={i}
                  section={c.section}
                  act={c.act}
                  description={c.description}
                />
              ))}
            </div>
          </div>
        )}

        {/* Reply actions — small, muted icons, revealed on hover (always visible on touch) */}
        <div className="nm-actions mt-nm-4 -ml-nm-3 flex items-center gap-nm-1">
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
