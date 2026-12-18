"""The facts of ONE ongoing case, rebuilt from everything the user has said (no database needed).

The page sends the whole chat with every question, so on each turn we re-read all user messages in order and pull
out the facts the user stated explicitly. A newer message overrides an older one. These explicit facts are then
merged over the model's own reading (UNDERSTAND step): what the user clearly said always wins over what a small
model guessed.

    facts = extract_facts(["Someone took Rs 15,000 by UPI without my permission", "I did not share any OTP or PIN"])
    facts = merge_facts(model_facts, facts, user_text)

Every fact is "unknown" / "" until the user states it. Nothing is ever assumed.
"""
import re

NEG = r"(?:did not|didn.?t|never|have not|haven.?t|not|no one|nobody)"

# What someone ELSE said (the bank, the caller) is not a statement by the user about what they did.
BANK_CLAIM = re.compile(r"(?:the |my )?bank(?:'s)? (?:staff |officials? |manager )?(?:says|said|claims|claimed|told me|"
                        r"informed me|replied|has said|is saying|is claiming|insists)(?: that)?\s+([^.!?\n]+)", re.I)

# Each credential is recorded on its own: "I did not share any OTP or PIN" says nothing about the CVV, a password or an
# app, so those stay "unknown" (never read silence as "no").
CRED_ITEMS = [("otp", r"\botp\b"), ("pin", r"\bpin\b"), ("cvv", r"\bcvv\b"), ("password", r"password|passcode")]
CRED_LABEL = {"otp": "OTP", "pin": "PIN", "cvv": "CVV", "password": "password"}
_ANY_CRED = r"credentials|anything|any details|any (?:bank|banking) details"
_CRED = r"(?:otp|(?:upi |atm |card )?pin|cvv|password|passcode|card details|card number)"
_CRED_LIST = _CRED + r"(?:\s*(?:,|or|and|/|nor)\s*(?:\w+\s+){0,2}?" + _CRED + r")*"
_SHARE_VERB = r"(?:share|shared|give|gave|tell|told|disclose|disclosed|reveal|revealed|enter|entered|type|typed)"
SHARE_NO = re.compile(NEG + r"\s+(?:\w+\s+){0,3}?" + _SHARE_VERB + r"\s+(?:\w+\s+){0,3}?(?:" + _CRED_LIST + "|"
                      + _ANY_CRED + ")", re.I)
SHARE_YES = re.compile(r"\bi\s+(?:\w+\s+){0,2}?(?:shared|gave|told|disclosed|revealed|read out|entered|typed)\s+"
                       r"(?:\w+\s+){0,3}?" + _CRED_LIST, re.I)

AUTH_NO = re.compile(r"without my (?:permission|consent|knowledge|approval|authori[sz]ation)|unauthori[sz]ed|"
                     + NEG + r"\s+(?:make|made|do|did|authori[sz]e|approve|initiate|carry out|perform)\s+"
                     r"(?:this|that|the|it|any)\b|not (?:done|made|authori[sz]ed|initiated|approved) by me|"
                     r"without any (?:action|input|involvement) (?:from|by|on the part of) me", re.I)
AUTH_YES = re.compile(r"\bi\s+(?:\w+\s+){0,2}?(?:paid|sent|transferred|approved|scanned|made (?:the|a) payment)\b", re.I)

NO_COLLECT = re.compile(NEG + r"\s+(?:\w+\s+){0,3}?(?:collect request|payment request|qr code)", re.I)
NO_ACTION = re.compile(r"without any (?:action|input|involvement) (?:from|by|on the part of) me", re.I)

REMOTE_NO = re.compile(NEG + r"\s+(?:\w+\s+){0,2}?(?:install|installed|download|downloaded)\s+(?:any|an|a)?\s*"
                       r"(?:app|application|anydesk|teamviewer|software)", re.I)
REMOTE_YES = re.compile(r"\bi\s+(?:\w+\s+){0,2}?(?:installed|downloaded)\b.{0,30}(?:app|anydesk|teamviewer|apk)|"
                        r"screen.?shar", re.I)

TOLD_NOT_YET = re.compile(r"(?:not|haven.?t|have not|didn.?t|did not)\s+(?:yet\s+)?(?:told|informed|reported|contacted|"
                          r"called|complained)(?:\s+\w+){0,3}?\s+(?:to\s+)?(?:my\s+|the\s+)?bank|not yet (?:told|informed|"
                          r"reported)", re.I)
