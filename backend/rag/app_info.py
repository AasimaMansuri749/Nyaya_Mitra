"""What the Ask Nyaya chatbot knows about THE WEB APPLICATION itself, and how it answers when a question is not a
fraud case it can look up in the legal documents.

Why this exists: the fraud agent (rag/agent.py) only knows banking, UPI and loan fraud. Asked "which topics do you
work on?" or "what is this website?" it used to treat the question as off-topic and reply with one fixed sentence.
Here we answer such questions directly, from facts about the app that are written down once, below. Nothing in this
file calls the AI model, so these replies are instant, always correct, and work even when Ollama is not running.

    from rag.app_info import detect_app_intent, app_reply, out_of_scope_reply, no_answer_reply

    intent = detect_app_intent("on which topics does this AI work?")      # -> "topics"
    result = app_reply(intent)                                            # same shape as the agent's result

The three kinds of reply (all have the same shape as rag.answer.answer_question()):
    app_reply(intent)              mode "app_info"  - questions about the chatbot / website (topics, pages, how to use ...)
    out_of_scope_reply(question)   mode "no_answer" - not about financial fraud: say what it IS, point to the right place
    no_answer_reply(...)           mode "no_answer" - about fraud, but the documents have nothing: say so honestly + next steps
Each can carry "suggestions" (questions the user can click) and "links" (pages of the website to open).

Keep the facts below in sync with the website (src/App.jsx routes, src/pages/*, src/mock/helplineData.js).
"""
import re

# Shared by rag/answer.py and rag/agent.py (they import these two names from here).
HELPLINE = {"number": "1930", "portal": "cybercrime.gov.in",
            "text": "If money was lost, call 1930 immediately and report at cybercrime.gov.in."}
DISCLAIMER = "This is general legal information from our document library, not legal advice."

# ------------------------------------------------------------------ links to pages of the website
LINK_ASK = {"label": "Ask Nyaya Mitra", "to": "/ask"}
LINK_LIBRARY = {"label": "Legal Library", "to": "/library"}
LINK_HELPLINES = {"label": "Helplines", "to": "/helplines"}
LINK_LAWYERS = {"label": "Find a lawyer", "to": "/lawyers"}
LINK_ABOUT = {"label": "About Nyaya Mitra", "to": "/about"}

# ------------------------------------------------------------------ the facts, written once
SCOPE_LINES = [
    "**UPI fraud**: money sent to a scammer, fake QR codes or collect requests, prize, refund and fake buyer scams",
    "**Banking and card fraud**: OTP, PIN or KYC calls, unauthorised debits, card misuse, SIM swap, phishing links, "
    "screen-sharing apps",
    "**Loan-app fraud**: upfront fees, threats, morphed photos, harassment by recovery agents",
    # "**Work-from-home task and investment scams**: fake tasks, trading or crypto schemes, fees to release your money",
    "**Your rights and the law**: RBI rules on who bears the loss, the sections of BNS 2023 and the IT Act 2000 that "
    "apply, and how to complain or file an FIR",
]

PAGES = [
    "**Ask Nyaya Mitra** (this chat): describe what happened and get your rights, immediate steps, who to contact, "
    "documents to keep and ready-to-send complaint letters",
    "**Legal Library**: the main laws and their sections, how common scams work and their red flags, a step-by-step "
    "reporting guide with an evidence checklist, and further reading",
    "**Helplines**: official numbers and portals (1930, cybercrime.gov.in, RBI Ombudsman, Sanchar Saathi, 112 and "
    "more), with filters by type of problem",
    "**Lawyers**: cyber-crime lawyers near your city, with ratings, experience and a link to each lawyer's profile",
    "**About**: the purpose of the project, how it works and the legal disclaimer",
]

SOURCES = ("Indian statutes (BNS 2023, BNSS 2023, BSA 2023, the IT Act 2000), RBI circulars and rules, court "
           "judgments on banking fraud, and official reporting procedures")

SIGNIN_NOTE = ("Sign-in note: the chat, Legal Library, Helplines and Lawyers pages are for registered users. "
                 "Home and About are open to everyone.")


