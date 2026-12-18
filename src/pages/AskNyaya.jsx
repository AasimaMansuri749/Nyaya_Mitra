/**
 * AskNyaya.jsx — AI Legal Assistant Interface
 *
 * A minimal chat console in the style of modern AI apps:
 *   1. A slim top bar: "Nyaya AI" on the left, new chat + menu on the right
 *   2. Empty state: logo, greeting and a few suggestion chips, with the
 *      input box centered right below them
 *   3. Once the chat starts: a scrollable conversation, and the input box
 *      pinned to the bottom of the screen
 *
 * Styling uses the compact "nm-*" design tokens (see src/index.css, .nm-chat).
 *
 * State used:
 *   input         — the current text in the textarea
 *   attachedFile  — a File object if the user attached a screenshot/PDF
 *   isRecording   — true while the browser is capturing voice input
 *   isThinking    — true while the AI is "thinking" (typing dots shown)
 *   messages      — array of all chat messages (role: 'user' | 'ai')
 *   menuOpen      — true while the top-bar menu is open
 *
 * Real AI (RAG):
 *   requestReply() calls askNyaya() in services/askService.js -> POST /api/ask/stream.
 *   The backend searches our legal documents and a local AI model writes the answer from them.
 *   If the request fails we show an honest error message, never made-up legal content.
 */

import React, { useState, useRef, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Bot, Paperclip, Mic, ArrowUp, X, FileText, Scale, SquarePen, Menu
} from 'lucide-react';
import { askNyaya } from '../services/askService';
import { useAuth } from '../context/AuthContext';
import ChatBubble from '../components/ChatBubble';

/**
 * CATEGORY_CARDS — Quick-start chips shown on the empty state.
 *   title  — the short one-line label shown on the chip
 *   prompt — the text sent to the AI when the chip is clicked
 */
const CATEGORY_CARDS = [
  {
    title: 'UPI & Payment Fraud',
    prompt: 'I transferred ₹5,000 via UPI to an unknown ID after a fraudulent prize SMS.'
  },
  {
    title: 'OTP & Identity Scam',
    prompt: 'I shared an OTP with someone claiming to be an official bank representative.'
  },
  {
    title: 'Instant Loan Extortion',
    prompt: 'An unauthorized loan app is demanding upfront fees and issuing threats.'
  },
  {
    title: 'Task & Work Fraud',
    prompt: 'I deposited ₹15,000 in a work-from-home task scheme and cannot withdraw.'
  },
  // Questions about the app itself: the server answers these directly (rag/app_info.py), instantly
  {
    title: 'What can you help with?',
    prompt: 'What topics can you help with?'
  },
  {
    title: 'How does this work?',
    prompt: 'How does this website work?'
  }
];

// Links shown in the top-bar menu (all routes already exist in App.jsx)
const MENU_LINKS = [
  { to: '/',          label: 'Home' },
  { to: '/library',   label: 'Legal library' },
  { to: '/helplines', label: 'Helplines' },
  { to: '/lawyers',   label: 'Lawyers' }
];

const WELCOME_MESSAGE = "Namaste! I am Nyaya Mitra, your AI legal guide for online financial fraud. Describe what happened in plain terms, or ask what I can help with, and I'll explain your rights and what to do next.";

