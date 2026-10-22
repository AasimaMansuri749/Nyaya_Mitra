/**
 * chatData.js — Mock AI Chat Response Data
 *
 * This file simulates what a real AI backend would return.
 * In a production version, the getMockResponse() function would instead
 * make an API call to a Python/FastAPI server running an LLM (large language model).
 *
 * Data structure for each response:
 *   id       — unique identifier for this response type
 *   keywords — array of words/phrases to match in the user's message
 *   answer   — the AI explanation text shown in the chat
 *   steps    — array of action steps the user should follow
 *   citations— array of relevant law sections with act name and description
 *
 * How matching works (see getMockResponse below):
 *   The user's message is checked against each entry's keywords array.
 *   The first matching entry is returned. If nothing matches, the 'default' entry is used.
 */

// Mock chat responses — structured so swapping in a real API means only changing the fetch call
export const mockChatResponses = [
  {
    id: 'upi-fraud-1',
    keywords: ['upi', 'payment', 'transfer', 'paid', 'sent money', 'unknown id', 'भेजे', 'UPI'],
    answer:
      'Based on what you have described, this appears to be a UPI payment fraud. The fraudster likely used social engineering to get you to transfer money voluntarily. You have legal remedies under the Bharatiya Nyaya Sanhita (BNS) and the IT Act.',
    steps: [
      'Immediately call 1930 — the National Cybercrime Helpline.',
      'File a complaint at cybercrime.gov.in within 24 hours for best chances of fund recovery.',
      'Contact your bank to report the fraudulent transaction and request a chargeback if possible.',
      'Note the UPI ID, phone number, and screenshot all transaction records.',
    ],
    citations: [
      { section: 'Section 318', act: 'BNS 2023', description: 'Cheating — punishment up to 3 years' },
      { section: 'Section 66C', act: 'IT Act 2000', description: 'Identity theft using electronic means' },
      { section: 'Section 66D', act: 'IT Act 2000', description: 'Cheating by personation using computer resources' },
    ],
  },
  {
    id: 'loan-fraud-1',
    keywords: ['loan', 'credit', 'app', 'instant loan', 'लोन', 'processing fee', 'advance'],
    answer:
      'This matches the profile of a predatory instant loan app fraud. Fraudsters impersonate RBI-registered lenders to extract processing fees or personal data, then disappear or misuse your documents.',
    steps: [
      'Do not pay any further "processing fee" or "insurance" amount.',
      'Report the app to the Play Store / App Store as fraudulent.',
      'File a complaint at cybercrime.gov.in and with your State police cybercrime cell.',
      'Check RBI\'s authorised NBFC list at rbi.org.in to verify the lender.',
    ],
    citations: [
      { section: 'Section 318', act: 'BNS 2023', description: 'Cheating and inducing delivery of property' },
      { section: 'Section 420', act: 'IPC (pre-BNS)', description: 'Cheating — historical reference, now BNS 318' },
      { section: 'Section 66', act: 'IT Act 2000', description: 'Computer related offences' },
    ],
  },
  {
    id: 'banking-fraud-1',
    keywords: ['otp', 'bank', 'account', 'debit', 'atm', 'card', 'KYC', 'ओटीपी', 'खाता'],
    answer:
      'Sharing your OTP or bank details with someone — even a caller claiming to be from your bank — is a banking credential fraud. Banks never ask for OTP over a call. This falls under both the BNS and IT Act.',
    steps: [
      'Call your bank\'s 24-hour fraud helpline immediately and request a card/account block.',
      'Call 1930 within the golden hour (first 24 hours) for highest recovery chances.',
      'File a complaint at cybercrime.gov.in and your nearest police station.',
      'Request a written acknowledgement from your bank about the disputed transaction.',
    ],
    citations: [
      { section: 'Section 316', act: 'BNS 2023', description: 'Criminal breach of trust' },
      { section: 'Section 66C', act: 'IT Act 2000', description: 'Identity theft using electronic means' },
      { section: 'Section 43A', act: 'IT Act 2000', description: 'Failure to protect sensitive personal data' },
    ],
  },
  {
    id: 'job-fraud-1',
    keywords: ['job', 'work from home', 'investment', 'task', 'youtube', 'like', 'earn'],
    answer:
      'This is a work-from-home or task-based investment fraud. Victims are initially allowed to "earn" small amounts to build trust, then asked to deposit larger sums that are never returned.',
    steps: [
      'Stop all further deposits immediately.',
      'Collect all screenshots, chat logs, and payment receipts as evidence.',
      'File a complaint at cybercrime.gov.in under "Online Job Fraud".',
      'Call 1930 and report the platform, app name, and contact details of the fraudsters.',
    ],
    citations: [
      { section: 'Section 318(4)', act: 'BNS 2023', description: 'Cheating — punishment up to 7 years if large-scale' },
      { section: 'Section 66D', act: 'IT Act 2000', description: 'Cheating by personation using computer resources' },
      { section: 'Section 420', act: 'IPC (pre-BNS)', description: 'Cheating — historical reference' },
    ],
  },
  {
    id: 'default',
    keywords: [],
    answer:
      'Based on your description, this may involve a cybercrime offence. Please provide more details about what happened — for example, whether money was transferred, if you shared any OTP or bank details, or if you were contacted by a suspicious caller or app.',
    steps: [
      'Call 1930 — National Cybercrime Helpline for immediate assistance.',
      'File a complaint at cybercrime.gov.in.',
      'Preserve all digital evidence: screenshots, call recordings, transaction records.',
      'Contact your bank if any financial transaction was involved.',
    ],
    citations: [
      { section: 'Section 318', act: 'BNS 2023', description: 'Cheating — general provision' },
      { section: 'Section 66', act: 'IT Act 2000', description: 'Computer related offences — general provision' },
    ],
  },
];

/**
 * getMockResponse(userMessage) — Keyword-based response matcher.
 *
 * How it works:
 *   1. Converts the user's message to lowercase for case-insensitive matching.
 *   2. Searches through mockChatResponses (excluding the 'default' fallback).
 *   3. Returns the first entry whose keywords array includes any word from the message.
 *   4. If no match is found, returns the 'default' entry as a catch-all.
 *
 * In a real app: replace this entire function with a fetch() call to your backend API.
 */
export function getMockResponse(userMessage) {
  const lower = userMessage.toLowerCase(); // Normalise to lowercase for comparison

  // Find the first response that has at least one keyword matching the message
  const match = mockChatResponses.find(r =>
    r.id !== 'default' && r.keywords.some(kw => lower.includes(kw.toLowerCase()))
  );

  // Return the match, or fall back to the default 'general' response
  return match || mockChatResponses.find(r => r.id === 'default');
}