# ------------------------------------------------------------------ intent detection
# Matched against the lower-cased message. First match wins, so the most specific intents come first.
INTENTS = [
    ("thanks", r"^\W*(?:thanks?(?: you)?|thank u|thx|shukriya|dhanyavaad?|bye|goodbye|see you)\b[\w\s!.,]{0,30}$"),
    ("greeting", r"^\W*(?:hi+|hello+|hey+|hii+|namaste|namaskar|hola|good (?:morning|afternoon|evening)|"
                 r"hi there|hello there)(?:\s+(?:there|nyaya mitra|nyay mitra|bot|ai|friend|sir|madam|team))?\W*$"),
    ("limits", r"\bcan (?:you|u)\b.*\b(?:get|bring|give|send)\b.*\bmoney\b.*\bback\b|\bcan (?:you|u) (?:recover|refund|freeze)\b|"
               r"\bcan (?:you|u|this)\b.*\b(?:file|register|lodge|submit|recover|get back|refund|freeze|call|contact|"
               r"represent|read|open|check|analy[sz]e|scan)\b.*\b(?:fir|complaint|case|money|bank|police|file|pdf|"
               r"screenshot|image|attachment|document|account|for me|my)\b|"
               r"\b(?:what|which)\b.*\b(?:can.?t|cannot|can not|unable|not able)\b.*\b(?:do|help|answer)\b|"
               r"\b(?:your|ur|the)\s+limit(?:s|ation)?s?\b|\bwhat (?:you|u) (?:can.?t|cannot|don.?t) do\b"),
    ("lawyer", r"\b(?:find|get|need|want|suggest|recommend|connect|hire|show|search|nearby|near me|local|best)\b.*"
               r"\b(?:lawyers?|advocates?|attorneys?)\b|\b(?:lawyers?|advocates?)\b.*\b(?:near|nearby|in my (?:city|area)|"
               r"finder|list)\b|\blawyer finder\b"),
    ("language", r"\b(?:hindi|hinglish|gujarati|marathi|tamil|telugu|bengali|punjabi|urdu|kannada|malayalam|language)\b"
                 r".*\b(?:speak|support|understand|answer|reply|ask|write|available|work|can)\b|"
                 r"\b(?:speak|support|understand|answer|reply|ask|write|available)\b.*\b(?:hindi|hinglish|gujarati|marathi|"
                 r"tamil|telugu|bengali|punjabi|language)\b|\bwhich languages?\b|\bin hindi\b"),
    ("how_to", r"\bhow\s+(?:do|can|should|to|does|will|would)\b.*\b(?:use|work|works|start|begin|operate|get started|"
               r"navigate)\b|\bhow (?:it|this|nyaya mitra|the app|the website|the site|the chat|the chatbot) works?\b|"
               r"\b(?:user guide|get started|getting started|guide me|walk me through|tutorial|instructions)\b|"
               r"\bhow to (?:use|ask|talk)\b|\bhow does (?:this|it|the ai|the chat|nyaya mitra) (?:work|function)\b"),
    ("trust", r"\b(?:is|are)\s+(?:it|this|nyaya mitra|the app|the website|the site|the service|the ai|the chat)\b.*"
              r"\b(?:free|safe|secure|private|confidential|reliable|accurate|correct|legit|genuine|trustworth|official|"
              r"government|valid|paid)\w*\b|\b(?:free of cost|any (?:charge|fee|cost)|how much (?:does|do) (?:it|this) cost|"
              r"is there a (?:charge|fee|cost)|subscription|pricing)\b|\b(?:privacy|my data|data (?:safe|stored|saved|"
              r"shared)|store my|save my|confidential|secure)\b|\b(?:replace|substitute|instead of) (?:a )?lawyer\b|"
              r"\b(?:legal advice|valid in court|hold in court|reliable|trust(?:worthy)?|hallucinat\w*|make mistakes?|"
              r"how accurate|where (?:do|does) (?:you|it|this).*(?:get|take|find)|what (?:sources?|data|documents?|laws?) "
              r"(?:do|does|are|is)|based on what)\b"),
    ("about_app", r"\bwhat\s+(?:is|are|'?s)\s+(?:this|that|the)?\s*(?:nyaya|nyay|nyaya mitra|nyay mitra)\b|"
                  r"\bwhat\s+(?:is|'?s)\s+(?:this|the)\s+(?:web\s?site|web\s?app\w*|website|site|app\w*|application|portal|"
                  r"platform|project|service|tool|page|software|thing)\b|"
                  r"\b(?:about|explain|describe|tell me (?:more )?about|information (?:about|on)|details (?:about|of))\s+"
                  r"(?:this|the|your|nyaya|nyay)\s*(?:web\s?site|web\s?app\w*|website|site|app\w*|application|portal|platform|"
                  r"project|service|tool|mitra|nyaya mitra|nyay mitra)\b|"
                  r"\b(?:purpose|aim|goal|objective|mission)\s+of\s+(?:this|the)\b|\bwhy\s+(?:was|is)\s+(?:this|nyaya)"),
    ("features", r"\b(?:features?|pages?|sections?|menus?|tabs?|modules?|options?)\b.*\b(?:website|web\s?site|site|app|"
                 r"application|portal|have|has|available|offer|include|there|here)\b|"
                 r"\bwhat\s+(?:else\s+)?(?:is|are)\s+(?:there\s+)?(?:on|in|available)\s+(?:this|the)\s+(?:web\s?site|website|"
                 r"site|app|application|portal)\b|\bwhat (?:does|do) (?:this|the) (?:web\s?site|website|site|app|"
                 r"application|portal)\s+(?:have|offer|provide|contain|include|do)\b|"
                 r"\b(?:legal library|helplines? page|lawyers? page|library page|action plan)\b.*\b(?:what|where|how|show|"
                 r"is|about)\b|\bwhat(?:'s| is) in the (?:legal )?library\b"),
    ("who", r"\bwho\s+(?:are|r)\s+(?:you|u)\b|\bwhat\s+(?:are|r)\s+(?:you|u)\W*$|\bwhat(?:'s| is) your name\b|"
            r"\bintroduce yourself\b|\btell me about yourself\b|\bwho (?:made|built|created|developed|designed) (?:you|this)\b|"
            r"\bare (?:you|u) (?:a )?(?:human|real person|bot|robot|ai|chatgpt|gpt)\b|\bwhat (?:is|'?s) your (?:job|role|work)\b"),
    ("topics", r"\b(?:which|what|on what|about what|in what|for what)\s+(?:all\s+)?(?:kinds?\s+of\s+|types?\s+of\s+|sort\s+of\s+)?"
               r"(?:topics?|subjects?|areas?|domains?|fields?|things|categories|issues|problems|cases|questions|queries)\b|"
               r"\bwhat\s+(?:can|do|could|does|all can)\s+(?:you|u|this (?:ai|bot|chat\s?bot|assistant|chat)|nyaya mitra|it)\s+"
               r"(?:do|help|answer|cover|handle|know|work|assist|support|solve)|"
               r"\bwhat\s+(?:can|should|could|may)\s+i\s+(?:ask|use (?:this|it) for|do here|talk about)\b|"
               r"\bhow\s+(?:can|could|do|will)\s+(?:you|u|this (?:ai|bot|chat\s?bot|assistant|chat))\s+help\b|"
               r"\b(?:your|ur|the)\s+(?:scope|capabilit\w+|purpose|functions?|speciali[sz]ation|expertise|specialit\w+)\b|"
               r"\btopics?\b.*\b(?:work|cover|answer|handle|support|help|expert|know|limit|available)\w*\b|"
               r"\b(?:work|cover|answer|handle|support|expert|know)\w*\b.*\btopics?\b|^\W*help\W*$|"
               r"\bwhat (?:is|are) (?:you|this (?:ai|bot|chat\s?bot|assistant)) (?:for|good at|used for|meant for)\b|"
               r"\bwhat\s+(?:do|does)\s+(?:you|this (?:ai|bot|chat\s?bot|assistant))\s+(?:do|know|cover)\b"),
]
INTENTS = [(name, re.compile(pattern, re.I)) for name, pattern in INTENTS]

