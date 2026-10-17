import React, { useState, useRef, useEffect } from 'react';
import {
  Send, Bot, Paperclip, Mic, ArrowUp, Sparkles, ShieldCheck,
  CreditCard, Smartphone, AlertTriangle, Briefcase, X, FileText, Scale, RefreshCw
} from 'lucide-react';
import { getMockResponse } from '../mock/chatData';
import ChatBubble from '../components/ChatBubble';

const CATEGORY_CARDS = [
  {
    icon: CreditCard,
    bgColor: 'bg-blue-500/10 text-blue-600 border-blue-200/60',
    title: 'Financial & UPI Fraud',
    desc: 'Unauthorized UPI transfer, QR code scam, fake lottery.',
    prompt: 'I paid ₹5,000 via UPI to an unknown ID after receiving a prize SMS.'
  },
  {
    icon: Smartphone,
    bgColor: 'bg-purple-500/10 text-purple-600 border-purple-200/60',
    title: 'Identity & OTP Scam',
    desc: 'Shared OTP, SIM swap, fake bank official call.',
    prompt: 'I shared an OTP with someone claiming to be a bank official.'
  },
  {
    icon: AlertTriangle,
    bgColor: 'bg-amber-500/10 text-amber-600 border-amber-200/60',
    title: 'Loan App Extortion',
    desc: 'Harassment or threats from illegal instant loan apps.',
    prompt: 'An instant loan app is demanding ₹2,000 processing fee and threatening me.'
  },
  {
    icon: Briefcase,
    bgColor: 'bg-emerald-500/10 text-emerald-600 border-emerald-200/60',
    title: 'Task & Investment Scam',
    desc: 'Work-from-home task or crypto investment fraud.',
    prompt: 'I deposited ₹15,000 in a work-from-home task scheme and cannot withdraw.'
  }
];

const WELCOME_MESSAGE = "Namaste! I'm Nyaya Mitra — your AI legal assistant for cybercrime incidents. Describe what happened in your own words, and I'll generate your statutory legal analysis and step-by-step action plan.";

