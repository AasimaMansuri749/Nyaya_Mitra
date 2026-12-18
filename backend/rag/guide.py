"""The practical part of every answer: what to do now, who to contact, which documents to keep, and ready-to-send
complaint letters - specific to the KIND of fraud the user describes and to the facts they gave.

This is written by us (not by the AI model), so it is complete, consistent and fast, and it still works when the
model is offline. The model's job is only to explain THIS user's situation from the legal sources. Contacts match
the Helplines page (src/mock/helplineData.js); the liability figures come from the RBI 2017 circular in our library.

    from rag.guide import build_guide
    result["guide"] = build_guide(question, facts, llm_steps)

How it picks the advice:
    1. find the SCENARIO (OTP call, QR/collect trick, card misuse, loan-app threats, ...) from the user's words
    2. use that scenario's own explanation, steps, documents and notes
    3. adjust the steps to the facts the agent understood (already told the bank? money lost? shared an OTP?)
"""
import re

from .app_info import matches_other_topic
from .case_state import BANK_CLAIM, bank_question, credentials_question, incident_statement, you_told_me

# ------------------------------------------------------------------ contacts (shared building blocks)
C_1930 = {"name": "National Cybercrime Helpline", "how": "Call 1930 (24x7) or report on cybercrime.gov.in",
          "when": "First, if money was lost. This is how the bank is alerted to freeze the money."}
C_PORTAL = {"name": "National Cyber Crime Reporting Portal", "how": "cybercrime.gov.in",
            "when": "To file the online complaint and get an acknowledgement number. Keep it for the police and bank."}
C_BANK = {"name": "Your bank's fraud helpline and nodal officer", "how": "Number on your card or in the bank's official app",
          "when": "Right away to block the account/card, then in writing. The date you report decides how much you can lose."}
C_POLICE = {"name": "Nearest police station or cyber cell", "how": "Visit in person, or use the state e-FIR service where available",
            "when": "To register an FIR. A Zero FIR can be registered at any police station and transferred later."}
C_OMBUDSMAN = {"name": "RBI Integrated Ombudsman", "how": "Call 14448 or go to cms.rbi.org.in",
               "when": "If your bank does not resolve the complaint within 30 days, or you are not satisfied with its reply."}
C_NPCI = {"name": "Your UPI app and NPCI", "how": "Help section of your UPI app; npci.org.in for the dispute process",
          "when": "Raise the dispute with the app and your bank first. Use NPCI's process if it is not resolved."}
C_SANCHAR = {"name": "Sanchar Saathi (Chakshu)", "how": "sancharsaathi.gov.in",
             "when": "To report the scammer's phone number or suspicious calls and messages."}
C_TELCO = {"name": "Your mobile operator", "how": "Operator's customer care or nearest store, from another phone",
           "when": "Immediately, to get the SIM blocked or restored and to ask for the SIM-swap details in writing."}
C_SEBI = {"name": "SEBI SCORES", "how": "scores.sebi.gov.in",
          "when": "If the scheme claimed to be a regulated stock, trading or investment product."}
C_112 = {"name": "Emergency number", "how": "Call 112", "when": "Only if you are threatened with harm or in danger."}

# ------------------------------------------------------------------ shared notes
LIABILITY = [
    "RBI rule for unauthorised electronic transactions (2017 circular): if the fault is the bank's or a third-party "
    "breach, and you report within 3 working days, your liability is zero.",
    "If you report within 4 to 7 working days, your liability is limited to the transaction value or a fixed cap "
    "(Rs 5,000 for BSBD accounts, Rs 10,000 for most savings accounts and credit cards up to Rs 5 lakh), whichever is lower.",
    "After 7 working days, your liability follows the bank's Board-approved policy, so report right away and in writing.",
    "Once you report a valid unauthorised transaction, the bank must credit the amount within 10 working days, "
    "and resolve the complaint within 90 days.",
]
# The bank says the user authorised it (e.g. "authenticated with your UPI PIN"); the user says they did not.
# RBI 2017 circular, para 12 (in our library): the burden of proving customer liability lies on the bank.
BANK_DISPUTE_POINT = ("Your bank says the payment was authorised, but you say you did not make or approve it. Under the RBI "
                      "2017 circular (para 12), the burden of proving customer liability in an unauthorised electronic "
                      "transaction lies on the bank, so its claim alone does not settle the matter. Ask the bank in writing "
                      "how the transaction was authenticated (time, device, location). If it does not resolve your "
                      "complaint within 30 days, or you are not satisfied with its reply, complain to the RBI Integrated "
                      "Ombudsman (cms.rbi.org.in or 14448).")
NEGLIGENCE = ("Because you shared an OTP, PIN or card details, the bank may call this customer negligence. The RBI circular "
              "says that then the customer bears the loss until the transaction is reported, and any loss after "
              "reporting is borne by the bank. So report immediately; the bank may still choose to waive the liability.")
AUTHORISED = ("You approved this payment yourself, so the bank may say it was an authorised transaction, and the RBI "
              "zero-liability rule for unauthorised transactions may not apply. Your best chance of getting money back "
              "is speed: report on 1930 so the receiving account can be frozen, and file the FIR.")
NO_FEE = "Nobody can promise to get your money back for a fee. Official reporting channels are free."
FAKE_NUMBER = ("Be careful of fake helpline numbers on Google and of \"recovery agents\". Use only the number printed on "
               "your card or in the bank's official app.")
CHEATED_FIR = "The police can register an FIR for cheating and cyber offences even if you were tricked into paying yourself."

# documents, reused across scenarios
D_ID = "Photo ID (Aadhaar, PAN, passport or voter ID) and your address proof"
D_PHONE = "Your mobile number and email as registered with the bank"
D_STATEMENT = "Bank statement or passbook entry showing the fraudulent debit(s), with date, time and amount"
D_TXN = "Transaction details: transaction ID / UTR / reference number and the receiver's account or UPI ID"
D_ALERTS = "The bank's SMS and email alerts about the debit(s)"
D_BANKCOMPLAINT = "Your complaint to the bank and its complaint reference number"
D_ACK = "Acknowledgement number from cybercrime.gov.in or the 1930 call reference"
D_SCAMMER = "The scammer's phone numbers, UPI IDs, account numbers, email addresses, links and social media profiles"
D_SCREENSHOTS = "Screenshots of the chats, messages, links and payment screens"
D_CALLS = "Call log showing the scammer's number with date, time and duration (and any call recording)"

DOC_TIPS = ("Keep the originals and take printed copies for the police. Do not delete chats, call logs or apps until "
            "you have saved copies. Under BSA 2023, Section 63, a certificate may be needed for electronic evidence.")