# A message that describes something that happened to the user ("I shared my OTP...") is a fraud case, not a question
# about the app, so the agent handles it. (Short thanks / greetings / limits / lawyer questions are exempt.)
INCIDENT = re.compile(r"\b(?:i|we)\s+(?:have\s+|had\s+|just\s+|already\s+|also\s+)?(?:lost|shared|gave|given|sent|transferred|"
                      r"paid|clicked|installed|received|got|was|were|deposited|invested|downloaded|entered|scanned|fell|"
                      r"told|called|reported|noticed)\b|\bsomeone\b|\bthey (?:took|called|asked|said|sent)\b|"
                      r"\b(?:was|were) (?:debited|deducted|cheated|scammed|duped|hacked|blackmailed)\b", re.I)
NO_INCIDENT_CHECK = {"thanks", "greeting", "limits", "lawyer"}
MAX_LEN = 220      # a long message is a story about a problem, never a question about the app


def detect_app_intent(message):
    """Which question about the app this is ("topics", "how_to", ...), or None when it is for the fraud agent."""
    text = re.sub(r"\s+", " ", (message or "").lower()).strip()
    if not text or len(text) > MAX_LEN:
        return None
    for name, pattern in INTENTS:
        if pattern.search(text):
            if name not in NO_INCIDENT_CHECK and INCIDENT.search(text):
                return None
            return name
    return None


