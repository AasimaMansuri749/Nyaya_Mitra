/**
 * helplineData.js — Official helplines and reporting channels
 *
 * Only government bodies, regulators and statutory helplines are listed.
 * Contact details can change, so the page tells users to confirm them on the
 * official website.
 *
 * Exports:
 *   helplineCategories — filter options for the directory
 *   quickActions       — the three most urgent actions shown at the top
 *   helplines          — the full directory
 *   fakeHelplineTips   — how to avoid fake helpline scams
 *
 * The evidence checklist (what to keep ready) lives in libraryData.js.
 *
 * Fields in each helpline:
 *   id         — unique key
 *   name       — what the service is called
 *   authority  — who runs it
 *   category   — one of helplineCategories (used for filtering)
 *   phone      — number to display and dial (optional)
 *   hours      — when it is available (optional)
 *   forWhat    — when to use it, in plain words
 *   website    — { label, url } (optional)
 *   email      — an official email address (optional)
 */

export const helplineCategories = [
  'All',
  'Cyber & financial fraud',
  'Banking & payments',
  'Telecom & identity',
  'Women & children',
  'Emergency & wellbeing',
];

export const quickActions = [
  {
    id: 'call-1930',
    label: 'Call 1930',
    detail: 'Lost money online? Call within the first hours.',
    href: 'tel:1930',
    tone: 'primary',
  },
  {
    id: 'report-online',
    label: 'Report online',
    detail: 'File a complaint on cybercrime.gov.in',
    href: 'https://cybercrime.gov.in',
    tone: 'outline',
    external: true,
  },
  {
    id: 'call-112',
    label: 'Call 112',
    detail: 'Immediate danger or threat to life.',
    href: 'tel:112',
    tone: 'danger',
  },
];

