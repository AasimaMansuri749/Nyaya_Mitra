/**
 * legalData.js — Mock Legal Knowledge Database
 *
 * This file acts like a read-only database of legal entries.
 * In a production app this data would come from a real database (e.g. PostgreSQL)
 * via the FastAPI backend.
 *
 * Each entry in legalEntries represents one specific law section and how it
 * applies to a type of cybercrime.
 *
 * Fields in each entry:
 *   id         — unique numeric ID
 *   subtype    — the specific fraud type (used for display in the Legal Library)
 *   category   — broad category (used for filtering)
 *   section    — the law section code (e.g. "Section 66C")
 *   act        — the name of the act (e.g. "IT Act 2000")
 *   description— plain-English explanation of the section
 *   severity   — 'High' | 'Medium' | 'Low'
 *   punishment — the legal penalty
 */

// Mock legal knowledge entries — mirrors a Knowledge_Entries DB table
// id, subtype, category, section, act, description, severity
export const legalEntries = [
  {
    id: 1,
    subtype: 'UPI Payment Fraud',
    category: 'UPI / Payment Fraud',
    section: 'Section 318',
    act: 'BNS 2023',
    description:
      'Cheating — A person is said to commit cheating who deceives another person and induces them to deliver property. Applicable when a fraudster tricks a victim into making a UPI transfer.',
    severity: 'High',
    punishment: 'Up to 3 years imprisonment and/or fine',
  },
  {
    id: 2,
    subtype: 'OTP / Banking Credential Theft',
    category: 'Banking Fraud',
    section: 'Section 66C',
    act: 'IT Act 2000',
    description:
      'Identity theft using electronic means — Whoever, fraudulently or dishonestly makes use of the electronic signature, password, or any other unique identification feature of any other person, shall be punished.',
    severity: 'High',
    punishment: 'Up to 3 years imprisonment and fine up to ₹1 lakh',
  },
  {
    id: 3,
    subtype: 'Phishing / Impersonation',
    category: 'Banking Fraud',
    section: 'Section 66D',
    act: 'IT Act 2000',
    description:
      'Cheating by personation using computer resources — Applicable when fraudsters impersonate bank officials, RBI, or government agencies via calls, emails, or fake websites to extract money.',
    severity: 'High',
    punishment: 'Up to 3 years imprisonment and fine up to ₹1 lakh',
  },
  {
    id: 4,
    subtype: 'Fake Loan App Fraud',
    category: 'Loan / Credit Fraud',
    section: 'Section 318(4)',
    act: 'BNS 2023',
    description:
      'Cheating with inducement to deliver property — Applies when a victim is lured into paying a "processing fee" or sharing documents to a fraudulent lending app posing as an RBI-authorised lender.',
    severity: 'High',
    punishment: 'Up to 7 years imprisonment and fine (aggravated cheating)',
  },
  {
    id: 5,
    subtype: 'Work-from-Home / Task Fraud',
    category: 'Job / Investment Fraud',
    section: 'Section 66D',
    act: 'IT Act 2000',
    description:
      'Online impersonation fraud — Fraudsters create fake job portals or WhatsApp groups offering easy "tasks" (liking YouTube videos, rating products) and lure victims into depositing money that is never returned.',
    severity: 'Medium',
    punishment: 'Up to 3 years imprisonment and fine',
  },
  {
    id: 6,
    subtype: 'Sensitive Data Breach by Bank',
    category: 'Banking Fraud',
    section: 'Section 43A',
    act: 'IT Act 2000',
    description:
      'Compensation for failure to protect data — If a bank or corporate body is negligent in maintaining reasonable security practices and causes wrongful loss to a person, the victim can seek compensation.',
    severity: 'Medium',
    punishment: 'Civil liability — compensation to affected person',
  },
  {
    id: 7,
    subtype: 'Advance Fee / Prize Fraud',
    category: 'UPI / Payment Fraud',
    section: 'Section 316',
    act: 'BNS 2023',
    description:
      'Criminal breach of trust — Applies when a person, entrusted with money or property, dishonestly misappropriates it. Relevant in prize scams where the victim pays an "advance fee" to claim a fake lottery win.',
    severity: 'Medium',
    punishment: 'Up to 3 years imprisonment and/or fine',
  },
  {
    id: 8,
    subtype: 'Cyberstalking / Online Harassment',
    category: 'Online Harassment',
    section: 'Section 78',
    act: 'BNS 2023',
    description:
      'Stalking — Includes online monitoring, sending repeated unsolicited messages, and surveilling digital activity. Protects victims of digital stalking and online harassment.',
    severity: 'Medium',
    punishment: 'First conviction: up to 3 years; repeat offence: up to 5 years',
  },
  {
    id: 9,
    subtype: 'Publishing Obscene Material',
    category: 'Online Harassment',
    section: 'Section 67',
    act: 'IT Act 2000',
    description:
      'Publishing obscene material in electronic form — Applies to sextortion, revenge porn, and circulation of intimate images without consent.',
    severity: 'High',
    punishment: 'First conviction: up to 3 years; repeat: up to 5 years, plus fine',
  },
  {
    id: 10,
    subtype: 'Unauthorised Computer Access',
    category: 'Hacking',
    section: 'Section 66',
    act: 'IT Act 2000',
    description:
      'Computer related offences — Whoever knowingly or intentionally conceals, destroys, or alters any computer source code, or gains unauthorised access to any computer system, shall be punished.',
    severity: 'High',
    punishment: 'Up to 3 years imprisonment and/or fine up to ₹5 lakh',
  },
];

/**
 * categories — The list of filter options for the Legal Library page.
 * 'All Categories' is the default (shows all entries).
 */
export const categories = [
  'All Categories',
  'Banking Fraud',
  'UPI / Payment Fraud',
  'Loan / Credit Fraud',
  'Job / Investment Fraud',
  'Online Harassment',
  'Hacking',
];

/**
 * fraudSubtypes — Maps each broad category to its specific sub-types.
 * This is used to build dropdown filter menus on the Legal Library page.
 * Keys are category names; values are arrays of sub-type strings.
 */
export const fraudSubtypes = {
  'Banking Fraud':        ['OTP Fraud', 'Card Cloning', 'KYC Update Scam', 'Fake Customer Care'],
  'UPI / Payment Fraud':  ['Fake QR Code', 'Collect Request Scam', 'Prize / Lottery Scam', 'Advance Fee Scam'],
  'Loan / Credit Fraud':  ['Fake Loan App', 'Loan Processing Fee Scam', 'Credit Card Activation Fraud'],
  'Job / Investment Fraud': ['Work from Home Fraud', 'Task-Based Fraud', 'Fake Trading App', 'Ponzi / Multi-level Marketing'],
};