export default function AskNyaya() {
  const [input, setInput] = useState('');
  const [attachedFile, setAttachedFile] = useState(null);
  const [isRecording, setIsRecording] = useState(false);
  const fileInputRef = useRef(null);
  const textareaRef = useRef(null);

  const [messages, setMessages] = useState([
    { role: 'ai', text: WELCOME_MESSAGE }
  ]);
  const [isThinking, setIsThinking] = useState(false);
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isThinking]);

  // Auto-resize textarea
  useEffect(() => {
    const ta = textareaRef.current;
    if (ta) {
      ta.style.height = 'auto';
      ta.style.height = Math.min(ta.scrollHeight, 160) + 'px';
    }
  }, [input]);

  const handleSend = (textToSend) => {
    const text = textToSend || input;
    if (!text.trim() || isThinking) return;

    const userMsgText = attachedFile
      ? `[Attached: ${attachedFile.name}]\n${text.trim()}`
      : text.trim();

    setMessages((prev) => [...prev, { role: 'user', text: userMsgText }]);
    if (!textToSend) setInput('');
    setAttachedFile(null);
    setIsThinking(true);

    setTimeout(() => {
      const responseData = getMockResponse(text);
      setMessages((prev) => [...prev, {
        role: 'ai',
        text: responseData.answer,
        steps: responseData.steps,
        citations: responseData.citations,
      }]);
      setIsThinking(false);
    }, 1100);
  };

  const handleFileUpload = (e) => {
    const file = e.target.files?.[0];
    if (file) setAttachedFile(file);
  };

  const handleMicToggle = () => {
    if (!('webkitSpeechRecognition' in window || 'SpeechRecognition' in window)) {
      alert('Speech recognition is not supported in this browser. Try Chrome or Edge.');
      return;
    }
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    recognition.lang = 'en-IN';

    if (isRecording) {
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

  const isWelcome = messages.length === 1;

  const handleClearChat = () => {
    setMessages([{ role: 'ai', text: WELCOME_MESSAGE }]);
    setInput('');
    setAttachedFile(null);
  };

  return (
    <div className="flex flex-col h-[calc(100vh-64px)] bg-slate-50/70 relative overflow-hidden">
      {/* Background Subtle Gradient Blobs */}
      <div className="absolute top-10 left-1/4 w-96 h-96 bg-primary-100/40 rounded-full blur-3xl pointer-events-none -translate-x-1/2" />
      <div className="absolute bottom-10 right-1/4 w-96 h-96 bg-indigo-100/30 rounded-full blur-3xl pointer-events-none translate-x-1/2" />

      {/* Top Floating Mini Header */}
      <div className="bg-white/80 backdrop-blur-md border-b border-slate-200/80 px-4 sm:px-6 py-2.5 flex items-center justify-between z-10">
        <div className="flex items-center gap-2 max-w-3xl mx-auto w-full">
          <div className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse" />
          <span className="text-xs font-semibold text-slate-700 tracking-tight">
            Nyaya Mitra AI Legal Console
          </span>
          {/* <span className="hidden sm:inline-block text-[11px] text-slate-400 font-normal"> */}
          {/* &bull; Grounded in BNS 2023 & IT Act 2000 */}
          {/* </span> */}

          {!isWelcome && (
            <button
              onClick={handleClearChat}
              className="ml-auto flex items-center gap-1.5 text-xs text-slate-500 hover:text-slate-800 bg-slate-100 hover:bg-slate-200/70 px-2.5 py-1 rounded-lg transition-colors"
              title="Reset conversation"
            >
              <RefreshCw size={13} />
              <span className="hidden sm:inline">New Chat</span>
            </button>
          )}
        </div>
      </div>

      {/* Scrollable Conversation Area */}
      <div className="flex-1 overflow-y-auto relative z-0">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 py-6">

          {/* Welcome / Empty State */}
          {isWelcome && (
            <div className="flex flex-col items-center justify-center pt-6 sm:pt-12 pb-8">
              {/* Floating Emblem */}
              <div className="relative mb-6">
                <div className="w-16 h-16 rounded-3xl bg-gradient-to-tr from-primary-700 via-primary to-indigo-600 text-white flex items-center justify-center shadow-xl shadow-primary-500/20 ring-4 ring-white">
                  <Scale size={32} />
                </div>
                <div className="absolute -bottom-1 -right-1 bg-emerald-500 text-white p-1 rounded-full border-2 border-white shadow-xs">
                  <Sparkles size={12} />
                </div>
              </div>

              <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight text-center mb-2">
                Ask Nyaya Mitra
              </h1>
              <p className="text-xs sm:text-sm text-slate-500 text-center max-w-md mb-8 leading-relaxed">
                Describe your cybercrime incident in plain words. Get instant statutory legal citations and a step-by-step action plan.
              </p>

              {/* Quick Category Cards */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 w-full max-w-2xl">
                {CATEGORY_CARDS.map((cat, i) => {
                  const Icon = cat.icon;
                  return (
                    <button
                      key={i}
                      onClick={() => handleSend(cat.prompt)}
                      className="text-left p-4 rounded-2xl border border-slate-200/90 hover:border-primary-400 hover:shadow-lg hover:-translate-y-0.5 bg-white/90 backdrop-blur-sm transition-all duration-200 group relative overflow-hidden"
                    >
                      <div className="flex items-center gap-3 mb-2">
                        <div className={`p-2 rounded-xl border ${cat.bgColor}`}>
                          <Icon size={18} />
                        </div>
                        <span className="text-xs font-bold text-slate-800 group-hover:text-primary transition-colors">
                          {cat.title}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-500 leading-relaxed">
                        {cat.desc}
                      </p>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Message Thread */}
          {messages.map((msg, idx) => (
            <ChatBubble key={idx} role={msg.role} message={msg} />
          ))}

          {/* Thinking Indicator */}
          {isThinking && (
            <div className="flex items-start gap-3 py-4 animate-fadeIn">
              <div className="w-10 h-10 rounded-2xl bg-gradient-to-br from-primary-600 via-primary to-indigo-700 text-white flex items-center justify-center shrink-0 shadow-md shadow-primary-500/20 ring-4 ring-primary-50">
                <Bot size={21} />
              </div>
              <div className="flex items-center gap-3 pt-2 bg-white px-4 py-3 rounded-2xl border border-slate-200/80 shadow-xs">
                <div className="flex items-center gap-1.5">
                  <div className="w-2.5 h-2.5 rounded-full bg-primary animate-bounce" style={{ animationDelay: '0ms' }}></div>
                  <div className="w-2.5 h-2.5 rounded-full bg-primary-600 animate-bounce" style={{ animationDelay: '150ms' }}></div>
                  <div className="w-2.5 h-2.5 rounded-full bg-indigo-600 animate-bounce" style={{ animationDelay: '300ms' }}></div>
                </div>
                <span className="text-xs font-medium text-slate-600">Analyzing statutory provisions &amp; generating action plan...</span>
              </div>
            </div>
          )}

          <div ref={chatEndRef} />
        </div>
      </div>

      {/* Bottom Input Bar — Glassmorphism pinned */}
      <div className="border-t border-slate-200/80 bg-white/90 backdrop-blur-xl z-10">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 py-3.5">

          {/* Attached File Preview */}
          {attachedFile && (
            <div className="mb-2.5 flex items-center gap-2 bg-primary-50/70 border border-primary-200 rounded-xl px-3.5 py-2 text-xs text-primary-900 shadow-2xs animate-fadeIn">
              <FileText size={15} className="text-primary shrink-0" />
              <span className="font-semibold truncate">{attachedFile.name}</span>
              <span className="text-primary-600">({(attachedFile.size / 1024).toFixed(1)} KB)</span>
              <button onClick={() => setAttachedFile(null)} className="ml-auto text-primary-400 hover:text-rose-600 transition-colors p-0.5">
                <X size={15} />
              </button>
            </div>
          )}

          {/* Input Container */}
          <div className="relative flex items-end gap-2.5">
            <input type="file" ref={fileInputRef} onChange={handleFileUpload} accept="image/*,.pdf,.txt" className="hidden" />

            <div className="flex-1 flex items-end bg-slate-50/90 border border-slate-300/80 focus-within:border-primary-500 focus-within:bg-white focus-within:ring-4 focus-within:ring-primary-500/10 rounded-2xl px-4 py-3 transition-all shadow-inner min-h-[52px]">

              {/* Attachment */}
              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                className="p-1.5 text-slate-400 hover:text-primary transition-colors shrink-0 mb-0.5 rounded-lg hover:bg-slate-100"
                title="Attach evidence screenshot or PDF"
              >
                <Paperclip size={19} />
              </button>

              {/* Textarea */}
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
                placeholder={isRecording ? "Listening to your voice..." : "Describe your cybercrime incident in detail..."}
                rows={1}
                disabled={isThinking}
                className="flex-1 bg-transparent text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none resize-none mx-2.5 py-0.5 max-h-40 leading-relaxed font-normal"
              />

              {/* Mic */}
              <button
                type="button"
                onClick={handleMicToggle}
                className={`p-1.5 rounded-xl transition-all shrink-0 mb-0.5 ${isRecording ? 'bg-rose-500 text-white animate-pulse shadow-md shadow-rose-500/30' : 'text-slate-400 hover:text-primary hover:bg-slate-100'}`}
                title={isRecording ? "Stop recording" : "Voice input"}
              >
                <Mic size={19} />
              </button>
            </div>

            {/* Send Button */}
            <button
              onClick={() => handleSend()}
              disabled={(!input.trim() && !attachedFile) || isThinking}
              className="w-12 h-12 rounded-2xl bg-gradient-to-r from-primary-600 via-primary to-indigo-600 hover:from-primary hover:to-indigo-500 disabled:from-slate-200 disabled:to-slate-200 disabled:cursor-not-allowed text-white disabled:text-slate-400 flex items-center justify-center shrink-0 transition-all shadow-md shadow-primary-600/20 active:scale-95"
              title="Send message"
            >
              <ArrowUp size={20} className="font-bold" />
            </button>
          </div>

          <div className="mt-2 text-[11px] text-slate-400 text-center flex items-center justify-center gap-1">
            <span>Powered by Indian Statutory Legal Data &bull; Not a substitute for a lawyer</span>
          </div>

        </div>
      </div>
    </div>
  );
}