# ------------------------------------------------------------------ the scenarios
# steps are (key, text); key "bank" / "report" marks the steps that change with the user's facts.
SCENARIOS = {
    "otp_vishing": {
        "title": "Someone posing as the bank, KYC team or customer care took your OTP or PIN",
        "category": "banking_fraud",
        "explain": (
            "A caller or message poses as your bank, a KYC or reward team, or customer care and creates urgency: your "
            "account will be blocked, your card is expiring, there is a refund for you. The aim is to make you read out "
            "an OTP, PIN, CVV or card number, which lets them log in or pay from your account. A real bank never asks "
            "for these, and an OTP is only for a payment that you start."),
        "steps": [
            ("bank", "Call your bank's fraud helpline right now (number on your card or in the bank's app, not from the caller). Ask them to block net banking, UPI and the card, and to put a hold on the transaction."),
            ("report", "Call 1930 or report on cybercrime.gov.in. Give the amount, time, transaction ID and the number that called you."),
            (None, "Open your bank app or statement and check every debit from the last 24 hours, including small test amounts. Also check that no new payee, loan or credit limit was added; ask the bank to remove them."),
            (None, "Change your net banking password, UPI PIN and ATM PIN, using your own phone. Do not give OTPs to anyone who calls you back."),
            (None, "Send the bank a written complaint (email, app or branch) saying exactly when you reported by phone, and ask for a complaint number. The letter below can be used."),
            (None, "Keep the OTP SMS itself: it usually names the merchant or amount it was sent for. Save the call log and any messages."),
            (None, "Register an FIR at the nearest police station or cyber cell, with the cybercrime.gov.in acknowledgement number."),
        ],
        "docs": [D_STATEMENT, D_ALERTS, "The OTP SMS you received (it often shows what the OTP was for) and any SMS or WhatsApp from the fraudster",
                 D_CALLS, D_TXN, D_BANKCOMPLAINT, D_ACK, "Proof that your card or net banking was blocked", D_ID, D_PHONE],
        "info": [NEGLIGENCE] + LIABILITY + [FAKE_NUMBER, NO_FEE],
        "contacts": [C_BANK, C_1930, C_PORTAL, C_POLICE, C_SANCHAR, C_OMBUDSMAN],
        "bank_letter": "unauthorised",
    },
    "remote_access": {
        "title": "A screen-sharing or remote-access app was installed",
        "category": "banking_fraud",
        "explain": (
            "Fraudsters ask you to install an app such as AnyDesk, TeamViewer or QuickSupport \"to fix a problem\" or "
            "\"to process a refund\". The app lets them see your screen, read your OTPs and use your banking apps "
            "directly. Anything you open while it is running, they can see."),
        "steps": [
            ("bank", "Switch on airplane mode or turn off Wi-Fi and mobile data now, to cut their connection. Then call your bank's fraud helpline from another phone and ask them to block net banking, UPI and cards."),
            (None, "Uninstall the remote-access app. Do not log in to any banking app on this phone until it is cleaned; if possible factory-reset it or take it to a service centre."),
            ("report", "Call 1930 or report on cybercrime.gov.in, and mention that a remote-access app was used."),
            (None, "From a different, clean device change your net banking and email passwords, UPI PIN and ATM PIN. Log out of all sessions."),
            (None, "Check your bank statement, loans, linked cards and new beneficiaries; tell the bank in writing about everything you did not do."),
            (None, "Note the app name, the date it was installed and the number of the person who asked you to install it."),
            (None, "Register an FIR at the nearest police station or cyber cell."),
        ],
        "docs": [D_STATEMENT, D_ALERTS, "Screenshot of the installed app and the date it was installed (Settings > Apps)", D_CALLS,
                 D_TXN, D_BANKCOMPLAINT, D_ACK, D_ID, D_PHONE],
        "info": [NEGLIGENCE] + LIABILITY + [FAKE_NUMBER, NO_FEE],
        "contacts": [C_BANK, C_1930, C_PORTAL, C_POLICE, C_SANCHAR, C_OMBUDSMAN],
        "bank_letter": "unauthorised",
    },
    "sim_swap": {
        "title": "Your SIM stopped working or was swapped",
        "category": "banking_fraud",
        "explain": (
            "In a SIM-swap fraud the criminal gets a duplicate of your SIM, often with fake documents, so your calls "
            "and OTPs reach them. A sudden loss of network without a reason is the warning sign. They then reset your "
            "banking passwords and take money using the OTPs sent to your number."),
        "steps": [
            (None, "Call your mobile operator from another phone and get the SIM blocked or your number restored. Ask for the SIM-swap details and date in writing."),
            ("bank", "Call your bank's fraud helpline and ask them to block net banking, UPI and cards, and to stop OTPs going to the mobile number until you re-verify."),
            ("report", "Call 1930 or report on cybercrime.gov.in with the time your network stopped working."),
            (None, "Change your passwords and UPI PIN from a safe device; change the password of the email linked to your bank."),
            (None, "Check the statement and your email for every transaction since the network went down, and list them."),
            (None, "Write to the bank and to the operator, ask for complaint numbers, and keep copies."),
            (None, "Register an FIR at the nearest police station or cyber cell."),
        ],
        "docs": [D_ID, D_PHONE, "Letter or message from the operator confirming the SIM swap, with date and time", "Proof of when your network stopped (screenshot of 'No service', call log gap)",
                 D_STATEMENT, D_ALERTS, D_TXN, D_BANKCOMPLAINT, D_ACK],
        "info": LIABILITY + ["A SIM can only be replaced after the SIM holder is verified. Ask the operator how the duplicate was issued; this helps the police.", FAKE_NUMBER],
        "contacts": [C_TELCO, C_BANK, C_1930, C_PORTAL, C_POLICE, C_SANCHAR, C_OMBUDSMAN],
        "bank_letter": "unauthorised",
    },
    "card_fraud": {
        "title": "Card used without your permission",
        "category": "banking_fraud",
        "explain": (
            "Card fraud means someone used your debit or credit card, or its details, without your knowledge: cloned at "
            "an ATM or shop, details stolen from a fake site, or card-not-present purchases. Often there is no OTP, or "
            "the OTP was taken by a trick. The card network and bank can trace the merchant."),
        "steps": [
            ("bank", "Block the card immediately in the bank app or by calling the number on the back of the card. Ask the bank to issue a new card."),
            ("report", "Call 1930 or report on cybercrime.gov.in with the card's last 4 digits, the transactions and merchants shown."),
            (None, "Ask the bank for the details of each disputed transaction: merchant name, date, time, location, and whether an OTP was sent."),
            (None, "Send a written dispute to the bank for every unauthorised transaction and ask for the amount to be credited within 10 working days under the RBI rule. The letter below can be used."),
            (None, "Do not hand your card to anyone. Check where the card was last used (ATM, shop, petrol pump, online site) and note it."),
            (None, "Register an FIR at the nearest police station or cyber cell, especially if an ATM or shop skimmer is suspected."),
        ],
        "docs": ["Card statement or account statement with the disputed transactions marked", D_ALERTS,
                 "Card details: the last 4 digits only, and proof the card was blocked (SMS or call reference)", "Where and when you last used the card (ATM or shop slip, receipts)",
                 D_BANKCOMPLAINT, D_ACK, D_ID, D_PHONE],
        "info": LIABILITY + ["Never share the full card number, expiry and CVV on a call or link. Only the last 4 digits are needed for you to identify a card to the bank.", NO_FEE],
        "contacts": [C_BANK, C_1930, C_PORTAL, C_POLICE, C_OMBUDSMAN],
        "bank_letter": "unauthorised",
    },
    "unauthorised_debit": {
        "title": "Money was debited from your account that you did not authorise",
        "category": "banking_fraud",
        "explain": (
            "An unauthorised electronic transaction is money leaving your account without your consent, with no OTP or "
            "approval from you. It can come from a data breach, a hacked account, a malicious app or a device you "
            "used. In many cases the RBI rules protect you if you report on time."),
        "steps": [
            ("bank", "Call your bank's fraud helpline now and ask them to block net banking, UPI and cards, and to mark the transaction as disputed."),
            ("report", "Call 1930 or report on cybercrime.gov.in with the transaction ID, amount and time."),
            (None, "Write down every debit you do not recognise, from your statement and SMS alerts."),
            (None, "Change your passwords and UPI PIN from a safe device, and remove unknown apps or links from your phone."),
            (None, "Send the bank a written complaint stating when you first noticed the debit and when you reported it, and ask for the amount to be credited within 10 working days. The letter below can be used."),
            (None, "Register an FIR at the nearest police station or cyber cell if the bank does not resolve it."),
        ],
        "docs": [D_STATEMENT, D_ALERTS, D_TXN, "Date and time you first noticed the debit, and when you reported it to the bank", D_BANKCOMPLAINT,
                 D_ACK, D_ID, D_PHONE],
        "info": LIABILITY + [FAKE_NUMBER, NO_FEE],
        "contacts": [C_BANK, C_1930, C_PORTAL, C_POLICE, C_OMBUDSMAN],
        "bank_letter": "unauthorised",
    },
    "phishing_link": {
        "title": "You clicked a fake link, APK or KYC message",
        "category": "banking_fraud",
        "explain": (
            "Phishing uses an SMS, email or WhatsApp message that looks like your bank, a courier or a government "
            "service, with a link or an app file (APK). The page asks for your card, net banking login or OTP, or the "
            "app silently reads your SMS. Whatever you typed there should be treated as stolen."),
        "steps": [
            ("bank", "If you entered any banking details, call your bank's fraud helpline now and block net banking, UPI and cards."),
            (None, "Do not click or open more links. If you installed an app from the link, uninstall it and run a security scan."),
            (None, "Change the password and PIN of every account where you used the same details, from a safe device."),
            ("report", "Report the link, number or email on cybercrime.gov.in (call 1930 if money was lost) and on Sanchar Saathi (Chakshu)."),
            (None, "Take screenshots of the message and the fake page, with the link visible, before deleting."),
            (None, "Check your statement for debits and tell the bank in writing about any you did not make."),
        ],
        "docs": ["Screenshot of the message and the fake page, with the full link or sender number visible", "Name of the app or APK file installed, if any",
                 D_STATEMENT, D_ALERTS, D_BANKCOMPLAINT, D_ACK, D_ID, D_PHONE],
        "info": [NEGLIGENCE, "Banks and government services do not ask you to install an app or enter your login from a message link. Open your bank's official app instead."] + LIABILITY + [NO_FEE],
        "contacts": [C_BANK, C_PORTAL, C_1930, C_SANCHAR, C_POLICE],
        "bank_letter": "unauthorised",
    },
    "upi_paid_scam": {
        "title": "You sent money by UPI to a scammer",
        "category": "upi_fraud",
        "explain": (
            "In this fraud you are persuaded to send the money yourself: a prize or lottery SMS, a refund, a fake "
            "buyer or seller, a 'courier fee', or someone pretending to be a friend in trouble. Because you approved "
            "the payment, banks treat it as authorised, which is why quick reporting to freeze the receiving account "
            "matters so much."),
        "steps": [
            ("report", "Call 1930 now or report on cybercrime.gov.in. Give the receiver's UPI ID or number, the amount, the date and time, and the transaction ID."),
            ("bank", "Call your bank and your UPI app's support, and tell them to flag this as fraud and to inform the receiving bank to hold the money. Ask for a complaint number."),
            (None, "Do not send any more money for a 'claim fee', 'tax', 'unlock fee' or 'verification amount'. The prize or refund does not exist."),
            (None, "Take screenshots of the SMS or chat, the payment confirmation, and the receiver's name, number and UPI ID."),
            (None, "Report the sender's number on Sanchar Saathi (Chakshu) and block it only after you have saved the evidence."),
            (None, "Send the bank a written complaint (the letter below can be used) and register an FIR at the nearest police station or cyber cell."),
        ],
        "docs": ["UPI payment confirmation or bank entry showing the amount, date, time and UTR / transaction ID", "Receiver's UPI ID, name and phone number as shown in the app",
                 "The prize, refund or offer SMS or chat, with the sender's number and any link", D_BANKCOMPLAINT, D_ACK, D_STATEMENT, D_ID, D_PHONE],
        "info": [AUTHORISED, CHEATED_FIR, "A very small amount is still worth reporting: the same account may have cheated many people, and one complaint strengthens the case.", NO_FEE],
        "contacts": [C_1930, C_PORTAL, C_BANK, C_NPCI, C_POLICE, C_SANCHAR],
        "bank_letter": "authorised",
    },
    "upi_receive_trick": {
        "title": "A QR code or 'collect request' took money from you",
        "category": "upi_fraud",
        "explain": (
            "To receive money you never need to enter a UPI PIN or scan a QR code. Fraudsters, often posing as buyers "
            "on online marketplaces, send a QR code or a 'collect request' and say it is to send you the money. When "
            "you scan and enter your PIN, the money goes out of your account instead."),
        "steps": [
            ("report", "Call 1930 now or report on cybercrime.gov.in with the transaction ID, the UPI ID that sent the request and the amount."),
            ("bank", "Call your bank and your UPI app's support, say the request was a fraud, and ask them to contact the receiving bank to hold the money."),
            (None, "Open your UPI app's pending requests and decline anything you do not recognise. Change your UPI PIN."),
            (None, "Screenshot the chat on the marketplace or WhatsApp, the QR code, the request and the person's profile and number before they delete it."),
            (None, "Report the listing or profile to the platform, and the phone number to Sanchar Saathi."),
            (None, "Send the bank a written complaint (the letter below can be used) and register an FIR."),
        ],
        "docs": ["UPI app transaction history screenshot showing the debit and the request", "Chat with the buyer or seller, their profile link and phone number", "The QR code or collect request screenshot",
                 D_TXN, D_STATEMENT, D_BANKCOMPLAINT, D_ACK, D_ID, D_PHONE],
        "info": [AUTHORISED, "Remember: to receive money you do not enter a PIN or scan anything. Any request that says otherwise is a trick.", CHEATED_FIR, NO_FEE],
        "contacts": [C_1930, C_PORTAL, C_BANK, C_NPCI, C_POLICE, C_SANCHAR],
        "bank_letter": "authorised",
    },
    "task_investment": {
        "title": "Work-from-home task, investment or trading scheme",
        "category": "banking_fraud",
        "explain": (
            "These schemes start with a message offering part-time work, easy returns or a trading tip. You do small "
            "tasks or see profits on a website, so you pay more, then you are told to pay tax, a 'security deposit' "
            "or a 'release fee' to withdraw. The profits on screen are fake and the withdrawal never comes."),
        "steps": [
            (None, "Stop paying immediately. Every extra 'fee' to unlock your withdrawal is part of the fraud."),
            ("report", "Call 1930 or report on cybercrime.gov.in. List every payment with date, amount, UTR and the account or UPI ID it went to."),
            ("bank", "Tell your bank in writing about each payment and ask them to inform the receiving banks to hold the funds."),
            (None, "Take screenshots of the group chat (Telegram or WhatsApp), the website or app, the 'profit' dashboard, and the profile and phone number of the person."),
            (None, "Do not delete the chat or uninstall the app. If crypto was used, save the wallet address and transaction hash."),
            (None, "Register an FIR at the nearest police station or cyber cell with all payment details."),
        ],
        "docs": ["Table of every payment: date, amount, UTR / transaction ID, and receiver's account or UPI ID", "Bank statement showing each payment",
                 "Screenshots of the chat group, the offer message, the website or app and the 'profits' shown", "Name, phone number and social media profile of the person who recruited you",
                 "Wallet address and transaction hash, if crypto was used", D_BANKCOMPLAINT, D_ACK, D_ID, D_PHONE],
        "info": [AUTHORISED, "Real tasks and jobs never ask you to deposit money first, and returns that look too high are a warning sign.", CHEATED_FIR, NO_FEE],
        "contacts": [C_1930, C_PORTAL, C_BANK, C_POLICE, C_SEBI, C_SANCHAR],
        "bank_letter": "authorised",
    },
    "loan_app": {
        "title": "Loan app fees, threats or harassment",
        "category": "loan_fraud",
        "explain": (
            "Illegal instant-loan apps ask for upfront 'processing' fees, take access to your contacts and photos, "
            "then demand much more than you borrowed and threaten you or send shaming messages to your contacts. "
            "Threats, morphed photos and messages to your contacts are crimes whatever you owe."),
        "steps": [
            (None, "Do not pay any more fees, 'extension charges' or threatened 'penalties'. Do not click links they send."),
            (None, "Screenshot everything before blocking: the app, the loan terms, each threat, abusive message, call log and the numbers used."),
            (None, "Remove the app's permissions for contacts, photos and files in your phone settings, then uninstall it after saving the evidence."),
            ("report", "Report on cybercrime.gov.in, and call 1930 if you paid any money. Give the app name, company name and payment details."),
            (None, "Tell your close contacts that any message about you from the app is a threat tactic, so they can ignore it and keep the messages."),
            (None, "File an FIR for the threats or extortion at the nearest police station. If you are in danger, call 112."),
        ],
        "docs": ["Screenshots of the app, its listing in the app store, its company name and the loan terms", "Every threatening or abusive message, call log and recording, with the numbers used",
                 "Proof of payments you made: bank statement or UPI receipt with the transaction ID", "Screenshots of morphed photos or messages sent to your contacts, from the people who received them",
                 D_SCAMMER, D_ACK, D_ID, D_PHONE],
        "info": ["Threatening you, defaming you or sending your photos to your contacts is a crime (criminal intimidation, extortion and offences under the IT Act), even if you really took a loan.",
                 "Only loans from RBI-regulated banks and registered NBFCs are covered by RBI's lending rules. If the app is not one of them, you do not have to pay its inflated charges because it threatens you.",
                 "Do not borrow from another app to repay the first one; it usually deepens the trap.", NO_FEE],
        "contacts": [C_PORTAL, C_1930, C_POLICE, C_SANCHAR, C_112],
        "bank_letter": None,
        "sections": "loan",
    },
}