TOLD = re.compile(r"(?:reported|told|informed|called|complained|contacted|notified|blocked)(?:\s+\w+){0,4}?\s+(?:to\s+)?"
                  r"(?:my\s+|the\s+)?bank|bank (?:was|has been) (?:informed|told|notified)", re.I)
WITHIN = re.compile(r"within\s+(?:about\s+|around\s+)?(\d+|an?|one|two|three|four|five|six|seven|few)\s*"
                    r"(minutes?|mins?|hours?|hrs?|(?:working\s+)?days?)|(same day|immediately|right away|at once|"
                    r"straight away|today|the next day|next day)|(\d+)\s+((?:working\s+)?days?)\s+(?:later|after)", re.I)

AMOUNT = re.compile(r"(?:₹|rs\.?|inr)\s?(\d[\d,]*(?:\.\d+)?)(\s*(?:lakh|lakhs|crore))?", re.I)
MONEY_GONE = re.compile(r"debited|deducted|transferred|taken|withdrawn|lost|stolen|sent|paid|gone|missing", re.I)
MODE = [("UPI", r"\bupi\b|gpay|google pay|phonepe|paytm|bhim"), ("debit card", r"debit card|\batm\b"),
        ("credit card", r"credit card"), ("net banking", r"net ?banking|internet banking"),
        ("IMPS/NEFT", r"\bimps\b|\bneft\b|\brtgs\b")]
WHEN = re.compile(r"(?:about |around |nearly )?(?:\d+|an?|one|two|few)\s+(?:minutes?|hours?|days?|weeks?)\s+"
                  r"(?:ago|later|back|after)|\btoday\b|\byesterday\b|last night|this (?:morning|evening|afternoon)", re.I)

NUM_WORD = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "few": 2}

DRAFT = re.compile(r"\b(?:draft|write|prepare|make|create|generate|give me)\b.{0,40}\b(?:complaint|letter|fir|notice|"
                   r"application|email|e-mail)\b", re.I)


def _strip_claims(text):
    """The user's own words, without what the bank says (that is recorded separately as bank_response)."""
    return BANK_CLAIM.sub(" ", text or "")


def _told_window(text):
    m = WITHIN.search(text)
    if not m:
        return None, ""
    phrase = m.group(0).strip()
    if m.group(3):                                              # same day / immediately / today
        return "within_3_days", phrase
    n_txt, unit = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(5))
    n = int(n_txt) if n_txt.isdigit() else NUM_WORD.get(n_txt.lower(), 1)
    if re.match(r"min|hour|hr", unit, re.I):
        return "within_3_days", phrase
    return ("within_3_days" if n <= 3 else "4_to_7_days" if n <= 7 else "after_7_days"), phrase


def _set_creds(creds, span, value):
    if re.search(_ANY_CRED, span, re.I):
        for k in creds:
            creds[k] = value
    for k, pat in CRED_ITEMS:
        if re.search(pat, span, re.I):
            creds[k] = value


def extract_facts(user_turns):
    """Facts the user stated explicitly, oldest message first; a later message overrides an earlier one."""
    f = {"authorised": "unknown", "shared_credentials": "unknown", "remote_access": "unknown", "money_lost": "unknown",
         "told_bank": "unknown", "told_bank_detail": "", "told_bank_said": False, "incident_time": "",
         "bank_response": "", "amount": "", "payment_mode": "", "denied_collect_request": False,
         "no_action_by_user": False, "credentials": {k: "unknown" for k, _ in CRED_ITEMS}}
    for raw in user_turns:
        if not raw:
            continue
        own = _strip_claims(raw)
        m = BANK_CLAIM.search(raw)
        if m:
            f["bank_response"] = m.group(1).strip().rstrip(",;")[:160]
        for m in SHARE_NO.finditer(own):
            _set_creds(f["credentials"], m.group(0), "no")
        for m in SHARE_YES.finditer(own):
            _set_creds(f["credentials"], m.group(0), "yes")
        if AUTH_NO.search(own):
            f["authorised"] = "no"
        elif AUTH_YES.search(own) and not re.search(r"\bsomeone\b|\bfraudster\b.{0,20}transferred", own, re.I):
            f["authorised"] = "yes"
        if NO_COLLECT.search(own):
            f["denied_collect_request"] = True
        if NO_ACTION.search(own):
            f["no_action_by_user"] = True
        if REMOTE_NO.search(own):
            f["remote_access"] = "no"
        elif REMOTE_YES.search(own):
            f["remote_access"] = "yes"
        if TOLD_NOT_YET.search(own):
            f["told_bank"], f["told_bank_detail"], f["told_bank_said"] = "not_yet", "", False
        elif TOLD.search(own):
            f["told_bank_said"] = True                     # reported; the timing may still be unknown
            window, phrase = _told_window(own)
            if window:
                f["told_bank"], f["told_bank_detail"] = window, phrase
        a = AMOUNT.search(own)
        if a:
            f["amount"] = "Rs " + a.group(1) + (a.group(2) or "")
            if MONEY_GONE.search(own):
                f["money_lost"] = "yes"
        for name, pat in MODE:
            if re.search(pat, own, re.I):
                f["payment_mode"] = name
                break
        w = WHEN.search(own)
        if w:
            f["incident_time"] = w.group(0).strip()
    # Summary used by the liability rules: "yes" if ANY credential was shared, "no" if the user denied sharing the
    # ones they named (the others stay unknown in f["credentials"]), else "unknown".
    states = f["credentials"].values()
    f["shared_credentials"] = "yes" if "yes" in states else "no" if "no" in states else "unknown"
    return f