export const helplines = [
  // ---- Cyber & financial fraud ----
  {
    id: 'ncrp-1930',
    name: 'National Cybercrime Helpline',
    authority: 'Indian Cyber Crime Coordination Centre (I4C), Ministry of Home Affairs',
    category: 'Cyber & financial fraud',
    phone: '1930',
    hours: '24×7',
    forWhat: 'Report online financial fraud such as UPI, card, net banking and OTP scams. Quick reporting helps your bank freeze the money.',
    website: { label: 'cybercrime.gov.in', url: 'https://cybercrime.gov.in' },
  },
  {
    id: 'ncrp-portal',
    name: 'National Cyber Crime Reporting Portal',
    authority: 'Ministry of Home Affairs',
    category: 'Cyber & financial fraud',
    hours: 'Online, any time',
    forWhat: 'File and track complaints for any cybercrime. Complaints about crimes against women and children can be reported anonymously. The "Contact us" page lists your state cyber cell.',
    website: { label: 'cybercrime.gov.in', url: 'https://cybercrime.gov.in' },
  },
  {
    id: 'cert-in',
    name: 'CERT-In',
    authority: 'Indian Computer Emergency Response Team, MeitY',
    category: 'Cyber & financial fraud',
    forWhat: 'Report serious security incidents such as hacked websites or servers, malware and data breaches, and read security advisories.',
    website: { label: 'cert-in.org.in', url: 'https://www.cert-in.org.in' },
    email: 'incident@cert-in.org.in',
  },

  // ---- Banking & payments ----
  {
    id: 'bank',
    name: 'Your bank\'s fraud helpline',
    authority: 'Your bank or card issuer',
    category: 'Banking & payments',
    phone: 'Number on your card or in the bank\'s official app',
    forWhat: 'Block the card, UPI or net banking and record the complaint. Report within 3 working days to protect yourself under the RBI rules.',
  },
  {
    id: 'rbi-ombudsman',
    name: 'RBI Integrated Ombudsman',
    authority: 'Reserve Bank of India',
    category: 'Banking & payments',
    phone: '14448',
    hours: 'Contact centre, working hours',
    forWhat: 'Escalate a complaint against a bank, wallet or NBFC if it is not resolved within 30 days or you are not satisfied with the reply.',
    website: { label: 'cms.rbi.org.in', url: 'https://cms.rbi.org.in' },
  },
  {
    id: 'npci',
    name: 'NPCI: UPI help and disputes',
    authority: 'National Payments Corporation of India',
    category: 'Banking & payments',
    forWhat: 'Raise the complaint with your UPI app and bank first. If it is not resolved, use the dispute process described by NPCI.',
    website: { label: 'npci.org.in', url: 'https://www.npci.org.in' },
  },
  {
    id: 'nch',
    name: 'National Consumer Helpline',
    authority: 'Department of Consumer Affairs',
    category: 'Banking & payments',
    phone: '1915',
    forWhat: 'Online shopping fraud, fake products, non-delivery and refund refusals.',
    website: { label: 'consumerhelpline.gov.in', url: 'https://consumerhelpline.gov.in' },
  },
  {
    id: 'sebi',
    name: 'SEBI SCORES',
    authority: 'Securities and Exchange Board of India',
    category: 'Banking & payments',
    hours: 'Online, any time',
    forWhat: 'Complaints about brokers, listed companies and stock-trading or investment schemes that claim to be regulated.',
    website: { label: 'scores.sebi.gov.in', url: 'https://scores.sebi.gov.in' },
  },

  // ---- Telecom & identity ----
  {
    id: 'sanchar-saathi',
    name: 'Sanchar Saathi',
    authority: 'Department of Telecommunications',
    category: 'Telecom & identity',
    hours: 'Online, any time',
    forWhat: 'Report suspicious calls and messages (Chakshu), check mobile connections issued in your name, and block a lost or stolen phone.',
    website: { label: 'sancharsaathi.gov.in', url: 'https://sancharsaathi.gov.in' },
  },
  {
    id: 'uidai',
    name: 'UIDAI Aadhaar helpline',
    authority: 'Unique Identification Authority of India',
    category: 'Telecom & identity',
    phone: '1947',
    forWhat: 'Aadhaar misuse or questions. You can also lock your biometrics on the official site.',
    website: { label: 'uidai.gov.in', url: 'https://uidai.gov.in' },
  },

  // ---- Women & children ----
  {
    id: 'women-181',
    name: 'Women Helpline',
    authority: 'Ministry of Women and Child Development (state-run)',
    category: 'Women & children',
    phone: '181',
    hours: '24×7 in most states',
    forWhat: 'Support for women facing online harassment, stalking, blackmail or violence. Police Women Helpline: 1091.',
    website: { label: 'ncw.nic.in', url: 'https://ncw.nic.in' },
  },
  {
    id: 'childline',
    name: 'CHILDLINE',
    authority: 'Ministry of Women and Child Development',
    category: 'Women & children',
    phone: '1098',
    hours: '24×7',
    forWhat: 'Help for a child in distress, including online abuse or exploitation. Child sexual abuse material can be reported on cybercrime.gov.in.',
    website: { label: 'childlineindia.org', url: 'https://www.childlineindia.org' },
  },

  // ---- Emergency & wellbeing ----
  {
    id: 'emergency-112',
    name: 'Emergency Response Support System',
    authority: 'Ministry of Home Affairs',
    category: 'Emergency & wellbeing',
    phone: '112',
    hours: '24×7',
    forWhat: 'Immediate danger: threats to life, someone coming to harm you, or blackmail that turns into physical threats.',
  },
  {
    id: 'tele-manas',
    name: 'Tele-MANAS',
    authority: 'Ministry of Health and Family Welfare',
    category: 'Emergency & wellbeing',
    phone: '14416',
    hours: '24×7',
    forWhat: 'Free mental-health counselling. Being defrauded or blackmailed can be very stressful, and you do not have to cope alone.',
  },
];

export const fakeHelplineTips = [
  'Scammers buy search ads and post fake helpline numbers. Use the numbers on this page or from the official site.',
  'A real agency will never ask for your OTP, UPI PIN, CVV or ask you to install a screen-sharing app.',
  'No police or government officer arrests anyone over a video call or asks you to transfer money to "verify" yourself.',
];