# generic fallback, used when no scenario matches
GENERIC = {
    "title": "Online financial fraud",
    "category": "other",
    "explain": ("This looks like an online financial or cyber fraud. The steps below apply to most cases: stop the loss, "
                "report fast, and keep proof."),
    "steps": [
        ("report", "Call 1930 if you lost money online, or report on cybercrime.gov.in."),
        ("bank", "Tell your bank at once if any account, card or UPI was involved, and get the complaint in writing."),
        (None, "Stop talking to the scammer and do not send more money or personal details."),
        (None, "Save screenshots, transaction IDs, phone numbers and messages as proof."),
        (None, "Register an FIR at the nearest police station or cyber cell."),
    ],
    "docs": [D_STATEMENT, D_TXN, D_ALERTS, D_SCREENSHOTS, D_SCAMMER, D_ACK, D_ID, D_PHONE],
    "info": [CHEATED_FIR, FAKE_NUMBER, NO_FEE],
    "contacts": [C_1930, C_PORTAL, C_BANK, C_POLICE],
    "bank_letter": "authorised",
}

# first match wins, so the most specific scenarios come first
RULES = [
    ("remote_access", r"anydesk|any desk|teamviewer|team viewer|quicksupport|screen.?shar|remote (?:access|control|app)|airdroid"),
    ("sim_swap", r"sim.?swap|duplicate sim|sim (?:card )?(?:stopped|blocked|deactivated|was swapped)|lost (?:my )?(?:network|signal)|no (?:network|signal) (?:on|in) my"),
    ("loan_app", r"loan app|lending app|instant loan|digital loan|\bloan\b.*(?:threat|harass|morph|recovery|contacts)|"
                 r"(?:threat|harass|morph|recovery agent).*\bloan\b|processing fee|upfront fee|advance fee"),
    ("task_investment", r"\btask|work.?from.?home|part.?time job|telegram|investment|invest(?:ed)?\b|trading|crypto|"
                        r"returns|profit|(?:cannot|can.?t|unable to|not able to) withdraw|withdrawal|ipo|stock tip|deposit(?:ed)? (?:money|rs|₹|\d)"),
    ("upi_receive_trick", r"qr code|scan(?:ned)?\b|collect request|payment request|to receive money|olx|buyer|"
                          r"marketplace|request money"),
    ("card_fraud", r"\batm\b|skimm|clon(?:e|ed|ing)|swip(?:e|ed)|card (?:was|got) (?:used|misused|charged)|"
                   r"(?:debit|credit) card.*(?:used|charged|misuse|stolen)|card(?:-| )not(?:-| )present"),
    ("phishing_link", r"\blink\b|\bapk\b|phishing|fake (?:app|website|site|sms|email)|clicked|opened (?:a |the )?(?:file|attachment)"),
    ("otp_vishing", r"\botp\b|\bcvv\b|\bpin\b|kyc|bank (?:representative|official|executive|manager|employee)|customer care|"
                    r"posing as|pretend|claiming to be|claimed to be|fake call|called me|account (?:will be )?block|card (?:will )?expire"),
    # A clear denial ("without my permission", "I did not make it") beats the UPI keyword below: "someone transferred
    # money by UPI without my permission" is an unauthorised debit, not a scam the user paid into themselves.
    ("unauthorised_debit", r"without my (?:permission|consent|knowledge|approval|authori[sz]ation)|unauthori[sz]ed|"
                           r"not (?:done by me|authori[sz]ed by me)|didn.?t (?:authori[sz]e|make|do) (?:it|this|that|the|any)|"
                           r"did not (?:authori[sz]e|make|do) (?:it|this|that|the|any)"),
    ("upi_paid_scam", r"\bupi\b|gpay|google pay|phonepe|paytm|bhim|transferred|sent (?:rs|₹|money)|prize|lottery|refund|"
                      r"courier|lucky|reward|cashback|friend in need"),
    ("unauthorised_debit", r"debited|deducted|unauthori[sz]ed|without my|not (?:me|done by me)|didn.?t (?:do|authori[sz]e|make)|"
                           r"did not (?:do|authori[sz]e|make)|money (?:was )?(?:taken|gone|withdrawn)|withdrawn"),
]

