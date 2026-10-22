/**
 * libraryData.js — Content for the Legal Library page
 *
 * Plain, read-only reference content that helps citizens understand cybercrime
 * law and protect themselves. In production this could come from the backend.
 *
 * Exports:
 *   keyLaws         — the main Acts / regulations and their most relevant sections
 *   scamGuides      — awareness guides: how common scams work, red flags, what to do
 *   reportingSteps  — ordered steps to follow after a cyber fraud
 *   evidenceChecklist — what proof to preserve
 *   officialResources — government / regulator portals and helplines
 *   readingList     — books for deeper reading
 *
 * Note: this is general information, not legal advice. Penalties are summarised;
 * the Act text on India Code is the authority.
 */

export const keyLaws = [
  {
    id: 'it-act',
    type: 'Act',
    name: 'Information Technology Act, 2000',
    short: 'IT Act',
    summary:
      'India\'s core cyber law. It defines hacking, identity theft, online cheating, privacy violations and obscene content, and gives electronic records legal recognition.',
    useWhen: 'Phishing, OTP / password theft, fake profiles, hacked accounts, leaked private images.',
    sections: [
      { ref: 'Section 43',  title: 'Damage to computers or data',        detail: 'Civil liability: the victim can claim compensation' },
      { ref: 'Section 66',  title: 'Computer-related offences',          detail: 'Up to 3 years, fine up to ₹5 lakh, or both' },
      { ref: 'Section 66C', title: 'Identity theft',                     detail: 'Up to 3 years and fine up to ₹1 lakh' },
      { ref: 'Section 66D', title: 'Cheating by personation online',     detail: 'Up to 3 years and fine up to ₹1 lakh' },
      { ref: 'Section 66E', title: 'Violation of privacy',               detail: 'Up to 3 years, fine up to ₹2 lakh, or both' },
      { ref: 'Section 67',  title: 'Publishing obscene material',        detail: 'First conviction: up to 3 years and fine up to ₹5 lakh' },
      { ref: 'Section 67A', title: 'Sexually explicit material',         detail: 'First conviction: up to 5 years and fine up to ₹10 lakh' },
    ],
    source: { label: 'India Code', url: 'https://www.indiacode.nic.in' },
  },
  {
    id: 'bns',
    type: 'Act',
    name: 'Bharatiya Nyaya Sanhita, 2023',
    short: 'BNS',
    summary:
      'The criminal code that replaced the Indian Penal Code from 1 July 2024. Its general offences (cheating, extortion, stalking) apply to crimes committed online too.',
    useWhen: 'Money lost to a scam, threats and blackmail, stalking or harassment through apps and social media.',
    sections: [
      { ref: 'Section 318',    title: 'Cheating',                                   detail: 'Section 318(4), cheating that induces delivery of property: up to 7 years and fine' },
      { ref: 'Section 319',    title: 'Cheating by personation',                    detail: 'Up to 5 years, fine, or both' },
      { ref: 'Section 351',    title: 'Criminal intimidation',                      detail: 'Up to 2 years, fine, or both; more severe for threats of death or grievous hurt' },
      { ref: 'Section 77',     title: 'Voyeurism',                                  detail: 'First conviction: 1 to 3 years and fine; repeat: 3 to 7 years and fine' },
      { ref: 'Section 78',     title: 'Stalking (including online)',                detail: 'First conviction: up to 3 years and fine; repeat: up to 5 years and fine' },
    ],
    source: { label: 'India Code', url: 'https://www.indiacode.nic.in' },
  },
  {
    id: 'bnss',
    type: 'Act',
    name: 'Bharatiya Nagarik Suraksha Sanhita, 2023',
    short: 'BNSS',
    summary:
      'The procedure law that replaced the CrPC. It decides how you file a complaint and what the police can do, such as freezing money linked to a fraud.',
    useWhen: 'You are filing a complaint, or the police station says it is "not in our area".',
    sections: [
      { ref: 'Section 173', title: 'Registering an FIR',          detail: 'Information can be given electronically (e-FIR; sign it within 3 days) and a Zero FIR can be registered at any police station, whatever the jurisdiction' },
      { ref: 'Section 106', title: 'Seizure of property',         detail: 'Used by police to seize or freeze bank accounts holding suspected fraud proceeds' },
    ],
    source: { label: 'India Code', url: 'https://www.indiacode.nic.in' },
  },
  {
    id: 'bsa',
    type: 'Act',
    name: 'Bharatiya Sakshya Adhiniyam, 2023',
    short: 'BSA',
    summary:
      'The evidence law that replaced the Indian Evidence Act. It says when screenshots, messages, emails and call records can be used as proof in court.',
    useWhen: 'You want your screenshots, chats and bank SMS to hold up as evidence.',
    sections: [
      { ref: 'Section 61', title: 'Electronic records are not rejected just for being electronic', detail: 'They are treated like other documentary evidence' },
      { ref: 'Section 63', title: 'Admissibility of electronic records',                         detail: 'Needs a certificate describing the device and how the record was produced (replaces old Section 65B)' },
    ],
    source: { label: 'India Code', url: 'https://www.indiacode.nic.in' },
  },
  {
    id: 'rbi-liability',
    type: 'Regulation',
    name: 'RBI: Limiting Liability of Customers in Unauthorised Electronic Banking Transactions (2017)',
    short: 'RBI circular',
    summary:
      'A Reserve Bank of India circular that protects customers when money leaves their account without their consent. How fast you report decides how much you can lose.',
    useWhen: 'Money was debited without your approval (card, net banking or UPI).',
    sections: [
      { ref: 'Report within 3 working days', title: 'Zero liability', detail: 'If the fraud is due to the bank\'s fault or a third-party breach, you lose nothing' },
      { ref: 'Report in 4 to 7 working days', title: 'Limited liability', detail: 'Your loss is capped at a fixed amount that depends on the account / card type' },
      { ref: 'After a valid claim', title: 'Bank must credit you', detail: 'The disputed amount is to be credited back within 10 working days' },
    ],
    source: { label: 'RBI website', url: 'https://www.rbi.org.in' },
  },
  {
    id: 'dpdp',
    type: 'Act',
    name: 'Digital Personal Data Protection Act, 2023',
    short: 'DPDP Act',
    summary:
      'Protects your personal data. Companies must handle it lawfully, protect it with reasonable safeguards, and give you ways to correct or erase it and to complain.',
    useWhen: 'An app, bank or website leaked or misused your personal data.',
    sections: [
      { ref: 'Your rights', title: 'Access, correction, erasure and grievance redressal', detail: 'You can ask how your data is used and complain if it is misused' },
      { ref: 'Penalties',   title: 'Failure to keep reasonable security safeguards',      detail: 'Penalty up to ₹250 crore, imposed through the Data Protection Board' },
    ],
    source: { label: 'India Code', url: 'https://www.indiacode.nic.in' },
  },
  {
    id: 'consumer',
    type: 'Act',
    name: 'Consumer Protection Act, 2019 and E-Commerce Rules, 2020',
    short: 'Consumer law',
    summary:
      'Covers online shopping: fake products, non-delivery and refund refusals. E-commerce platforms have duties to show seller details and handle grievances.',
    useWhen: 'You paid on a shopping site or app and got nothing, or a fake product.',
    sections: [
      { ref: 'Complaint', title: 'National Consumer Helpline 1915', detail: 'Free complaint and mediation; escalate to the Consumer Commission if unresolved' },
    ],
    source: { label: 'India Code', url: 'https://www.indiacode.nic.in' },
  },
];