CRED_WORDS = re.compile(r"\b(?:otp|pin|cvv|password|card details|card number|credentials)\b", re.I)


def merge_facts(model, explicit, user_text=""):
    """Explicit user statements win over the model's reading; the model may not invent a credential leak."""
    out = dict(model or {})
    for key in ("authorised", "shared_credentials", "remote_access", "money_lost", "told_bank"):
        if explicit.get(key, "unknown") != "unknown":
            out[key] = explicit[key]
        else:
            out.setdefault(key, "unknown")
    # A small model sometimes says "shared OTP: yes" when the user never mentioned any credential at all.
    own = re.sub(r"(?:did not|didn.?t|never|not|no)\s+(?:\w+\s+){0,4}?(?:otp|pin|cvv|password)", " ",
                 _strip_claims(user_text))
    if out.get("shared_credentials") == "yes" and explicit.get("shared_credentials") != "yes" and not CRED_WORDS.search(own):
        out["shared_credentials"] = "unknown"
    for key in ("incident_time", "bank_response"):
        if explicit.get(key):
            out[key] = explicit[key]
        else:
            out.setdefault(key, "")
    for key in ("told_bank_detail", "told_bank_said", "amount", "payment_mode", "denied_collect_request",
                "no_action_by_user", "credentials"):
        out[key] = explicit.get(key, out.get(key))
    return out


def _labels(f, value):
    creds = (f or {}).get("credentials") or {}
    return [CRED_LABEL[k] for k, _ in CRED_ITEMS if creds.get(k) == value]