# ------------------------------------------------------------------ building a reply
def _bullets(items):
    return "\n".join(f"- {i}" for i in items)


def _result(mode, answer, suggestions=None, links=None, follow_up="", warnings=None, facts=None):
    """The same shape as rag.answer._base(), plus suggestions and links, so every layer above can treat it alike."""
    return {"mode": mode, "answerable": mode == "app_info", "answer": answer, "steps": [], "citations": [],
            "helpline": HELPLINE, "disclaimer": DISCLAIMER, "query_used": "", "warnings": warnings or [],
            "sources": [], "follow_up_question": follow_up, "trace": [], "guide": None,
            "suggestions": suggestions or [], "links": links or [], "facts": facts or {}}


CHIP_TOPICS = "What topics can you help with?"
CHIP_HOW = "How does this website work?"
CHIP_OTP = "I shared an OTP with someone claiming to be from my bank. What should I do?"
CHIP_LOAN = "A loan app is threatening me and asking for fees. What are my rights?"
CHIP_UPI = "I sent money by UPI to a scammer. Can I get it back?"
CHIP_TRUST = "Is this legal advice? Can I trust the answers?"

REPLIES = {
    "greeting": dict(
        answer=("Hello! I'm **Nyaya Mitra**, an AI guide for online financial fraud in India.\n\n"
                "Tell me what happened in your own words (for example, how you were contacted, how much was lost and how "
                "you paid) and I will explain your rights and what to do next. Or ask me what I can help with."),
        suggestions=[CHIP_TOPICS, CHIP_UPI, CHIP_HOW], links=[]),
    "thanks": dict(
        answer=("You're welcome. If something new happens, or you want help with another case, just describe it here.\n\n"
                "Stay safe: a real bank, police officer or government office will never ask for your OTP, UPI PIN or CVV, "
                "or ask you to install a screen-sharing app."),
        suggestions=[], links=[LINK_HELPLINES]),
    "topics": dict(
        answer=("I'm **Nyaya Mitra**, an AI guide for people in India who face **online financial fraud**. "
                "You can ask me about:\n\n" + _bullets(SCOPE_LINES) + "\n\n"
                "For a fraud case I explain, in plain words, what happened to you, the steps to take first, who to contact, "
                "which documents to keep, and I give you complaint letters you can copy.\n\n"
                "I can't help with other subjects such as general knowledge, taxes, property, family or other legal "
                "matters. For those, a lawyer or your District Legal Services Authority is the right place.\n\n"
                "You can also ask me about this website, for example its pages or how to use it."),
        suggestions=[CHIP_OTP, CHIP_LOAN, CHIP_HOW], links=[LINK_LIBRARY, LINK_HELPLINES]),
    "who": dict(
        answer=("I'm **Nyaya Mitra** (न्याय मित्र), an AI legal guide built to help victims of online financial fraud in "
                "India understand their rights and act quickly.\n\n"
                "I am a program, not a person or a lawyer. I read from a library of " + SOURCES + ", and I only say what "
                "those documents support. Everything I tell you is legal information, not legal advice.\n\n"
                "Ask me what I can help with, or describe your problem to start."),
        suggestions=[CHIP_TOPICS, CHIP_HOW, CHIP_TRUST], links=[LINK_ABOUT]),
    "about_app": dict(
        answer=("**Nyaya Mitra** (न्याय मित्र) is a web application that helps people in India who have been cheated "
                "online, through UPI, banking, card or loan-app fraud. It turns complicated law into plain language and a "
                "clear plan: what to do in the first hours, who to call, what to keep as proof and how to complain.\n\n"
                "The website has these parts:\n\n" + _bullets(PAGES) + "\n\n" + SIGNIN_NOTE + "\n\n"
                "It gives legal information to guide you. It is not a replacement for a lawyer."),
        suggestions=[CHIP_TOPICS, CHIP_HOW, CHIP_TRUST], links=[LINK_LIBRARY, LINK_HELPLINES, LINK_LAWYERS, LINK_ABOUT]),
    "features": dict(
        answer=("Here is what you can do on this website:\n\n" + _bullets(PAGES) + "\n\n" + SIGNIN_NOTE + "\n\n"
                "In this chat you can also use the microphone to speak your question, copy or listen to a reply, "
                "regenerate an answer, and start a new chat from the top bar."),
        suggestions=[CHIP_TOPICS, CHIP_HOW], links=[LINK_LIBRARY, LINK_HELPLINES, LINK_LAWYERS, LINK_ABOUT]),
    "how_to": dict(
        answer=("It takes three steps:\n\n"
                "1. **Describe what happened** in your own words, in English, Hindi or Hinglish: how you were contacted, "
                "when, how much money and how you paid. Do not type OTPs, PINs, passwords or full card numbers.\n"
                "2. **I read your situation**, search my legal library, and reply with your rights, the immediate steps, "
                "who to contact, the documents to keep and complaint letters you can copy.\n"
                "3. **Answer my follow-up question** if I ask one (for example how soon you told your bank), because it "
                "can change the advice.\n\n"
                "If money has already been lost, call **1930** first and report on cybercrime.gov.in. Do not wait for "
                "an answer here. For laws, scam types and helpline numbers you can browse the Legal Library and Helplines "
                "pages at any time."),
        suggestions=[CHIP_OTP, CHIP_UPI, CHIP_TOPICS], links=[LINK_LIBRARY, LINK_HELPLINES]),
    "trust": dict(
        answer=("**Cost:** Nyaya Mitra is a free legal awareness project. Official reporting channels such as 1930 and "
                "cybercrime.gov.in are free too, and nobody can promise to recover your money for a fee.\n\n"
                "**Where answers come from:** " + SOURCES + ". I only state what these documents support, and a "
                "second check removes any claim that its source does not back up. Under every answer I list the legal "
                "provisions it is based on.\n\n"
                "**Limits:** this is general legal information, not legal advice, and an AI can still make mistakes. "
                "For a court case or a formal legal opinion, please consult a lawyer.\n\n"
                "**Your privacy:** you never need to type your OTP, PIN, password or full card number. Please do not "
                "share them here or with anyone else."),
        suggestions=[CHIP_TOPICS, CHIP_HOW], links=[LINK_LAWYERS, LINK_ABOUT]),
    "language": dict(
        answer=("You can write to me in **English, Hindi or Hinglish** (Hindi typed in English letters). I understand "
                "all three, but my replies are written in simple English at the moment, so that the legal terms stay "
                "exact.\n\n"
                "You can also use the microphone button to speak your question."),
        suggestions=[CHIP_TOPICS, CHIP_HOW], links=[]),
    "limits": dict(
        answer=("Here is what I can and cannot do.\n\n"
                "**I can:** explain your rights, tell you the steps to take in order, list who to contact and what "
                "documents to keep, and write complaint letters for the police and your bank that you only need to "
                "fill in and send.\n\n"
                "**I cannot:** file a complaint or FIR for you, contact your bank or the police, freeze or recover money, "
                "predict what a court will decide, or give legal advice for your exact case. I also cannot read "
                "attached screenshots or PDFs yet, so please type the important details.\n\n"
                "To freeze money quickly, call **1930** right away; that is the fastest route. For your case in court, "
                "use a lawyer."),
        suggestions=[CHIP_UPI, CHIP_TOPICS], links=[LINK_HELPLINES, LINK_LAWYERS]),
    "lawyer": dict(
        answer=("The **Lawyers** page can show you cyber-crime lawyers in your city. Allow the browser to share your "
                "location and it lists lawyers nearby, with their rating, experience and practice areas. Each card links "
                "to the lawyer's profile, where the contact details are.\n\n"
                "I can't recommend one lawyer over another, so check the profiles and ask about fees before you decide. "
                "If you cannot afford a lawyer, your District Legal Services Authority can arrange free legal aid for "
                "eligible people."),
        suggestions=[CHIP_TOPICS], links=[LINK_LAWYERS, LINK_HELPLINES]),
}