export const scamGuides = [
  {
    id: 'upi',
    title: 'UPI collect request and fake QR scams',
    how: 'A fraudster sends a "collect request" or asks you to scan a QR code to "receive" money. Scanning a QR or entering your PIN only ever sends money out.',
    redFlags: [
      'You are asked to enter your UPI PIN to receive money',
      'A buyer insists on a QR code or collect request instead of a normal transfer',
      'Messages about a prize, refund or cashback you never expected',
    ],
    whatToDo: [
      'Decline unknown collect requests and never share your UPI PIN',
      'If money left your account, call 1930 straight away',
      'Report to your bank within 3 working days',
    ],
    laws: ['BNS 318', 'IT Act 66D'],
  },
  {
    id: 'otp',
    title: 'OTP and fake bank-official calls',
    how: 'Someone posing as your bank, RBI or a courier says your account is blocked or KYC has expired and asks for your OTP, PIN, CVV or to install an app.',
    redFlags: [
      'Pressure to act immediately or the account will be "blocked"',
      'Requests for OTP, PIN, CVV or card number on a call',
      'A link or app download sent through SMS or WhatsApp',
    ],
    whatToDo: [
      'Hang up and call the number printed on your card or on the bank\'s official site',
      'Never share an OTP: banks never ask for it',
      'Block the card or UPI and report it to 1930 if you already shared it',
    ],
    laws: ['IT Act 66C', 'IT Act 66D', 'BNS 319'],
  },
  {
    id: 'digital-arrest',
    title: '"Digital arrest" video-call scams',
    how: 'Callers pose as police, CBI, customs or a courier company, claim you are linked to a crime, keep you on a video call and demand money to "clear" your name.',
    redFlags: [
      'Told you are "under digital arrest" and must not tell anyone',
      'Demands to transfer money for "verification" or a "safe account"',
      'Uniforms or official-looking documents shown over video',
    ],
    whatToDo: [
      'Remember: no agency arrests or investigates people over a video call or asks for money',
      'Disconnect, tell a family member, and do not transfer anything',
      'Report the number at cybercrime.gov.in or call 1930',
    ],
    laws: ['BNS 318', 'BNS 319', 'BNS 351'],
  },
  {
    id: 'loan-app',
    title: 'Fake loan apps and harassment',
    how: 'Instant-loan apps ask for fees up front or take access to your contacts and photos, then threaten to shame you in front of your contacts if you do not pay.',
    redFlags: [
      'The lender is not listed as a regulated entity on the RBI website',
      'Permissions for contacts, gallery or SMS',
      'Processing fees demanded before any money is paid out',
    ],
    whatToDo: [
      'Do not pay under threat; take screenshots of every message',
      'Uninstall the app and revoke its permissions',
      'File a complaint on cybercrime.gov.in and inform your contacts it is a scam',
    ],
    laws: ['BNS 318(4)', 'BNS 351', 'IT Act 66D'],
  },
  {
    id: 'task-investment',
    title: 'Work-from-home task and investment scams',
    how: 'A Telegram or WhatsApp group offers money for simple tasks such as liking videos. Small payouts build trust, then you are pushed to "invest" larger amounts that can never be withdrawn.',
    redFlags: [
      'Unsolicited job offers with high pay for little work',
      'Guaranteed or very high returns on "trading" or crypto',
      'Need to keep adding money to unlock a withdrawal',
    ],
    whatToDo: [
      'Stop paying immediately; extra "fees" will never end',
      'Report to 1930 within the first hours so funds can be frozen',
      'Keep the group links, UPI IDs and transaction proof',
    ],
    laws: ['BNS 318', 'IT Act 66D'],
  },
  {
    id: 'sextortion',
    title: 'Sextortion and intimate-image blackmail',
    how: 'A stranger starts a video chat, records it, then threatens to send the footage to your family and contacts unless you pay.',
    redFlags: [
      'A new "friend" quickly moves to video or private chat',
      'Threats to share images with your contacts',
      'Repeated payment demands that never stop',
    ],
    whatToDo: [
      'Do not pay; paying usually leads to more demands',
      'Do not delete the chat. Screenshot and save the profile link',
      'Report at cybercrime.gov.in and use StopNCII.org to block the images from spreading',
    ],
    laws: ['IT Act 66E', 'IT Act 67', 'BNS 351'],
  },
  {
    id: 'sim-swap',
    title: 'SIM swap and account takeover',
    how: 'The fraudster gets a duplicate SIM for your number, receives your OTPs and empties your accounts. A sudden loss of mobile signal is often the first sign.',
    redFlags: [
      'Your phone suddenly shows "No service" for no reason',
      'Alerts about SIM change or login from a new device',
      'Calls pushing you to share personal details or Aadhaar copies',
    ],
    whatToDo: [
      'Contact your mobile operator and bank immediately',
      'Block the cards and UPI linked to that number',
      'Use Sanchar Saathi to check the connections taken in your name',
    ],
    laws: ['IT Act 66C', 'IT Act 66'],
  },
  {
    id: 'customer-care',
    title: 'Fake customer-care numbers',
    how: 'You search for a helpline online and call a number from an ad or fake listing. The "agent" then asks you to install a remote-access app or share a card OTP for a refund.',
    redFlags: [
      'Helpline number found through a search ad or social post',
      'Requests to install screen-sharing apps such as AnyDesk',
      'A refund process that needs your PIN or OTP',
    ],
    whatToDo: [
      'Take customer-care numbers only from the official website or app',
      'Uninstall remote-access apps and change your banking passwords',
      'Tell your bank and call 1930 right away',
    ],
    laws: ['IT Act 66C', 'IT Act 66D', 'BNS 318'],
  },
];

