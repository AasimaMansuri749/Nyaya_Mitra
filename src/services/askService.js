/**
 * askService.js — Ask Nyaya (RAG) service
 *
 * Sends the user's question to the FastAPI backend (POST /api/ask). The backend searches our
 * legal documents, asks the local AI model to write an answer from them, and returns the
 * answer with its sources. Nothing is generated in the browser.
 *
 * Returns the chat-message shape the UI already uses:
 *   { text, steps, citations: [{ section, act, description }], mode, helpline, disclaimer, followUp }
 *
 * mode: 'llm' (written answer) | 'no_answer' (documents do not cover it) | 'retrieval_only' (AI model offline)
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

// A CPU-only laptop can take a while to write an answer.
const TIMEOUT_MS = 5 * 60 * 1000;

// history: earlier chat turns [{ role: 'user' | 'assistant', text }] so the agent remembers the situation.
export async function askNyaya(message, category = null, history = []) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);

  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/ask`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, category, history }),
      signal: controller.signal,
    });
  } catch (err) {
    throw new Error(
      err.name === 'AbortError'
        ? 'The answer took too long. Please try again.'
        : 'Cannot reach the Nyaya Mitra server. Please check that the backend is running.'
    );
  } finally {
    clearTimeout(timer);
  }

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = Array.isArray(data.detail)
      ? 'Your message could not be processed. Please shorten it (under 1,500 characters) and try again.'
      : data.detail;
    throw new Error(detail || 'Something went wrong while looking up your question.');
  }

  return {
    text: data.answer,
    steps: data.steps,
    citations: data.citations,
    mode: data.mode,
    helpline: data.helpline,
    disclaimer: data.disclaimer,
    followUp: data.follow_up_question || '',
  };
}