FRAUD_WORDS = (r"fraud|scam|cheat|fake|phish|hack|stolen|\bsteal|threat|blackmail|extort|harass|unauthori[sz]ed|debited|"
               r"deducted|lost (?:money|rs|₹)|duped|trapped|spam|suspicious|\bupi\b|\botp\b|\bbank\b|\bloan\b|\bcard\b|"
               r"\baccount\b|\bpin\b|\bkyc\b|\bqr\b|\bpayment\b|\bmoney\b|\bsim\b")

# Words that show a message is about our subject (fraud, banking, payments, cyber crime, the law and rights around them).
DOMAIN_WORDS = (r"fraud|scam|cheat|phish|hack|stolen|\bsteal|threat|blackmail|extort|harass|unauthori[sz]ed|debit|credit|"
                r"deduct|duped|trapped|spam|suspicious|upi|otp|bank|loan|card|account|\bpin\b|kyc|\bqr\b|payment|pay\b|paid|"
                r"money|rupee|rs\.?\s*\d|₹|\bsim\b|wallet|paytm|gpay|phonepe|bhim|netbanking|net banking|atm|cheque|transaction|"
                r"transfer|refund|liabil|rbi|ombudsman|section|\bbns|bnss|\bact\b|\bfir\b|police|complain|cyber|crime|"
                r"\blaw\b|legal|\brights?\b|identity|personation|forg|intimidat|1930|helpline|insurance|invest|crypto|"
                r"password|\blink\b|\bapp\b|\bapk\b|scheme|task|lottery|prize|fake|impersonat|morph|recovery|"
                r"lawyer|advocate|court|evidence|screenshot|arrest|parcel|customs|\bcbi\b|narcotic|\bcall|sms|whatsapp|telegram|"
                r"e-?mail|message|website|online|internet|digital")
