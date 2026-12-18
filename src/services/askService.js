/**
 * askService.js — Ask Nyaya (RAG) service
 *
 * Sends the user's question to the FastAPI backend (POST /api/ask). The backend searches our
 * legal documents, asks the local AI model to write an answer from them, and returns the
 * answer with its sources. Nothing is generated in the browser.
 *
 * Returns the chat-message shape the UI already uses:
 *   { text, steps, citations: [{ section, act, description }], mode, helpline, disclaimer, followUp, guide,
 *     suggestions: [question], links: [{ label, to }] }
 *
 * guide (null when the question is not about fraud): { title, explanation, steps, contacts: [{ name, how, when }],
 *   documents, documents_tip, key_info, templates: [{ title, text }] }
 *
 * mode: 'llm' (written answer) | 'no_answer' (documents do not cover it, or not a fraud question) |
 *       'retrieval_only' (AI model offline) | 'app_info' (a question about this website / chatbot, answered directly)
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

// A CPU-only laptop can take a while to write an answer.
const TIMEOUT_MS = 5 * 60 * 1000;

// Turn the server's event stream into callbacks. Each event is "event: <name>" and "data: <json>" lines,
// followed by a blank line.
async function readEvents(response, onEvent) {
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    let end;
    while ((end = buffer.indexOf('\n\n')) !== -1) {
      const block = buffer.slice(0, end);
      buffer = buffer.slice(end + 2);
      const event = /^event: (.+)$/m.exec(block)?.[1];
      const data = /^data: (.+)$/m.exec(block)?.[1];
      if (event && data) onEvent(event, JSON.parse(data));
    }
  }
}

// history: earlier chat turns [{ role: 'user' | 'assistant', text }] so the agent remembers the situation.
// onStep(detail): called with a short progress message while the agent works ("Reading your situation", ...).
// token: the sign-in token from AuthContext. The server only answers registered users.
export async function askNyaya(message, category = null, history = [], onStep = () => {}, token = null) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);

  try {
    let response;
    try {
      response = await fetch(`${API_BASE_URL}/api/ask/stream`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
        body: JSON.stringify({ message, category, history }),
        signal: controller.signal,
      });
    } catch (err) {
      throw new Error(
        err.name === 'AbortError'
          ? 'The answer took too long. Please try again.'
          : 'Cannot reach the Nyaya Mitra server. Please check that the backend is running.'
      );
    }

    if (response.status === 401) {
      // The sign-in expired or is missing: the chat page signs the user out and sends them to /login.
      const err = new Error('Your session has expired. Please sign in again.');
      err.status = 401;
      throw err;
    }

    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      const detail = Array.isArray(data.detail)
        ? 'Your message could not be processed. Please shorten it (under 1,500 characters) and try again.'
        : data.detail;
      throw new Error(detail || 'Something went wrong while looking up your question.');
    }

    let data = null;
    let failure = null;
    try {
      await readEvents(response, (event, payload) => {
        if (event === 'step') onStep(payload.detail);
        else if (event === 'result') data = payload;
        else if (event === 'error') failure = payload.detail;
      });
    } catch (err) {
      throw new Error(
        err.name === 'AbortError'
          ? 'The answer took too long. Please try again.'
          : 'The connection to the Nyaya Mitra server was lost. Please try again.'
      );
    }
    if (failure) throw new Error(failure);
    if (!data) throw new Error('The server did not send an answer. Please try again.');

    return {
      text: data.answer,
      steps: data.steps,
      citations: data.citations,
      mode: data.mode,
      helpline: data.helpline,
      disclaimer: data.disclaimer,
      followUp: data.follow_up_question || '',
      guide: data.guide || null,
      suggestions: data.suggestions || [], // questions the user can click to ask next
      links: data.links || [],             // pages of this website that help: [{ label, to }]
    };
  } finally {
    clearTimeout(timer);
  }
}