def app_reply(intent):
    """The finished reply for a question about the app (see detect_app_intent). Never needs the AI model."""
    r = REPLIES[intent]
    return _result("app_info", r["answer"], suggestions=list(r["suggestions"]), links=list(r["links"]))


# ------------------------------------------------------------------ questions that are not about fraud
# (pattern, what the question is about, what to do instead). First match wins. Phone numbers are the ones on the
# Helplines page (src/mock/helplineData.js).
OUT_OF_SCOPE_KINDS = [
    ("self_harm", r"suicid|kill myself|end my life|want to die|self.?harm|hurt myself|no reason to live",
     "I'm sorry you are going through something this hard, and I'm glad you wrote.",
     "You do not have to face it alone. **Tele-MANAS (14416)** offers free counselling 24x7, and if you are in "
     "immediate danger please call **112**."),
    ("danger", r"\bkill(?:ed|ing)? (?:me|him|her|them|us|my)\b|murder|attack(?:ed|ing) (?:me|him|her|us)|assault|"
               r"beat(?:ing|en)? (?:me|him|her|up)|kidnap|\brape|\bweapon|threat(?:en\w*)? to (?:kill|harm)|"
               r"life threat|in danger|violence",
     "This sounds like a threat to someone's safety, which is more serious than I can help with in this chat.",
     "If you or someone else is in immediate danger, call **112** now (24x7). You can also go to the nearest police "
     "station."),
    ("women", r"stalk|eve.?teas|molest|dowry|domestic violence|harass(?:ed|ment)? (?:at|by|in)|husband (?:beat|hit)|"
              r"sexual|modesty|ex.?(?:boyfriend|husband)",
     "This is a women's-safety matter, and I'm only built for online financial fraud.",
     "The **Women Helpline (181)** and the police Women Helpline (**1091**) can help, and in danger call **112**. "
     "Online harassment or blackmail can also be reported on cybercrime.gov.in."),
    ("child", r"\bchild(?:ren)?\b|\bminor\b|\bkids?\b|\bunderage\b",
     "A matter about a child is outside what I can handle here.",
     "**CHILDLINE (1098)** is free and open 24x7. Child sexual abuse material can be reported on cybercrime.gov.in."),
    ("consumer", r"online (?:shopping|order)|product|delivery|not delivered|refund|warranty|seller|e-?commerce|amazon|flipkart|"
                 r"consumer",
     "A shopping or consumer complaint is outside what I'm built for (I cover banking, UPI and loan fraud).",
     "The **National Consumer Helpline (1915)** and consumerhelpline.gov.in handle online shopping fraud, fake "
     "products, non-delivery and refund refusals."),
    ("other_law", r"property|land|plot|tenant|landlord|rent|divorce|custody|maintenance|alimony|marriage|\bmy will\b|\bwill deed|inherit|"
                  r"succession|income tax|\btax\b|\bgst\b|itr|court case|bail|arrest|lawsuit|sue\b|employer|salary|"
                  r"labou?r|cheque|check bounce|accident|insurance|\brti\b|passport|visa|contract|notice|legal",
     "That is a legal matter outside online financial fraud, which is the only area I can answer reliably.",
     "A lawyer can advise on your exact situation. The **Lawyers** page lists advocates near you, and your District Legal "
     "Services Authority can arrange free legal aid for eligible people."),
]
OUT_OF_SCOPE_KINDS = [(k, re.compile(p, re.I), opener, advice) for k, p, opener, advice in OUT_OF_SCOPE_KINDS]