CONTEXT_WORDS = (r"\b(?:i|i'm|i've|my|me|mine|we|our|us|it|its|this|that|these|those|they|them|their|he|she|him|her|now|"
                 r"should|shall|will|would|next|then|after|before|soon|long|still|already|yet|again|more|else)\b")
QUESTION_START = re.compile(r"^\s*(?:what|who|whom|whose|where|which|why|how|when|tell me|explain|define|name|list|give me|"
                            r"can you tell|do you know|is it true|capital|translate|write|calculate|solve)\b|\?\s*$", re.I)


def looks_off_topic(message):
    """True for a standalone question that has nothing to do with fraud, banking or the law ("What is the capital of
    France?"). Judged on the latest message ALONE, so it also works in the middle of a fraud chat. It only says yes when
    the message is clearly a general question: short replies to our follow-up questions ("Today at 3pm", "yes", "2") and
    anything that mentions money, banks, cyber crime or the law are never off-topic. When unsure, False (the AI decides)."""
    text = (message or "").strip().lower()
    if not text or len(text.split()) > 40 or re.search(DOMAIN_WORDS, text):
        return False
    if matches_other_topic(text):           # landlord, divorce, tax ... clearly another subject, even said in the first person
        return True
    # "what should I do now?", "how long will it take?", "who do I call?": about the user's own case, so not general
    if re.search(CONTEXT_WORDS, re.sub(r"\b(?:tell|give|show) me\b", " ", text)):
        return False
    return bool(QUESTION_START.search(text))


# "I did not share any OTP or PIN" must not look like an OTP scam, and "I did not approve any collect request" must not
# look like a collect-request trick. The whole denied list is removed ("OTP or PIN", "OTP, PIN and CVV").
_ITEMS = r"otp|pin|cvv|password|card details|collect requests?|payment requests?|qr codes?|links?"
NEGATED = re.compile(r"(?:did not|didn.?t|never|not|without|no)\s+(?:\w+\s+){0,4}?(?:" + _ITEMS + r")"
                     r"(?:\s*(?:,|or|and|/|nor)\s*(?:any\s+|my\s+|the\s+|upi\s+)?(?:" + _ITEMS
                     + r"|payments?|transactions?))*\b")
# Words showing the user was actually called / tricked into an OTP (not just a bank's claim that a PIN was used)
VISHING_CONTACT = (r"called me|\bcall\b|kyc|customer care|posing as|pretend|claim(?:ing|ed) to be|"
                   r"bank (?:representative|official|executive)")


def detect_scenario(question, facts=None):
    """Which kind of fraud this is, from the user's own words (None if nothing matches).
    `facts` (the case facts, see case_state.py) overrides keyword guesses that contradict what the user confirmed."""
    text = BANK_CLAIM.sub(" ", (question or "").lower())        # "my bank says my PIN was used" is not the user's act
    text = NEGATED.sub(" ", text)
    name = next((n for n, pattern in RULES if re.search(pattern, text)), None)
    facts = facts or {}
    if facts.get("authorised") == "no":
        # The user says they did not make or approve the payment: never treat it as a scam they paid into themselves.
        if name is None or SCENARIOS.get(name, {}).get("bank_letter") == "authorised":
            return "unauthorised_debit"
    if name == "otp_vishing" and facts.get("shared_credentials") == "no" and not re.search(VISHING_CONTACT, text):
        return "unauthorised_debit"
    return name


AUTHORISED_NOTE = ("The user approved the payment themselves after being tricked, so the RBI rules on UNAUTHORISED "
                   "transactions may not apply to them. Do not tell them they are not liable or will get a refund; "
                   "stress reporting fast so the receiving account can be frozen.")


def scenario_note(question, facts=None):
    """A fact for the answer-writing model when the kind of fraud changes who bears the loss (else "")."""
    name = detect_scenario(question, facts)
    return AUTHORISED_NOTE if name in ("upi_paid_scam", "upi_receive_trick", "task_investment") else ""


def _in_scope(question, facts):
    if facts and "in_scope" in facts:
        return bool(facts["in_scope"])
    return detect_scenario(question, facts) is not None or bool(re.search(FRAUD_WORDS, (question or "").lower()))


# ------------------------------------------------------------------ adapt the steps to the user's facts
BANK_TOLD = {
    "unauthorised": {
        "within_3_days": "You told the bank within 3 working days, which is the best case under the RBI rule. Now put it in writing (email, app or branch letter) and keep the complaint number and the date you reported.",
        "4_to_7_days": "You told the bank within 4 to 7 working days, so your liability may be capped at a fixed amount. Put the complaint in writing now (the letter below can be used) and ask the bank to confirm your liability under the RBI rules.",
        "after_7_days": "You told the bank after more than 7 working days, so your liability follows the bank's Board-approved policy. Send a written complaint now, ask the bank for that policy, and go to the RBI Ombudsman if it refuses.",
        "not_yet": "You have not told the bank yet, so every day counts: under the RBI rule your liability is zero only if you report within 3 working days, and it is capped if you report within 7. Call the bank's fraud helpline now and put it in writing.",
    },
    "authorised_not_yet": "You have not told your bank yet. Do it now: ask it to alert the receiving bank so the money can be held, and put the complaint in writing (the letter below can be used).",
    "authorised": "You have told the bank. Now put it in writing (the letter below can be used), ask it to inform the receiving bank to hold the money, and keep the complaint number.",
}
NO_MONEY_LOST = ("No money has been taken yet, so report the attempt on cybercrime.gov.in and keep the proof. "
                 "Call 1930 at once if any amount is debited.")


def _adapt_steps(steps, facts, bank_letter):
    facts = facts or {}
    kind = "unauthorised" if bank_letter == "unauthorised" else "authorised"
    told = facts.get("told_bank")
    out = []
    for key, text in steps:
        if key == "bank" and told in ("within_3_days", "4_to_7_days", "after_7_days"):
            text = BANK_TOLD["unauthorised"][told] if kind == "unauthorised" else BANK_TOLD["authorised"]
        elif key == "report" and facts.get("money_lost") == "no":
            text = NO_MONEY_LOST
        out.append(text)
    return out