export default function AskNyaya() {
  const { token, logout } = useAuth(); // the server only answers signed-in users
  const [input, setInput] = useState('');
  const [attachedFile, setAttachedFile] = useState(null);
  const [isRecording, setIsRecording] = useState(false);
  const [isThinking, setIsThinking] = useState(false);
  const [progress, setProgress] = useState(''); // what the agent is doing right now ("Reading your situation")
  const [messages, setMessages] = useState([
    { role: 'ai', text: WELCOME_MESSAGE }
  ]);

  // True while the top-bar menu is open
  const [menuOpen, setMenuOpen] = useState(false);

  const fileInputRef = useRef(null);
  const textareaRef = useRef(null);
  const menuRef = useRef(null);   // used to close the menu on an outside click
  const scrollRef = useRef(null); // the scrollable conversation area

  // Auto-scroll on new message (only the conversation area, not the page)
  useEffect(() => {
    const el = scrollRef.current;
    if (!el) return;
    // Skip the animation if the user prefers reduced motion
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    el.scrollTo({ top: el.scrollHeight, behavior: reduceMotion ? 'auto' : 'smooth' });
  }, [messages, isThinking]);

  // Dynamic textarea height
  useEffect(() => {
    const ta = textareaRef.current;
    if (ta) {
      ta.style.height = 'auto';
      ta.style.height = Math.min(ta.scrollHeight, 140) + 'px';
    }
  }, [input]);

  // Close the top-bar menu on an outside click or the Escape key
  useEffect(() => {
    if (!menuOpen) return;
    const onPointerDown = (e) => {
      if (menuRef.current && !menuRef.current.contains(e.target)) setMenuOpen(false);
    };
    const onKeyDown = (e) => {
      if (e.key === 'Escape') setMenuOpen(false);
    };
    document.addEventListener('pointerdown', onPointerDown);
    document.addEventListener('keydown', onKeyDown);
    return () => {
      document.removeEventListener('pointerdown', onPointerDown);
      document.removeEventListener('keydown', onKeyDown);
    };
  }, [menuOpen]);

  // Ask the backend (RAG + local AI model), then add the AI response.
  // Shared by handleSend and handleRegenerate.
  // `earlier` = the chat messages before this question (the welcome message is skipped by the caller).
  const requestReply = async (messageText, earlier = []) => {
    setIsThinking(true);
    setProgress('');

    try {
      // Only the latest turns matter to the agent; this also keeps the request small in a long chat.
      const history = earlier
        .slice(-10)
        .map((m) => ({ role: m.role === 'user' ? 'user' : 'assistant', text: m.text }));
      const reply = await askNyaya(messageText, null, history, setProgress, token);
      // 'no_answer' and 'app_info' replies already say everything needed; add the helpline only when the AI model is offline.
      const text =
        reply.mode === 'retrieval_only' ? `${reply.text}\n\n${reply.helpline.text}` : reply.text;
      setMessages((prev) => [
        ...prev,
        {
          role: 'ai',
          text,
          citations: reply.citations,
          steps: reply.steps,
          followUp: reply.followUp,
          guide: reply.guide,
          suggestions: reply.suggestions,
          links: reply.links,
          mode: reply.mode,
        }
      ]);
    } catch (err) {
      // Expired sign-in: log out, and ProtectedRoute sends the user to the sign-in page.
      if (err.status === 401) {
        logout();
        return;
      }
      setMessages((prev) => [
        ...prev,
        {
          role: 'ai',
          text: `${err.message}\n\nIf you have lost money, call 1930 right away and report at cybercrime.gov.in.`,
          citations: [],
          steps: [],
        }
      ]);
    } finally {
      setIsThinking(false);
      setProgress('');
    }
  };

  const handleSend = (textToSend) => {
    const messageText = typeof textToSend === 'string' ? textToSend : input;
    // Text is required: attached files are not analysed yet, so a file alone has nothing to send.
    if (!messageText.trim()) return;

    const userMessage = {
      role: 'user',
      text: messageText,
      file: attachedFile ? attachedFile.name : null,
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setAttachedFile(null);

    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }

    requestReply(messageText, messages.slice(1));
  };

  // Replace the last AI reply with a fresh one for the same question
  // (the user message right before it).
  const handleRegenerate = () => {
    if (isThinking || messages.length < 3) return;
    const lastUser = messages[messages.length - 2];
    setMessages((prev) => prev.slice(0, -1)); // Remove the old AI reply
    requestReply(lastUser.text, messages.slice(1, -2));
  };

  const handleFileUpload = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      setAttachedFile(file);
    }
  };

  const handleMicToggle = () => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert('Voice recognition is not supported in this browser. Please use Chrome or Edge.');
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = 'en-IN';
    recognition.interimResults = false;

    if (isRecording) {
      recognition.stop();
      setIsRecording(false);
      return;
    }

    setIsRecording(true);
    recognition.start();

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setInput((prev) => (prev ? prev + ' ' + transcript : transcript));
      setIsRecording(false);
    };

    recognition.onerror = () => setIsRecording(false);
    recognition.onend = () => setIsRecording(false);
  };

  const handleClearChat = () => {
    setMessages([{ role: 'ai', text: WELCOME_MESSAGE }]);
    setInput('');
    setAttachedFile(null);
  };

  // isWelcome is true when only the welcome message exists (no conversation yet)
  const isWelcome = messages.length === 1;

  return (
    <div className="nm-chat flex flex-col flex-1 min-h-0 bg-nm-bg font-nm text-nm-base text-nm-text relative overflow-hidden">

      {/* Slim Top Bar — brand on the left, minimal actions on the right */}
      <header className="border-b border-nm-border bg-nm-bg z-20">
        <div className="flex items-center justify-between h-12 px-nm-6">
          <div className="flex items-center gap-nm-3">
            <Scale className="nm-icon-md text-nm-accent" />
            <span className="text-nm-sm font-semibold text-nm-text">Nyaya AI</span>
          </div>

          <div className="flex items-center gap-nm-1">
            <button
              type="button"
              onClick={handleClearChat}
              className="w-nm-control-sm h-nm-control-sm flex items-center justify-center rounded-nm-sm text-nm-muted hover:text-nm-text hover:bg-nm-subtle transition-colors duration-nm"
              title="New chat"
              aria-label="New chat"
            >
              <SquarePen className="nm-icon-md" />
            </button>

            {/* Menu */}
            <div className="relative" ref={menuRef}>
              <button
                type="button"
                onClick={() => setMenuOpen((open) => !open)}
                className="w-nm-control-sm h-nm-control-sm flex items-center justify-center rounded-nm-sm text-nm-muted hover:text-nm-text hover:bg-nm-subtle transition-colors duration-nm"
                title="Menu"
                aria-label="Menu"
                aria-expanded={menuOpen}
              >
                <Menu className="nm-icon-md" />
              </button>

              {menuOpen && (
                <div className="absolute right-0 mt-nm-2 w-44 py-nm-2 bg-nm-surface border border-nm-border rounded-nm-md shadow-nm-pop z-30">
                  {MENU_LINKS.map((link) => (
                    <Link
                      key={link.to}
                      to={link.to}
                      onClick={() => setMenuOpen(false)}
                      className="block px-nm-6 py-nm-3 text-nm-sm text-nm-text-2 hover:bg-nm-subtle hover:text-nm-text transition-colors duration-nm"
                    >
                      {link.label}
                    </Link>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Upper area: empty state (logo, greeting, chips) or the conversation */}
      {isWelcome ? (
        <div key="empty" className="flex-[1_1_auto] min-h-0 overflow-y-auto flex flex-col px-nm-6">
          <div className="mt-auto w-full max-w-nm-content mx-auto flex flex-col items-center text-center pt-nm-8 pb-nm-7">
            <div className="w-nm-icon-btn h-nm-icon-btn rounded-nm-md bg-nm-accent-soft text-nm-accent flex items-center justify-center mb-nm-5">
              <Scale className="nm-icon-md" />
            </div>
            <h1 className="text-nm-title font-semibold text-nm-text">
              How can I help you today?
            </h1>
            <p className="text-nm-sm text-nm-muted mt-nm-2">
              Describe what happened to get legal next steps, or ask what I can help with.
            </p>

            {/* Suggestion chips */}
            <div className="flex flex-wrap justify-center gap-nm-3 mt-nm-7">
              {CATEGORY_CARDS.map((cat) => (
                <button
                  key={cat.title}
                  type="button"
                  onClick={() => handleSend(cat.prompt)}
                  className="h-nm-control-sm px-nm-6 rounded-full border border-nm-border bg-nm-surface text-nm-sm text-nm-text-2 whitespace-nowrap hover:bg-nm-subtle hover:text-nm-text transition-colors duration-nm"
                >
                  {cat.title}
                </button>
              ))}
            </div>
          </div>
        </div>
      ) : (
        <div key="thread" ref={scrollRef} className="flex-1 min-h-0 overflow-y-auto">
          <div className="max-w-nm-content mx-auto px-nm-6 py-nm-8">

            {/* Message Thread (the welcome message is replaced by the empty state) */}
            {messages.slice(1).map((msg, idx, arr) => (
              <ChatBubble
                key={idx}
                role={msg.role}
                message={msg}
                // Only the latest AI reply can be regenerated
                onRegenerate={msg.role === 'ai' && idx === arr.length - 1 && !isThinking ? handleRegenerate : undefined}
                // Clickable follow-up questions are offered on the latest AI reply only
                onSuggest={msg.role === 'ai' && idx === arr.length - 1 && !isThinking ? handleSend : undefined}
              />
            ))}

            {/* Typing Indicator — three softly pulsing dots */}
            {isThinking && (
              <div className="nm-rise flex items-start gap-nm-4 mb-nm-8">
                <div className="w-nm-icon-box h-nm-icon-box rounded-nm-sm bg-nm-accent-soft text-nm-accent flex items-center justify-center shrink-0">
                  <Bot className="nm-icon-sm" />
                </div>
                <div className="flex items-center gap-nm-2 h-nm-icon-box" role="status" aria-label="Nyaya AI is typing">
                  <span className="nm-dot" />
                  <span className="nm-dot" style={{ animationDelay: '160ms' }} />
                  <span className="nm-dot" style={{ animationDelay: '320ms' }} />
                  {progress && <span className="ml-nm-3 text-nm-sm text-nm-muted">{progress}</span>}
                </div>
              </div>
            )}

          </div>
        </div>
      )}

      {/* Input — centered under the chips on the empty state, pinned to the bottom once chatting */}
      <div className={`z-10 px-nm-6 ${isWelcome ? 'pb-nm-6' : 'pt-nm-3 pb-nm-5 bg-nm-bg'}`}>
        <div className="max-w-nm-content mx-auto">

          {/* File Attachment Chip */}
          {attachedFile && (
            <div className="mb-nm-3 flex items-center gap-nm-3 bg-nm-accent-soft border border-nm-border rounded-nm-md px-nm-5 py-nm-3 text-nm-xs text-nm-text">
              <FileText className="nm-icon-sm text-nm-accent" />
              <span className="font-medium truncate">{attachedFile.name}</span>
              <button
                onClick={() => setAttachedFile(null)}
                className="ml-auto text-nm-muted hover:text-nm-danger transition-colors duration-nm"
                title="Remove attachment"
                aria-label="Remove attachment"
              >
                <X className="nm-icon-sm" />
              </button>
            </div>
          )}

          {/* Composer — rounded container, thin border, soft shadow */}
          <div className="flex items-end gap-nm-2 bg-nm-surface border border-nm-border-strong rounded-nm-xl shadow-nm-pop p-nm-3 focus-within:border-nm-accent focus-within:ring-2 focus-within:ring-nm-ring transition-colors duration-nm">
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileUpload}
              accept="image/*,.pdf,.txt"
              className="hidden"
            />

            {/* Attach Evidence */}
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="w-nm-control-sm h-nm-control-sm flex items-center justify-center text-nm-muted hover:text-nm-accent hover:bg-nm-subtle transition-colors duration-nm shrink-0 rounded-full"
              title="Attach evidence (PDF/Screenshot)"
              aria-label="Attach file"
            >
              <Paperclip className="nm-icon-md" />
            </button>

            {/* Auto-growing Textarea — Enter sends, Shift+Enter adds a line */}
            <textarea
              ref={textareaRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSend();
                }
              }}
              placeholder={isRecording ? "Listening..." : "Ask Nyaya AI..."}
              rows={1}
              disabled={isThinking}
              aria-label="Message"
              className="flex-1 min-w-0 bg-transparent text-nm-base text-nm-text placeholder:text-nm-muted focus:outline-none resize-none py-nm-3 max-h-36"
            />

            {/* Mic Toggle */}
            <button
              type="button"
              onClick={handleMicToggle}
              className={`w-nm-control-sm h-nm-control-sm flex items-center justify-center rounded-full transition-colors duration-nm shrink-0 ${isRecording ? 'bg-nm-danger text-nm-on-accent animate-pulse' : 'text-nm-muted hover:text-nm-accent hover:bg-nm-subtle'}`}
              title={isRecording ? "Stop recording" : "Voice input"}
              aria-label={isRecording ? "Stop recording" : "Voice input"}
            >
              <Mic className="nm-icon-md" />
            </button>

            {/* Send Button — round, muted when there is nothing to send */}
            <button
              type="button"
              onClick={() => handleSend()}
              disabled={!input.trim() || isThinking}
              className="w-nm-control-sm h-nm-control-sm rounded-full bg-nm-accent hover:bg-nm-accent-hover disabled:bg-nm-subtle disabled:cursor-not-allowed text-nm-on-accent disabled:text-nm-muted flex items-center justify-center shrink-0 transition-colors duration-nm"
              title="Send message"
              aria-label="Send message"
            >
              <ArrowUp className="nm-icon-md" />
            </button>
          </div>

          <p className="mt-nm-3 text-nm-xs text-nm-muted text-center">
            AI guidance only. Not a substitute for a lawyer.
          </p>

        </div>
      </div>

      {/* Equal spacer below the input so the empty state sits vertically centered */}
      {isWelcome && <div className="flex-[1_1_0] min-h-0" />}
    </div>
  );
}