def _or(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " or " + items[-1]


# ------------------------------------------------------------------ the same facts, written out
def known_facts_lines(f):
    """Short third-person lines for the prompts ("" when nothing is known yet)."""
    f = f or {}
    out = []
    if f.get("amount") or f.get("payment_mode"):
        out.append(f"Amount and mode: {f.get('amount') or 'amount not stated'}"
                   f"{' via ' + f['payment_mode'] if f.get('payment_mode') else ''}")
    if f.get("authorised") == "no":
        out.append("The user did NOT make or approve the transaction")
    elif f.get("authorised") == "yes":
        out.append("The user made or approved the payment themselves")
    if _labels(f, "yes"):
        out.append("The user DID share: " + ", ".join(_labels(f, "yes")))
    if _labels(f, "no"):
        out.append("The user did NOT share: " + ", ".join(_labels(f, "no")))
    if not f.get("credentials") and f.get("shared_credentials") in ("yes", "no"):
        out.append("The user " + ("DID share" if f["shared_credentials"] == "yes" else "did NOT share")
                   + " an OTP/PIN/credentials")
    if f.get("denied_collect_request"):
        out.append("The user did NOT approve any UPI collect / payment request")
    if f.get("no_action_by_user"):
        out.append("The money was debited without any action by the user")
    if f.get("remote_access") in ("yes", "no"):
        out.append("Remote-access / unknown app installed: " + f["remote_access"])
    if f.get("told_bank") not in (None, "", "unknown"):
        out.append("Told the bank: " + (f.get("told_bank_detail") or f["told_bank"].replace("_", " ")))
    if f.get("incident_time"):
        out.append("When: " + f["incident_time"])
    if f.get("bank_response"):
        out.append(f"The bank's claim (not confirmed by the user): {f['bank_response']}")
    return out


def you_told_me(f):
    """Second-person summary of the confirmed facts, shown at the top of an answer in a multi-turn chat."""
    f = f or {}
    out = []
    amount, mode = f.get("amount"), f.get("payment_mode")
    via = f" through {mode}" if mode else ""
    if f.get("authorised") == "no":
        out.append(f"{amount or 'Money'} was debited from your account{via} without your permission.")
    elif f.get("authorised") == "yes":
        out.append(f"You made a payment{' of ' + amount if amount else ''}{via} after being deceived.")
    elif amount:
        out.append(f"{amount} left your account{via}.")
    if f.get("denied_collect_request") or f.get("no_action_by_user"):
        out.append("You did not approve any collect request or payment; the debit happened without any action from you.")
    if _labels(f, "yes"):
        out.append(f"You shared your {_or(_labels(f, 'yes'))}.")
    if _labels(f, "no"):
        out.append(f"You did not share any {_or(_labels(f, 'no'))}.")
    if f.get("told_bank") == "not_yet":
        out.append("You have not told your bank yet.")
    elif f.get("told_bank") not in (None, "", "unknown"):
        out.append(f"You reported it to your bank {f.get('told_bank_detail') or f['told_bank'].replace('_', ' ')}.")
    if f.get("bank_response"):
        said = re.sub(r"\bmy\b", "your", f["bank_response"], flags=re.I)
        out.append(f"Your bank says {said}. That is the bank's claim; you have said you did not authorise the payment."
                   if f.get("authorised") == "no" else f"Your bank says {said}.")
    return out


def incident_statement(f):
    """First-person 'details of the incident' for a formal letter: ONLY facts the user gave, blanks as placeholders.
    The user's questions are never copied in."""
    f = f or {}
    amount = f.get("amount") or "Rs [Amount]"
    via = f" through {f['payment_mode']}" if f.get("payment_mode") else " through [UPI / card / net banking]"
    lines = []
    if f.get("authorised") == "no":
        lines.append(f"On [DD/MM/YYYY] at [time], {amount} was debited from my account{via} without my permission. "
                     f"I did not make, approve or authorise this transaction.")
    elif f.get("authorised") == "yes":
        lines.append(f"On [DD/MM/YYYY] at [time], I made a payment of {amount}{via} after being deceived by a fraudster. "
                     f"[Describe briefly how you were deceived.]")
    else:
        lines.append(f"On [DD/MM/YYYY] at [time], {amount} was debited from my account{via}. "
                     f"[Describe briefly what happened.]")
    if f.get("denied_collect_request"):
        lines.append("I did not approve any UPI collect request or payment request.")
    if f.get("no_action_by_user"):
        lines.append("The money was debited without any action on my part.")
    if _labels(f, "no"):
        lines.append(f"I did not share any {_or(_labels(f, 'no'))} with anyone.")
    if f.get("incident_time"):
        lines.append(f"I noticed the transaction {f['incident_time']}.")
    if f.get("told_bank") not in (None, "", "unknown", "not_yet"):
        lines.append(f"I reported the transaction to the bank {f.get('told_bank_detail') or '[when]'} "
                     f"(on [DD/MM/YYYY] at [time], reference no. [Number, if any]).")
    if f.get("bank_response"):
        resp = f["bank_response"].rstrip(".")
        lines.append(f"The bank has informed me that {resp}."
                     + (" I dispute this: as stated above, I did not authorise this transaction." if f.get("authorised") == "no"
                        else ""))
    return " ".join(lines)


def still_unknown(f):
    """The facts that matter for the advice and that the user has NOT given yet (silence is never a "no")."""
    f = f or {}
    out = []
    if f.get("authorised", "unknown") == "unknown":
        out.append("whether the user made or approved the payment")
    if f.get("told_bank", "unknown") == "unknown":
        out.append("how long after the debit the bank was told" if f.get("told_bank_said") else "whether and when the bank was told")
    if f.get("shared_credentials") != "yes":
        missing = _labels(f, "unknown") if f.get("credentials") else ["OTP", "PIN", "CVV", "password"]
        if missing:
            out.append("whether the user shared their " + _or(missing))
    if f.get("remote_access", "unknown") == "unknown":
        out.append("whether the user installed an app or gave remote access at someone's request")
    if not f.get("amount"):
        out.append("the amount")
    if not f.get("incident_time"):
        out.append("when it happened")
    return out


def case_record(f):
    """Confirmed / disputed / still-unknown facts: what the model is shown before it plans questions."""
    f = f or {}
    confirmed = [line for line in known_facts_lines(f) if not line.startswith("The bank's claim")]
    disputed = []
    if f.get("bank_response"):
        user_side = ("the user says they did not authorise it" if f.get("authorised") == "no" else
                     "the user has not confirmed this")
        disputed.append(f"The bank says {f['bank_response']}; {user_side}")
    return {"confirmed": confirmed, "disputed": disputed, "unknown": still_unknown(f)}


RBI_IMPACT = " This changes who bears the loss under the RBI rules."


def credentials_question(f):
    """Ask only about the credentials (and app) the user has not mentioned. "" = nothing left to ask,
    None = no per-item record available (the caller keeps its default question)."""
    f = f or {}
    if not f.get("credentials"):
        return None
    if f.get("shared_credentials") == "yes" or f.get("remote_access") == "yes":
        return ""                                   # the answer is already decided by what they shared
    missing = _labels(f, "unknown")
    app = f.get("remote_access", "unknown") == "unknown"
    if not missing and not app:
        return ""
    if missing:
        q = f"Did you share your {_or(missing)} with anyone"
        q += ", or install any app at someone's request?" if app else "?"
    else:
        q = "Did you install any app (for example a screen-sharing app) at someone's request?"
    return q + RBI_IMPACT


def bank_question(f):
    """"" when the bank timing is known; a timing-only question when the user said they reported but not when."""
    f = f or {}
    if f.get("told_bank", "unknown") != "unknown":
        return ""
    if f.get("told_bank_said"):
        return ("How long after the debit did you tell your bank: the same day or within 3 working days, 4 to 7 "
                "working days, or later? This decides how much of the loss you can be asked to bear.")
    return None


def _creds_known(f, names):
    """Are these credentials (labels) all answered? Without a per-item record, fall back to the summary."""
    if not f.get("credentials"):
        return f.get("shared_credentials", "unknown") != "unknown"
    return f.get("shared_credentials") == "yes" or not (set(names) & set(_labels(f, "unknown")))


_TOPICS = [  # (words in a question, is that fact already known?)
    (r"\b(?:otp|pin)\b", lambda f: _creds_known(f, ["OTP", "PIN"])),
    (r"\bcvv\b|password", lambda f: _creds_known(f, ["CVV", "password"])),
    (r"\b(?:report|reported|told|tell|inform|informed|notif\w*)\b.{0,40}\bbank\b|\bbank\b.{0,40}\b(?:report|told|inform)",
     lambda f: f.get("told_bank", "unknown") != "unknown"),
    (r"how much|amount", lambda f: bool(f.get("amount"))),
    (r"\bapprove|\bauthori[sz]|did you make", lambda f: f.get("authorised", "unknown") != "unknown"),
    (r"\binstall|\bapp\b|remote|screen", lambda f: f.get("remote_access", "unknown") != "unknown"),
]


def asks_known(question, f):
    """True if a (model-written) follow-up question asks for something the user has already told us."""
    q = (question or "").lower()
    hits = [known(f or {}) for pat, known in _TOPICS if re.search(pat, q)]
    return bool(hits) and all(hits)


def is_draft_request(text):
    return bool(DRAFT.search(text or ""))


# ------------------------------------------------------------------ catching contradictions in generated text
SAYS_SHARED = re.compile(r"\b(?:you|since you|because you|as you)\s+(?:have\s+|had\s+)?(?:shared|gave|disclosed|revealed|"
                         r"told)\b[^.]{0,40}\b(?:otp|pin|cvv|password|credentials|card details)|your negligence", re.I)
SAYS_AUTHORISED = re.compile(r"\byou\s+(?:have\s+)?(?:approved|authori[sz]ed|made|initiated)\s+(?:this|the|that)\s+"
                             r"(?:payment|transaction|transfer)|\byou paid\b|you approved (?:this|the) payment", re.I)
SAYS_NOT_TOLD = re.compile(r"you (?:have not|haven.?t|did not|didn.?t) (?:yet )?(?:told|informed|reported)", re.I)


def contradicts(text, f):
    """True if a generated sentence states the opposite of what the user confirmed, OR states as fact something the
    user never said ("since you shared your OTP" when sharing is unknown is an assumption, not a fact)."""
    f = f or {}
    if f.get("shared_credentials") != "yes" and SAYS_SHARED.search(text):
        return True
    if f.get("authorised") != "yes" and SAYS_AUTHORISED.search(text):
        return True
    if f.get("told_bank") in ("within_3_days", "4_to_7_days", "after_7_days") and SAYS_NOT_TOLD.search(text):
        return True
    return False