def _words(text):
    return set(re.findall(r"[a-z]{4,}", text.lower()))


def _merge_steps(base, extra):
    """Our steps first; add the AI's situation-specific steps unless they repeat one we already have."""
    out = list(base)
    for text in extra or []:
        w = _words(text)
        if w and all(len(w & _words(b)) / len(w) < 0.5 for b in base):
            out.append(text)
    return out


# ------------------------------------------------------------------ explaining THIS user's situation
def situation_points(name, facts):
    """What the rules mean for this user, from our own curated notes (RBI 2017 circular etc.) and the facts they gave.
    Used when the AI model's own wording could not be verified, so the user still gets a real explanation."""
    facts = facts or {}
    s = SCENARIOS.get(name)
    told, shared = facts.get("told_bank"), facts.get("shared_credentials")
    if s is None:                                                    # kind of fraud not recognised
        return [CHEATED_FIR, "Whatever the details, the fastest way to limit the loss is to report on 1930 / "
                "cybercrime.gov.in and tell your bank, then to keep all proof. " + NO_FEE]
    kind, pts = s["bank_letter"], []
    if kind == "unauthorised" and facts.get("bank_response") and facts.get("authorised") == "no":
        pts.append(BANK_DISPUTE_POINT)
    if kind == "unauthorised":
        if shared == "yes":
            pts.append(NEGLIGENCE)
        elif shared == "no":
            pts.append("You say you did not share any OTP, PIN or card details, so the fault is unlikely to be yours and "
                       "the RBI rule on unauthorised transactions can protect you.")
        else:
            pts.append("If the transaction was unauthorised, the RBI rules can protect you. How much you can lose depends "
                       "mainly on how fast you tell the bank and on whether you shared an OTP or PIN.")
        if told in BANK_TOLD["unauthorised"]:
            pts.append(BANK_TOLD["unauthorised"][told])
        else:
            pts += [LIABILITY[0], LIABILITY[1]]
        pts.append(LIABILITY[3])
    elif kind == "authorised":
        pts += [AUTHORISED, CHEATED_FIR]
        pts.append(BANK_TOLD["authorised"] if told in ("within_3_days", "4_to_7_days", "after_7_days") else
                   BANK_TOLD["authorised_not_yet"] if told == "not_yet" else
                   "Report to 1930 and to your bank at once. The sooner the receiving bank is alerted, the better the "
                   "chance that the money is still there to be frozen.")
    else:                                                            # loan app: threats are crimes whatever you owe
        pts += s["info"][:2]
    return pts


def fact_points(text, facts):
    """Only the lines that depend on what the user has told us (how soon the bank was told, whether they shared an OTP),
    so even a model-written answer starts with where THIS user stands."""
    facts = facts or {}
    s = SCENARIOS.get(detect_scenario(text, facts))
    if s is None:
        return []
    told, shared, kind, pts = facts.get("told_bank"), facts.get("shared_credentials"), s["bank_letter"], []
    if kind == "unauthorised" and facts.get("bank_response") and facts.get("authorised") == "no":
        pts.append(BANK_DISPUTE_POINT)
    if kind == "unauthorised" and shared in ("yes", "no"):
        pts.append(NEGLIGENCE if shared == "yes" else "You say you did not share any OTP, PIN or card details, so the fault "
                   "is unlikely to be yours and the RBI rule on unauthorised transactions can protect you.")
    if kind == "unauthorised" and told in BANK_TOLD["unauthorised"]:
        pts.append(BANK_TOLD["unauthorised"][told])
    elif kind == "authorised" and told in ("within_3_days", "4_to_7_days", "after_7_days"):
        pts.append(BANK_TOLD["authorised"])
    elif kind == "authorised" and told == "not_yet":
        pts.append(BANK_TOLD["authorised_not_yet"])
    return pts


def situation_explanation(text, facts, new_facts=None, previous=None):
    """Plain-text (markdown) explanation of the user's situation and rights, built without the AI model.
    new_facts: in a follow-up, only the facts the LATEST message added (the rest was already acknowledged).
    previous:  (text, facts) of the conversation before this message; points already explained then are not repeated."""
    facts = facts or {}
    name = detect_scenario(text, facts)
    lines = []
    told = you_told_me(facts)       # the confirmed facts of the whole conversation, written by us
    if new_facts is not None:
        if new_facts:
            lines.append("**Noted from your message:**\n" + "\n".join(f"- {t}" for t in new_facts))
    elif len(told) >= 2:
        lines.append("**What you have told me:**\n" + "\n".join(f"- {t}" for t in told))
    elif facts.get("situation"):    # the model writes "The user sent ..."; speak to the user instead
        said = re.sub(r"^(?:the )?(?:user|person|victim|customer)\b(?:'s)?", "You", facts["situation"].strip(), flags=re.I)
        lines.append(f"**What you told me:** {said}")
    points = situation_points(name, facts)
    if previous:
        before = set(situation_points(detect_scenario(previous[0], previous[1]), previous[1]))
        fresh = [p for p in points if p not in before]
        if not fresh:                   # nothing new follows from this message: say so, with the one key point
            lines.append("**This does not change what I explained earlier:**\n- " + points[0])
            return "\n\n".join(lines)
        points = fresh
    lines.append("**What this means for you:**\n" + "\n".join(f"- {p}" for p in points))
    return "\n\n".join(lines)


# ------------------------------------------------------------------ asking only what is still needed
def _said(text, facts):
    """Which useful details has the user already given? (so we never ask for them twice)"""
    t = (text or "").lower()
    facts = facts or {}
    return {
        "amount": bool(re.search(r"(?:₹|rs\.?|inr|rupees?)\s*\d|\d[\d,]*\s*(?:rs\b|rupees?|₹|k\b|lakhs?|thousand)|\b\d{3,}\b", t)),
        "when": bool(re.search(r"today|yesterday|tonight|this (?:morning|evening|afternoon)|last (?:night|week|month)|\bago\b|"
                               r"\b\d+\s*(?:hours?|hrs?|days?|minutes?|mins?|weeks?)\b|\bon \d|\d{1,2}[/-]\d{1,2}|"
                               r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s*\d|"
                               r"(?:mon|tues|wednes|thurs|fri|satur|sun)day|just now|few (?:minutes|hours)", t)),
        "bank": facts.get("told_bank", "unknown") != "unknown" or bool(re.search(
            r"(?:told|informed|called|reported|complain\w*|contacted|emailed).{0,30}(?:bank|1930|police|cyber)|"
            r"(?:bank|1930|police).{0,25}(?:told|informed|reported|blocked)|not (?:yet )?(?:told|reported|informed)|"
            r"(?:haven.?t|have not|didn.?t|did not) (?:told|reported|informed|called)", t)),
        "credentials": facts.get("shared_credentials", "unknown") != "unknown" or bool(re.search(
            r"\b(?:otp|pin|cvv|password)\b|screen.?shar|anydesk|teamviewer", t)),
        "receiver": bool(re.search(r"@[a-z]{2,}|upi id|account (?:number|no)|\b\d{10}\b|\butr\b|transaction id", t)),
        "paid": facts.get("money_lost", "unknown") != "unknown" or bool(re.search(r"\bpa(?:id|y)\b|deposit|transferr?ed|sent", t)),
        "contacts": bool(re.search(r"contacts?|friends?|family|relatives?|photos?|morph|gallery|colleagues?", t)),
    }