export const reportingSteps = [
  {
    title: 'Call 1930 immediately',
    body: 'The National Cybercrime Helpline works round the clock. The first few hours are the best chance of freezing the money, so call before anything else.',
  },
  {
    title: 'Tell your bank within 3 working days',
    body: 'Ask them to block the card, UPI or account and to record the complaint. Reporting within 3 working days can mean zero liability for you under the RBI rules.',
  },
  {
    title: 'File a complaint on cybercrime.gov.in',
    body: 'Register on the National Cyber Crime Reporting Portal, describe what happened and upload your evidence. Keep the acknowledgement number.',
  },
  {
    title: 'Get an FIR registered',
    body: 'Visit any police station or use an e-FIR where available. Under BNSS Section 173 a Zero FIR can be registered at any station and transferred later.',
  },
  {
    title: 'Escalate if nothing happens',
    body: 'If your bank does not resolve the complaint within 30 days, you can approach the RBI Integrated Ombudsman. Senior police officers and the courts are available for FIR refusal.',
  },
];

export const evidenceChecklist = [
  'Screenshots of chats, profiles, payment pages and apps',
  'Transaction IDs, UTR numbers, UPI IDs, account numbers and amounts',
  'The scammer\'s phone numbers, emails, links and social media handles',
  'Call logs, voice recordings and bank SMS or emails',
  'Bank statement showing the debit',
  'Do not delete chats or uninstall apps until you have saved copies',
];

