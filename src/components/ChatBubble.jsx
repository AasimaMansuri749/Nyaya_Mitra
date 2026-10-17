import React, { useState } from 'react';
import CitationBadge from './CitationBadge';
import {
  ShieldCheck, ArrowRight, User, Bot, CheckCircle2, Copy, Check,
  Volume2, VolumeX, ThumbsUp, ThumbsDown, FileText, ChevronDown, ChevronUp, AlertCircle, Clock, Sparkles
} from 'lucide-react';

/**
 * ChatBubble — displays a chat message bubble with interactive Action Plan rendered directly in chat
 * role: 'user' | 'ai'
 * message: { text, citations?: [{section, act, description}], steps?: string[] }
 */
export default function ChatBubble({ role, message }) {
  const isUser = role === 'user';
  const isStreaming = message.done === false;
  const [copied, setCopied] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [feedback, setFeedback] = useState(null); // 'up' | 'down' | null
  const [showPlan, setShowPlan] = useState(true); // default open for rich interactive plan
  const [completedSteps, setCompletedSteps] = useState({});
  const [copiedDraft, setCopiedDraft] = useState(false);

  const handleCopy = () => {
    const fullText = `${message.text}\n\n${message.steps ? 'Steps:\n' + message.steps.map((s, i) => `${i + 1}. ${s}`).join('\n') : ''
      }`;
    navigator.clipboard.writeText(fullText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleSpeak = () => {
    if (!('speechSynthesis' in window)) return;
    if (speaking) {
      window.speechSynthesis.cancel();
      setSpeaking(false);
      return;
    }
    const textToSpeak = `${message.text}. ${message.steps ? 'Immediate action steps: ' + message.steps.join('. ') : ''
      }`;
    const utterance = new SpeechSynthesisUtterance(textToSpeak);
    utterance.rate = 1.0;
    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);
    setSpeaking(true);
    window.speechSynthesis.speak(utterance);
  };

  const toggleStep = (index) => {
    setCompletedSteps((prev) => ({
      ...prev,
      [index]: !prev[index],
    }));
  };

  const totalSteps = message.steps ? message.steps.length : 0;
  const doneCount = Object.values(completedSteps).filter(Boolean).length;
  const progressPercent = totalSteps > 0 ? Math.round((doneCount / totalSteps) * 100) : 0;

  const handleCopyComplaintDraft = () => {
    const draftText = `SUBJECT: Formal Cybercrime Complaint & Fraud Notice\n\nRespected Sir/Madam,\n\nI am filing an urgent complaint regarding a cybercrime incident.\n\nIncident Overview:\n${message.text}\n\nApplicable Legal Sections:\n${message.citations ? message.citations.map(c => `- ${c.section} (${c.act}): ${c.description}`).join('\n') : 'BNS 2023 & IT Act 2000'
      }\n\nAction Plan Followed:\n${message.steps ? message.steps.map((s, i) => `${i + 1}. ${s}`).join('\n') : ''
      }\n\nI request you to immediately take necessary action, freeze fraudulent transactions, and record this official report.\n\nSincerely,\n[Your Name / Contact Number]`;

    navigator.clipboard.writeText(draftText);
    setCopiedDraft(true);
    setTimeout(() => setCopiedDraft(false), 2500);
  };

  if (isUser) {
    return (
      <div className="flex justify-end items-start gap-3 mb-6 group animate-fadeIn">
        <div className="max-w-[85%] sm:max-w-[75%]">
          <div className="bg-gradient-to-r from-primary-700 via-primary to-indigo-600 text-white rounded-3xl rounded-tr-xs px-5 py-3.5 shadow-md shadow-primary-900/10 hover:shadow-lg transition-all duration-200">
            <p className="leading-relaxed text-sm sm:text-base font-normal whitespace-pre-wrap">{message.text}</p>
          </div>
          <div className="flex items-center justify-end gap-1.5 mt-1 px-1">
            <span className="text-[11px] text-slate-400 font-medium">You</span>
          </div>
        </div>
        <div className="w-9 h-9 rounded-2xl bg-gradient-to-tr from-slate-800 to-slate-900 text-white flex items-center justify-center shrink-0 shadow-sm border border-slate-700/50 mt-0.5 font-semibold text-xs">
          <User size={16} />
        </div>
      </div>
    );
  }

  return (
    <div className="flex justify-start items-start gap-3 mb-7 group animate-fadeIn">
      {/* Bot Avatar */}
      <div className="w-10 h-10 rounded-2xl bg-gradient-to-br from-primary-600 via-primary to-indigo-700 text-white flex items-center justify-center shrink-0 shadow-md shadow-primary-500/20 ring-4 ring-primary-50 mt-0.5">
        <Bot size={21} />
      </div>

      <div className="max-w-[95%] sm:max-w-[88%] flex-1">
        {/* AI Header */}
        <div className="flex items-center justify-between gap-2 mb-2 flex-wrap">
          <div className="flex items-center gap-2">
            <span className="text-sm font-bold text-slate-900 tracking-tight flex items-center gap-1.5">
              Nyaya Mitra <Sparkles size={14} className="text-amber-500" />
            </span>
            {/* <span className="inline-flex items-center gap-1 text-[10px] font-bold uppercase tracking-wider text-emerald-700 bg-emerald-50 px-2.5 py-0.5 rounded-full border border-emerald-200/80"> */}
            {/* <ShieldCheck size={11} className="text-emerald-600" /> BNS & IT Act AI */}
            {/* </span> */}
          </div>
        </div>

        {/* Main AI Bubble Box */}
        <div className="bg-white border border-slate-200/90 rounded-3xl rounded-tl-xs p-5 sm:p-6 shadow-sm hover:shadow-md transition-all duration-200">
          <p className="text-slate-800 leading-relaxed text-sm sm:text-base mb-4 font-normal whitespace-pre-wrap">
            {message.text}
            {isStreaming && (
              <span className="inline-block w-0.5 h-4 bg-primary ml-0.5 align-middle animate-pulse" />
            )}
          </p>

          {/* IN-CHAT INTERACTIVE ACTION PLAN CONTAINER */}
          {message.steps && message.steps.length > 0 && (
            <div className="mb-5 rounded-2xl border border-slate-200/90 bg-gradient-to-b from-slate-900 via-slate-900 to-slate-950 text-white overflow-hidden shadow-lg">

              {/* Action Plan Header Bar */}
              <div className="px-5 py-3.5 bg-slate-900/90 backdrop-blur-sm border-b border-slate-800 flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <div className="p-1.5 rounded-xl bg-emerald-500/20 border border-emerald-500/30 text-emerald-400">
                    <CheckCircle2 size={18} />
                  </div>
                  <div>
                    <h4 className="text-xs sm:text-sm font-bold tracking-wide text-white">
                      Your Immediate Action Plan
                    </h4>
                    <p className="text-[11px] text-slate-400 flex items-center gap-1 mt-0.5">
                      <Clock size={11} className="text-amber-400" /> Golden Hour Protocol
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-2.5">
                  {/* Progress Badge */}
                  <span className="text-[11px] font-bold bg-emerald-500/20 text-emerald-300 px-3 py-1 rounded-full border border-emerald-500/30">
                    {doneCount}/{totalSteps} Completed ({progressPercent}%)
                  </span>

                  <button
                    onClick={() => setShowPlan(!showPlan)}
                    className="p-1.5 text-slate-400 hover:text-white rounded-lg hover:bg-slate-800 transition-colors"
                  >
                    {showPlan ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
                  </button>
                </div>
              </div>

              {/* Progress Bar Line */}
              <div className="w-full bg-slate-800 h-1.5">
                <div
                  className="bg-gradient-to-r from-emerald-500 to-teal-400 h-1.5 transition-all duration-300 shadow-sm shadow-emerald-500/50"
                  style={{ width: `${progressPercent}%` }}
                ></div>
              </div>

              {/* Expandable Action Plan Body */}
              {showPlan && (
                <div className="p-4 sm:p-5 bg-slate-900/50">
                  <p className="text-xs text-slate-400 mb-3.5 font-medium flex items-center gap-1.5">
                    <span>Follow and mark each step as you act:</span>
                  </p>

                  <ul className="space-y-2.5 mb-4">
                    {message.steps.map((step, i) => {
                      const isDone = !!completedSteps[i];
                      return (
                        <li
                          key={i}
                          onClick={() => toggleStep(i)}
                          className={`flex items-start gap-3 p-3.5 rounded-xl border transition-all cursor-pointer select-none ${isDone
                            ? 'bg-emerald-950/40 border-emerald-500/40 text-slate-300'
                            : 'bg-slate-800/60 border-slate-700/70 hover:border-primary-500/60 hover:bg-slate-800 text-slate-100'
                            }`}
                        >
                          <input
                            type="checkbox"
                            checked={isDone}
                            onChange={() => { }} // handled by parent div onClick
                            className="mt-0.5 h-4.5 w-4.5 rounded-md border-slate-600 text-emerald-500 focus:ring-emerald-500 bg-slate-900 cursor-pointer"
                          />
                          <div className="flex-1">
                            <span className={`text-xs sm:text-sm leading-relaxed block ${isDone ? 'line-through text-slate-400' : 'font-medium text-slate-200'}`}>
                              <strong className="mr-1 text-primary-300 font-semibold">Step {i + 1}:</strong> {step}
                            </span>
                          </div>
                        </li>
                      );
                    })}
                  </ul>

                  {/* Copy Formal Complaint Draft Button inside Action Plan */}
                  <div className="pt-3.5 border-t border-slate-800 flex items-center justify-between flex-wrap gap-2">
                    <span className="text-[11px] text-slate-400 font-medium">
                      Need a formal letter format for police or bank?
                    </span>

                    <button
                      onClick={handleCopyComplaintDraft}
                      className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-gradient-to-r from-primary-600 to-indigo-600 hover:from-primary hover:to-indigo-500 text-white font-semibold text-xs transition-all shadow-md shadow-primary-900/30 active:scale-95"
                    >
                      {copiedDraft ? <Check size={14} className="text-emerald-300" /> : <FileText size={14} />}
                      <span>{copiedDraft ? 'Complaint Draft Copied!' : 'Copy Complaint Draft'}</span>
                    </button>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Legal Citations */}
          {message.citations && message.citations.length > 0 && (
            <div className="border-t border-slate-100 pt-4 mt-2">
              <p className="text-xs font-bold text-slate-500 uppercase tracking-wider mb-2.5 flex items-center gap-1.5">
                <ShieldCheck size={13} className="text-primary" /> Applicable Legal Provisions
              </p>
              <div className="space-y-2">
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

          {/* AI Response Tools Bar */}
          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between flex-wrap gap-3">
            <div className="flex items-center gap-2 text-xs text-slate-600">
              {/* Copy button */}
              <button
                onClick={handleCopy}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-50 hover:bg-slate-100 text-slate-700 border border-slate-200/80 font-medium transition-all active:scale-95 shadow-2xs"
                title="Copy response to clipboard"
              >
                {copied ? <Check size={13} className="text-emerald-600" /> : <Copy size={13} />}
                <span>{copied ? 'Copied' : 'Copy'}</span>
              </button>

              {/* Text to Speech Read Aloud button */}
              <button
                onClick={handleSpeak}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl border font-medium transition-all active:scale-95 shadow-2xs ${speaking
                  ? 'bg-primary-50 text-primary border-primary-200 animate-pulse'
                  : 'bg-slate-50 hover:bg-slate-100 text-slate-700 border-slate-200/80'
                  }`}
                title="Read response aloud"
              >
                {speaking ? <VolumeX size={13} /> : <Volume2 size={13} />}
                <span>{speaking ? 'Stop' : 'Listen'}</span>
              </button>

              {/* Like / Dislike Feedback buttons */}
              <div className="flex items-center gap-1 ml-1 border-l border-slate-200/80 pl-2.5">
                <button
                  onClick={() => setFeedback(feedback === 'up' ? null : 'up')}
                  className={`p-1.5 rounded-lg hover:bg-slate-100 transition-colors ${feedback === 'up' ? 'text-emerald-600 bg-emerald-50' : 'text-slate-400'
                    }`}
                  title="Helpful response"
                >
                  <ThumbsUp size={14} />
                </button>
                <button
                  onClick={() => setFeedback(feedback === 'down' ? null : 'down')}
                  className={`p-1.5 rounded-lg hover:bg-slate-100 transition-colors ${feedback === 'down' ? 'text-rose-600 bg-rose-50' : 'text-slate-400'
                    }`}
                  title="Not helpful"
                >
                  <ThumbsDown size={14} />
                </button>
              </div>
            </div>
          </div>

        </div>
      </div>
    </div>
  );
}