# (detail, question) in order of importance. The first ones not yet answered are asked.
Q_WHEN = ("when", "When did this happen (date and approximate time)? Money can only be frozen quickly if the receiving "
                  "bank is alerted early.")
Q_BANK_UPI = ("bank", "Have you already called 1930 or told your bank about this payment? If yes, how long after the payment?")
Q_BANK_DEBIT = ("bank", "How soon after the debit did you tell your bank: the same day or within 3 working days, 4 to 7 "
                        "working days, later, or not yet? This decides how much of the loss you can be asked to bear.")
Q_AMOUNT = ("amount", "How much money was involved, and how was it paid (UPI, card, net banking)?")
Q_RECEIVER = ("receiver", "Do you have the receiver's UPI ID, phone number or account number, and the transaction ID (UTR)? "
                          "The bank and cyber cell need these to trace and freeze the money.")
Q_CREDENTIALS = ("credentials", "Did you share any OTP, PIN, CVV or password, or install an app they asked you to? This "
                                "changes who bears the loss under the RBI rules.")

QUESTIONS = {
    "upi_paid_scam": [Q_WHEN, Q_BANK_UPI, Q_AMOUNT, Q_RECEIVER],
    "upi_receive_trick": [Q_WHEN, Q_BANK_UPI, Q_AMOUNT, Q_RECEIVER],
    "otp_vishing": [Q_CREDENTIALS, Q_BANK_DEBIT, Q_WHEN, Q_AMOUNT],
    "remote_access": [("credentials", "Did you open any banking or UPI app, or enter an OTP or PIN, while the app was "
                                      "running? Have any debits happened since?"), Q_BANK_DEBIT, Q_WHEN],
    "sim_swap": [("when", "When did your phone network stop working, and have any debits or new alerts happened since?"),
                 Q_BANK_DEBIT, Q_AMOUNT],
    "card_fraud": [Q_BANK_DEBIT, Q_AMOUNT, ("credentials", "Did you share the card number, OTP or CVV with anyone, or was "
                                                           "the physical card with you at the time?")],
    "unauthorised_debit": [Q_BANK_DEBIT, Q_CREDENTIALS, Q_AMOUNT],
    "phishing_link": [("credentials", "Did you enter any banking details, card details or OTP on that page or app? Have any "
                                      "debits happened since?"), Q_BANK_DEBIT, Q_WHEN],
    "task_investment": [Q_AMOUNT, ("contacts", "Were you asked to pay more fees or tax to withdraw, and do you still have "
                                               "the chat and the account or UPI IDs you paid?"), Q_BANK_UPI],
    "loan_app": [("paid", "Did you pay any money to the app (how much), and are they threatening you or contacting your "
                          "family and contacts?"), ("contacts", "Have they sent messages or morphed photos to people in your "
                                                                "contacts, or threatened to?")],
}
DEFAULT_QUESTIONS = [("story", "Could you tell me step by step what happened: how you were contacted and what you did?"),
                     Q_AMOUNT, Q_BANK_UPI]
MAX_QUESTIONS = 2          # one short round of questions, not a form
MAX_ROUNDS = 2             # after two rounds of questions, stop asking and just help


def follow_up_questions(text, facts=None, assistant_turns=0):
    """The most useful 1-2 questions for THIS kind of fraud that the user has not answered yet, as markdown ("" = none).
    `text` is everything the user has said so far."""
    if assistant_turns >= MAX_ROUNDS:
        return ""
    said = _said(text, facts)
    todo = []
    for key, q in QUESTIONS.get(detect_scenario(text, facts), DEFAULT_QUESTIONS):
        # The case record (case_state.py) knows exactly which parts are still open: ask only those parts.
        partial = credentials_question(facts) if q == Q_CREDENTIALS[1] else bank_question(facts) if key == "bank" else None
        if partial is not None:
            if partial:
                todo.append(partial)
        elif not said.get(key):
            todo.append(q)
    todo = todo[:MAX_QUESTIONS]
    if not todo:
        return ""
    return "To give you precise advice, please tell me:\n" + "\n".join(f"- {q}" for q in todo)


# ------------------------------------------------------------------ complaint letters
SECTIONS = {
    "loan": "Sections 308 (extortion) and 351 (criminal intimidation) of the Bharatiya Nyaya Sanhita, 2023, and the "
            "relevant provisions of the Information Technology Act, 2000",
    "default": "Sections 318 (cheating) and 319 (cheating by personation) of the Bharatiya Nyaya Sanhita, 2023, and "
               "Sections 66C and 66D of the Information Technology Act, 2000",
}


def _police_letter(sections_key, what):
    sections = SECTIONS.get(sections_key, SECTIONS["default"])
    return f"""To,
The Station House Officer / Cyber Crime Cell,
[Police station name and city]

Date: [DD/MM/YYYY]

Subject: Complaint and request to register an FIR for online financial fraud

Respected Sir/Madam,

I, [Your full name], son/daughter/spouse of [Name], aged [age], resident of [Full address], mobile [Mobile number], email [Email], wish to report the following online fraud.

Details of the incident:
{what}
Date and time: [DD/MM/YYYY, time]
Amount lost: Rs [Amount]
Mode of payment: [UPI / debit card / credit card / net banking / other]
My bank and account/card number (last 4 digits): [Bank name, xxxx]
Transaction ID / UTR: [Transaction ID]
Fraudster's details (phone, UPI ID, account, link, app or profile): [Details]

Steps I have taken: [If done: reported on the National Cybercrime Helpline 1930 / cybercrime.gov.in, acknowledgement no. ___] [If done: informed my bank on DD/MM/YYYY, complaint no. ___]

I request you to register an FIR under {sections}, and any other applicable provision, to investigate the matter, and to take steps to trace the accused and freeze the fraudulent funds.

I declare that the information given above is true to the best of my knowledge.

Enclosures: ID proof, bank statement, screenshots and transaction details.

Yours sincerely,
[Signature]
[Your full name]
[Mobile number]"""


def _bank_letter_unauthorised(what):
    return f"""To,
The Branch Manager / Nodal Officer,
[Bank name], [Branch name and address]

Date: [DD/MM/YYYY]

Subject: Report of unauthorised electronic transaction and request to block, reverse and investigate

Respected Sir/Madam,

I, [Your full name], hold account/card no. [Account or card number, last 4 digits visible] with your bank, registered mobile [Mobile number].

I wish to report an unauthorised/fraudulent transaction on my account:
{what}
Date and time of transaction: [DD/MM/YYYY, time]
Amount: Rs [Amount]
Transaction ID / UTR / reference: [Transaction ID]
Date and time I first received your SMS/email alert: [DD/MM/YYYY, time]
Date and time I informed the bank by phone: [DD/MM/YYYY, time] (reference no. [Number, if any])

I request you to:
1. Immediately block my card/net banking/UPI to prevent further loss.
2. Mark the transaction as disputed and try to place a hold on the receiving account.
3. Credit the disputed amount to my account within 10 working days, as required by the RBI circular on limiting the liability of customers in unauthorised electronic banking transactions (2017).
4. Give me a written acknowledgement with a complaint number, and the result of your investigation within the time limit.

I have also reported this on 1930 / cybercrime.gov.in (acknowledgement no. [Number, if any]) and will file an FIR.

Yours sincerely,
[Signature]
[Your full name]
[Mobile number and email]"""