def matches_other_topic(text):
    """True when the text clearly belongs to another subject (landlord, divorce, tax, a child, a threat to life ...)."""
    return any(pattern.search((text or "").lower()) for _, pattern, _, _ in OUT_OF_SCOPE_KINDS)


def out_of_scope_reply(question, facts=None):
    """A helpful 'not my area' reply: names what the question looks like, points to where it can be answered, then
    says what I do cover with example questions. Replaces the old single fixed sentence."""
    text = (question or "").lower()
    opener = advice = None
    kind = "general"
    for k, pattern, o, a in OUT_OF_SCOPE_KINDS:
        if pattern.search(text):
            kind, opener, advice = k, o, a
            break
    if opener is None:
        opener = ("That question is outside what I can answer reliably. I'm built only for **online financial fraud "
                  "in India**, and I would rather say so than guess.")
    parts = [opener]
    if advice:
        parts.append(advice)
    if kind in ("self_harm", "danger"):          # a person in distress needs the help, not a feature list
        return _result("no_answer", "\n\n".join(parts), links=[LINK_HELPLINES], facts=facts)
    parts.append("Here is what I can help with:\n\n" + _bullets(SCOPE_LINES[:4]))
    parts.append("Describe what happened, or pick one of the questions below.")
    links = [LINK_LAWYERS] if kind == "other_law" else []
    links += [LINK_HELPLINES, LINK_LIBRARY] if kind != "other_law" else [LINK_HELPLINES]
    return _result("no_answer", "\n\n".join(parts), suggestions=[CHIP_TOPICS, CHIP_OTP, CHIP_LOAN],
                   links=links, facts=facts)