export const officialResources = [
  {
    name: 'National Cyber Crime Reporting Portal',
    detail: 'File online complaints for financial fraud and other cybercrime, and track your complaint.',
    contact: 'cybercrime.gov.in',
    url: 'https://cybercrime.gov.in',
  },
  {
    name: 'National Cybercrime Helpline 1930',
    detail: 'Report financial fraud immediately so banks can be alerted to freeze the money.',
    contact: 'Dial 1930 (24×7)',
    url: 'tel:1930',
  },
  {
    name: 'Sanchar Saathi (Department of Telecommunications)',
    detail: 'Check mobile connections issued in your name, block lost phones, and report suspicious calls and messages.',
    contact: 'sancharsaathi.gov.in',
    url: 'https://sancharsaathi.gov.in',
  },
  {
    name: 'CERT-In',
    detail: 'India\'s national agency for cyber security incidents, with security advisories and incident reporting.',
    contact: 'cert-in.org.in',
    url: 'https://www.cert-in.org.in',
  },
  {
    name: 'Reserve Bank of India',
    detail: 'Banking rules, the list of regulated lenders, fraud-awareness material and the Integrated Ombudsman.',
    contact: 'rbi.org.in',
    url: 'https://www.rbi.org.in',
  },
  {
    name: 'NPCI (UPI)',
    detail: 'UPI safety tips and the dispute and complaint process for UPI payments.',
    contact: 'npci.org.in',
    url: 'https://www.npci.org.in',
  },
  {
    name: 'National Consumer Helpline',
    detail: 'Complaints about online shopping fraud, refunds and fake products.',
    contact: 'Dial 1915 · consumerhelpline.gov.in',
    url: 'https://consumerhelpline.gov.in',
  },
  {
    name: 'StopNCII.org',
    detail: 'Helps stop intimate images from being shared on participating platforms by creating a digital fingerprint of the image.',
    contact: 'stopncii.org',
    url: 'https://stopncii.org',
  },
];

export const readingList = [
  { title: 'Cyber Law: The Indian Perspective', author: 'Pavan Duggal', note: 'A broad introduction to Indian cyber law and the IT Act.' },
  { title: 'Information Technology Law and Practice', author: 'Vakul Sharma', note: 'A detailed commentary on the IT Act for students and lawyers.' },
  { title: 'Computers, Internet and New Technology Laws', author: 'Karnika Seth', note: 'Covers cybercrime, data protection and e-commerce law in India.' },
];