def _bank_letter_authorised(what):
    return f"""To,
The Branch Manager / Nodal Officer,
[Bank name], [Branch name and address]

Date: [DD/MM/YYYY]

Subject: Report of online fraud and request to alert the receiving bank and hold the funds

Respected Sir/Madam,

I, [Your full name], hold account no. [Account number, last 4 digits visible] with your bank, registered mobile [Mobile number].

I was cheated by a fraudster and made the following payment(s) because of the deception:
{what}
Date and time of payment: [DD/MM/YYYY, time]
Amount: Rs [Amount]
Mode: [UPI / NEFT / IMPS / other]
Transaction ID / UTR: [Transaction ID]
Receiver's account / UPI ID / name: [Details]

I request you to:
1. Treat this as a fraud complaint and immediately inform the receiving bank so that the funds can be put on hold or frozen.
2. Take all steps available to you to recover the money.
3. Give me a written acknowledgement with a complaint number.

I have also reported this on 1930 / cybercrime.gov.in (acknowledgement no. [Number, if any]) and will file an FIR.

Yours sincerely,
[Signature]
[Your full name]
[Mobile number and email]"""


def _what_happened(question, facts):
    """The incident in the first person, built ONLY from the facts the user confirmed (case_state.incident_statement).
    The user's messages are never pasted in: they contain questions ("am I eligible ...?") that do not belong in a
    formal letter. Anything not known stays a [placeholder]."""
    return incident_statement(facts) or "[Describe what happened, in order, with dates]"


REPORTED_LINE = "I have also reported this on 1930 / cybercrime.gov.in (acknowledgement no. [Number, if any]) and will file an FIR."
REPORTED_PLACEHOLDER = "[If done: I have also reported this on 1930 / cybercrime.gov.in, acknowledgement no. ___.]"
BANK_DISPUTE = ("As I did not authorise this transaction, I also request you to share how it was authenticated (date, "
                "time, device and location used) and the findings of your investigation.\n\n")


def _fill(letter, facts):
    """Never claim a step the user did not say they took; put in the amount and mode the user gave."""
    facts = facts or {}
    letter = letter.replace(REPORTED_LINE, REPORTED_PLACEHOLDER)
    if facts.get("amount"):
        letter = letter.replace("Amount: Rs [Amount]", f"Amount: {facts['amount']}") \
                       .replace("Amount lost: Rs [Amount]", f"Amount lost: {facts['amount']}")
    if facts.get("payment_mode"):
        letter = letter.replace("[UPI / debit card / credit card / net banking / other]", facts["payment_mode"]) \
                       .replace("[UPI / NEFT / IMPS / other]", facts["payment_mode"])
    return letter


# ------------------------------------------------------------------ what to show on THIS turn
# The full guide (explanation, steps, contacts, documents, notes, letters) is shown once, on the first message about the
# fraud. A follow-up gets only the part it asks for, so the chat does not repeat the same blocks every time.
ASKS_LETTER = re.compile(r"\b(?:draft|write|prepare|template|format)\b.{0,40}\b(?:complaint|letter|fir|notice|email)\b|"
                         r"\b(?:complaint letter|fir (?:format|draft|copy)|letter to (?:my|the) bank)\b", re.I)
ASKS_STEPS = re.compile(r"what (?:should|can|do|must) i do|what to do|what (?:now|next)|next steps?|\bsteps\b|"
                        r"how (?:do|can|should) i (?:get|recover|report|complain|file|proceed|escalate)|my options|"
                        r"how to (?:get|recover|report|complain|file|escalate)", re.I)
ASKS_CONTACT = re.compile(r"who (?:should|do|can|must) i (?:contact|call|approach|complain)|helpline|which number|"
                          r"where (?:do|should|can) i (?:complain|report|go)|ombudsman|\bcontact\b|phone number", re.I)
ASKS_DOCS = re.compile(r"\bdocuments?\b|\bproofs?\b|\bevidence\b|what (?:do|should) i keep|papers", re.I)
_EMPTY_PARTS = {"explanation": "", "steps": [], "contacts": [], "documents": [], "documents_tip": "", "key_info": [],
                "templates": []}


def guide_for_turn(guide, latest, first_turn, scenario_changed=False):
    """The part of the guide this turn needs (None = no guide block at all)."""
    if not guide:
        return None
    if first_turn or scenario_changed:
        return guide
    keep = set()
    if ASKS_LETTER.search(latest or ""):
        keep.add("templates")
    if ASKS_STEPS.search(latest or ""):
        keep.update(("steps", "contacts"))
    if ASKS_CONTACT.search(latest or ""):
        keep.add("contacts")
    if ASKS_DOCS.search(latest or ""):
        keep.update(("documents", "documents_tip"))
    if not keep:
        return None
    out = dict(guide, **_EMPTY_PARTS)        # same shape, empty sections are not shown by the chat page
    for k in keep:
        out[k] = guide[k]
    return out


# ------------------------------------------------------------------ main entry
def build_guide(question, facts=None, llm_steps=None, latest=""):
    """The practical guide for this question, or None when the question is not about fraud.
    question  everything the user has said (all turns); latest  the newest message (to see if a letter was asked for)"""
    if not _in_scope(question, facts):
        return None
    cat = (facts or {}).get("category")
    name = detect_scenario(question, facts)
    # The agent's category is a hint when the words alone do not identify the kind of fraud.
    if name is None and cat == "loan_fraud":
        name = "loan_app"
    elif name is None and cat == "upi_fraud":
        name = "upi_paid_scam"
    s = SCENARIOS.get(name, GENERIC)

    what = _what_happened(question, facts)
    info = list(s["info"])
    if (facts or {}).get("shared_credentials") == "yes" and NEGLIGENCE not in info and s["bank_letter"] == "unauthorised":
        info.insert(0, NEGLIGENCE)
    if (facts or {}).get("shared_credentials") == "no" and NEGLIGENCE in info:
        info.remove(NEGLIGENCE)      # the user said they did not share anything

    templates = [{"title": "Complaint to the police / cyber cell (for an FIR)",
                  "text": _fill(_police_letter(s.get("sections"), what), facts)}]
    bank = None
    if s["bank_letter"] == "unauthorised":
        letter = _bank_letter_unauthorised(what)
        if (facts or {}).get("bank_response") and (facts or {}).get("authorised") == "no":
            letter = letter.replace(REPORTED_LINE, BANK_DISPUTE + REPORTED_LINE)
        bank = {"title": "Letter to your bank (report an unauthorised transaction)", "text": _fill(letter, facts)}
    elif s["bank_letter"] == "authorised":
        bank = {"title": "Letter to your bank (report the fraud and ask it to hold the money)",
                "text": _fill(_bank_letter_authorised(what), facts)}
    if bank:
        # "Draft a complaint to my bank" -> the bank letter comes first
        asked_bank = re.search(r"\bbank\b", latest or "", re.I) and re.search(r"complaint|letter|draft|write", latest or "", re.I)
        if asked_bank:
            templates.insert(0, bank)
        else:
            templates.append(bank)

    return {
        "category": s["category"],
        "scenario": name or "other",
        "title": s["title"],
        "explanation": s["explain"],
        "steps": _merge_steps(_adapt_steps(s["steps"], facts, s["bank_letter"]), llm_steps),
        "contacts": s["contacts"],
        "documents": s["docs"],
        "documents_tip": DOC_TIPS,
        "key_info": info,
        "templates": templates,
    }