# ------------------------------------------------------------------ about fraud, but nothing found in the documents
def no_answer_reply(situation="", money_lost="unknown", facts=None, result=None):
    """An honest 'I could not find this' reply that uses what we understood and says what to do next.
    Fills `result` (a dict from the agent) if given, else returns a new result."""
    parts = []
    if situation:
        parts.append(f"I understood your situation as: {situation.strip().rstrip('.')}.")
    parts.append("My legal library does not have a source that speaks directly to this, so I will not guess about "
                 "your rights. A wrong legal answer can do more harm than none.")
    next_steps = []
    if money_lost != "no":
        next_steps.append(HELPLINE["text"] + " Do this first; it does not depend on the legal details.")
    next_steps.append("Tell me more: how you were contacted, what exactly happened, the date, the amount and how it was "
                      "paid. A clearer description often lets me find the right rule.")
    next_steps.append("For advice on your exact case, a lawyer or your District Legal Services Authority can help.")
    parts.append("What you can do now:\n\n" + _bullets(next_steps))
    follow = "Can you tell me step by step what happened, how you paid and when?"
    out = _result("no_answer", "\n\n".join(parts), follow_up=follow, links=[LINK_LAWYERS, LINK_HELPLINES], facts=facts)
    if result is not None:
        for key in ("answer", "follow_up_question", "links", "suggestions"):
            result[key] = out[key]
        result.update(mode="no_answer", answerable=False, steps=[])
        return result
    return out
