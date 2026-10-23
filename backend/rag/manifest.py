"""The list of source documents and how each one is treated.

This is the ONE place that decides what goes into the knowledge base.
Edit it to add a file, change a tier, or exclude something.

Fields
  id          short unique name (used in citations and file names)
  root        "corpus" -> config.CORPUS_DIR, "text" -> config.TEXT_DIR, "curated" -> rag/curated
  path        file path relative to that root
  title       human-readable name shown to users as the citation
  source_type statute | regulation | case_law | procedure | govt_release |
              case_study | research | textbook | synthetic
  tier        1 = core, always searched
              2 = supporting, searched by default
              3 = bulk/background, only used as a fallback
              0 = excluded (kept in the list so we remember why)
  categories  which of our three scopes it helps: banking_fraud, upi_fraud,
              loan_fraud, or general
  note        why it is excluded / any caveat
  keep_sections  (optional) for big statutes, only index these section numbers
  keep_cases     (optional) for the IndicLegalQA .json, only index cases whose name contains one of these
"""

BANK, UPI, LOAN, GEN = "banking_fraud", "upi_fraud", "loan_fraud", "general"


def _d(id, root, path, title, source_type, tier, categories, note="", keep_sections=None, keep_cases=None):
    return dict(id=id, root=root, path=path, title=title, source_type=source_type,
                tier=tier, categories=categories, note=note, keep_sections=keep_sections, keep_cases=keep_cases)


# BNS sections relevant to banking / UPI / loan fraud (verified against the text in extract step)
BNS_KEEP = {
    "61",                                   # criminal conspiracy
    "111", "112",                           # organised crime / petty organised crime
    "308",                                  # extortion
    "316",                                  # criminal breach of trust
    "317",                                  # stolen property
    "318", "319",                           # cheating / cheating by personation
    "335", "336", "338", "340",             # forgery & forged electronic records
    "351",                                  # criminal intimidation
}

MANIFEST = [
    # ---------------- TIER 1: core ----------------
    _d("rbi_customer_protection_2017", "corpus",
       "RBI/RBI_Customer_Protection_Unauthorised_Electronic_Banking_Transactions_2017.pdf",
       "RBI Circular 2017: Customer Protection - Limiting Liability of Customers in Unauthorised Electronic Banking Transactions",
       "regulation", 1, [BANK, UPI]),
    _d("rbi_2017_liability_tables", "curated", "rbi_2017_liability_tables.txt",
       "RBI Circular 2017: liability Tables 1 and 2 (transcribed)", "regulation", 1, [BANK, UPI],
       note="Hand-transcribed because PDF extraction scrambles the table rows. Verify against the PDF, pages 2-3."),
    _d("rbi_fraud_risk_commercial_2026", "corpus", "jinal/Reserve Bank of India (Commercial Banks – Fraud Risk Management) Directions, 2026.pdf",
       "RBI (Commercial Banks - Fraud Risk Management) Directions, 2026", "regulation", 1, [BANK, LOAN],
       note="31 July 2026. Repeals the earlier fraud instructions, including the 2024 Master Directions."),
    _d("rbi_fmr", "corpus", "RBI/RBI_Fraud_Monitoring_Returns_FMR.pdf",
       "RBI Fraud Monitoring Returns (FMR)", "regulation", 1, [BANK, LOAN]),
    _d("rbi_card_directions_2022", "corpus", "RBI/RBI_Credit_Debit_Card_Directions_2022_Updated.pdf",
       "RBI Credit Card and Debit Card - Issuance and Conduct Directions, 2022", "regulation", 1, [BANK]),
    _d("ncrp_cfcfrms_sop_2026", "corpus", "CASE_LAW/NCRP_CFCFRMS_SOP_2026.pdf",
       "SOP for NCRP-CFCFRMS: custody, restoration of money and grievance redressal (2026)", "procedure", 1, [BANK, UPI, LOAN]),
    _d("case_awadhesh_singh_rbi_2021", "corpus", "CASE_LAW/Awadhesh_Singh_v_RBI_2021.PDF",
       "Awadhesh Singh v. RBI (2021)", "case_law", 1, [BANK]),
    _d("case_hare_ram_singh_rbi_2024", "corpus", "CASE_LAW/Hare_Ram_Singh_v_RBI_2024.pdf",
       "Hare Ram Singh v. RBI (2024)", "case_law", 1, [BANK]),
    _d("case_hdfc_leela_bharati_2024", "corpus", "CASE_LAW/HDFC_Bank_v_Leela_Bharati_2024.pdf",
       "HDFC Bank v. Leela Bharati (2024)", "case_law", 1, [BANK]),
    _d("case_jaiprakash_kulkarni_2024", "corpus", "CASE_LAW/Jaiprakash_Kulkarni_v_Banking_Ombudsman_2024.pdf",
       "Jaiprakash Kulkarni v. Banking Ombudsman (2024)", "case_law", 1, [BANK, UPI]),
    _d("case_manvir_singh_icici_2026", "corpus", "CASE_LAW/Manvir_Singh_v_ICICI_Bank_2026.pdf",
       "Manvir Singh v. ICICI Bank (2026)", "case_law", 1, [BANK]),
    _d("case_sbi_pallabh_sc_2025", "corpus",
       "CASE_LAW/State_Bank_of_India_v_Pallabh_Bhowmick_Supreme_Court_2025.PDF",
       "State Bank of India v. Pallabh Bhowmick (Supreme Court, 2025)", "case_law", 1, [BANK]),
    _d("case_sbi_pallabh_hc_2022", "corpus", "CASE_LAW/State_Bank_of_India_v_Pallabh_Bhowmick_WA_364_2022.PDF",
       "State Bank of India v. Pallabh Bhowmick (WA 364/2022)", "case_law", 1, [BANK]),
    _d("it_act_extract", "text", "Information_Technology_Act_2000_NyayAI_Training_Text.txt",
       "Information Technology Act, 2000 (curated extract)", "statute", 1, [BANK, UPI, LOAN]),
    _d("bns_2023", "corpus", "The Bharatiya Nyaya Sanhita, 2023.pdf",
       "Bharatiya Nyaya Sanhita, 2023", "statute", 1, [BANK, UPI, LOAN], keep_sections=BNS_KEEP),
    _d("pib_misleading_apps", "text", "PIB_Misleading_Mobile_Applications_NyayAI_Training_Text.txt",
       "PIB / MHA: Misleading Mobile Applications (Aug 2026)", "govt_release", 1, [LOAN, UPI, BANK]),
    _d("cases_kyc_hub", "text", "kyc_hub_cases_extracted_text.txt",
       "Indian financial and banking fraud case studies (KYC Hub)", "case_study", 1, [BANK, LOAN]),
    _d("case_crypto_recovery", "text", "real_case_on_linkedin_extracted_text.txt",
       "Case study: online investment fraud and recovery of funds", "case_study", 1, [BANK, UPI]),

    # ---------------- TIER 2: supporting ----------------
    _d("jan_vishwas_2023", "text", "Jan_Vishwas_Act_2023_training_text.txt",
       "Jan Vishwas (Amendment of Provisions) Act, 2023", "statute", 2, [GEN]),
    _d("rbi_annual_2023_24", "corpus", "RBI/RBI_Annual_Report_2023_24_Fraud_Statistics.pdf",
       "RBI Annual Report 2023-24 (fraud statistics)", "research", 2, [BANK, LOAN]),
    _d("rbi_annual_2024_25", "corpus", "RBI/RBI_Annual_Report_2024_25_Fraud_Statistics.pdf",
       "RBI Annual Report 2024-25 (fraud statistics)", "research", 2, [BANK, LOAN]),
    _d("rbi_notifications_page", "corpus", "RBI/Notifications _ Official Website of Reserve Bank of India.pdf",
       "RBI Notifications page", "regulation", 2, [GEN]),
    _d("law_handling_fin_cybercrimes", "corpus", "LAW_SCHOOL_MATERIAL/Handling Financial Cyber Crimes.pdf",
       "Handling Financial Cyber Crimes (law school material)", "textbook", 2, [BANK, UPI]),
    _d("law_rama_online_banking_fraud", "corpus",
       "LAW_SCHOOL_MATERIAL/lecture-23Rama_University_Banking_Law_Online_Banking_Fraud_Lecture.pdf",
       "Banking Law: Online Banking Fraud (Rama University lecture)", "textbook", 2, [BANK]),
    _d("ncert_cyber_safety", "corpus", "PPT/NCERT - Legal Aspects of Cyber Safety and Cyber Security.pdf",
       "NCERT: Legal Aspects of Cyber Safety and Cyber Security", "textbook", 3, [GEN],
       note="Slide deck: fragments with little content, so it only serves as a fallback"),
    _d("paper_cyber_risks_digital_banking", "corpus", "RESEARCH_PAPERS/Cybersecurity_Risks_Digital_Banking_India_2025.pdf",
       "Cybersecurity Risks in Digital Banking in India (2025)", "research", 2, [BANK, UPI]),
    _d("paper_electronic_banking_frauds", "corpus", "RESEARCH_PAPERS/Electronic_Banking_Frauds_The_Case_of_India_2023.pdf",
       "Electronic Banking Frauds: The Case of India (2023)", "research", 2, [BANK, UPI]),
    _d("synthetic_cases", "corpus", "synthetic_online_banking_fraud_60_cases.csv",
       "Synthetic online banking fraud cases (NOT real cases)", "synthetic", 3, [BANK],
       note="Invented demo data. Kept out of default search so it can never be cited as a real case."),

    _d("rbi_customer_protection_coop_2017", "corpus",
       "jinal/RBI — Customer Protection and Limiting Liability for Unauthorised Electronic Banking Transactions.pdf",
       "RBI Circular 2017 (Co-operative Banks): Customer Protection - Limiting Liability in Unauthorised Electronic Banking Transactions",
       "regulation", 2, [BANK, UPI],
       note="14 Dec 2017 version for urban / state / district central co-operative banks. Same liability regime as the commercial-bank circular."),
    _d("pss_act_2007", "corpus", "jinal/Payment and Settlement Systems Act, 2007.pdf",
       "Payment and Settlement Systems Act, 2007", "statute", 2, [BANK, UPI]),
    _d("rbi_kyc_direction_2016", "corpus", "jinal/Know Your Customer (KYC) Direction, 2016.pdf",
       "RBI Master Direction: Know Your Customer (KYC) Direction, 2016 (updated Aug 2025)", "regulation", 2, [BANK, LOAN]),
    _d("indic_legal_qa_bank_fraud", "corpus", "jinal/IndicLegalQA Dataset_10K_Revised.json",
       "Supreme Court judgments (IndicLegalQA)", "case_law", 2, [BANK, LOAN],
       note="Only 6 of the 1,253 cases are about bank fraud, cheating or RBI fraud rules; the rest (service law, pollution, "
            "medical colleges, ...) are not about our scope and are left out on purpose.",
       keep_cases=["Rajesh Agarwal", "N. Raghavender", "M. Ramalingam", "Afroz Mohammed Hasanfatta",
                   "Centrum Financial Services", "Religare Finvest"]),

    # ---------------- TIER 3: bulk / fallback ----------------
    _d("it_act_full", "corpus", "Information Technology Act,2000.pdf",
       "Information Technology Act, 2000 (full text)", "statute", 3, [BANK, UPI, LOAN]),
    _d("rbi_it_governance_2023", "corpus", "RBI/RBI_IT_Governance_Risk_Controls_Assurance_2023.pdf",
       "RBI Master Direction on IT Governance, Risk, Controls and Assurance Practices, 2023", "regulation", 3, [BANK]),
    _d("rbi_it_outsourcing_2023", "corpus", "RBI/RBI_IT_Outsourcing_Directions_2023.pdf",
       "RBI Master Direction on Outsourcing of IT Services, 2023", "regulation", 3, [BANK]),
    _d("bnss_2023", "corpus", "The Bharatiya Nagarik Suraksha Sanhita, 2023.pdf",
       "Bharatiya Nagarik Suraksha Sanhita, 2023", "statute", 3, [GEN]),
    _d("bsa_2023", "corpus", "The Bharatiya Sakshya Adhiniyam, 2023.pdf",
       "Bharatiya Sakshya Adhiniyam, 2023", "statute", 3, [GEN]),
    _d("pmla_2002", "corpus", "THE PREVENTION OF MONEY-LAUNDERING ACT, 2002.pdf",
       "Prevention of Money-Laundering Act, 2002", "statute", 3, [BANK]),
    _d("banking_regulation_act_1949", "corpus", "The Banking Regulation Act, 1949.pdf",
       "Banking Regulation Act, 1949", "statute", 3, [BANK]),
    _d("book_alagappa_ebanking", "corpus", "books/Alagappa_University_E_Banking_Security.pdf",
       "E-Banking Security (Alagappa University)", "textbook", 3, [BANK, UPI]),
    _d("book_sharda_cyber_law", "corpus", "RESEARCH_PAPERS/Cyber-Law-Book-Sharda-Uni..pdf",
       "Cyber Law book (Sharda University)", "textbook", 3, [GEN]),
    _d("paper_regulating_digital_banking", "corpus", "RESEARCH_PAPERS/Regulating_Digital_Banking_Legal_Strategies_India.pdf",
       "Regulating Digital Banking: Legal Strategies in India", "research", 3, [BANK, UPI]),
    _d("ignou_cyber_laws", "corpus", "LAW_SCHOOL_MATERIAL/IGNOU_Block_3_Cyber_Laws.pdf",
       "IGNOU Block 3: Cyber Laws", "textbook", 3, [GEN]),

    _d("rbi_fraud_risk_mgmt_2024", "corpus", "RBI/RBI_Fraud_Risk_Management_Commercial_Banks_2024.pdf",
       "RBI Master Directions on Fraud Risk Management in Commercial Banks, 2024 (superseded)", "regulation", 3, [BANK, LOAN],
       note="Repealed by the 2026 Directions; kept only so old citations can still be traced."),
    _d("rbi_fraud_risk_ucb_2026", "corpus", "jinal/Reserve Bank of India (Urban Co-operative Banks – Fraud Risk Management) Directions, 2026.pdf",
       "RBI (Urban Co-operative Banks - Fraud Risk Management) Directions, 2026", "regulation", 3, [BANK]),
    _d("rbi_fraud_risk_sfb_2026", "corpus", "jinal/Reserve Bank of India (Small Finance Banks – Fraud Risk Management) Directions, 2026.pdf",
       "RBI (Small Finance Banks - Fraud Risk Management) Directions, 2026", "regulation", 3, [BANK]),
    _d("rbi_fraud_risk_payments_2026", "corpus", "jinal/Reserve Bank of India (Payments Banks – Fraud Risk Management) Directions, 2026.pdf",
       "RBI (Payments Banks - Fraud Risk Management) Directions, 2026", "regulation", 3, [BANK, UPI]),
    _d("rbi_fraud_risk_lab_2026", "corpus", "jinal/Reserve Bank of India (Local Area Banks – Fraud Risk Management) Directions, 2026.pdf",
       "RBI (Local Area Banks - Fraud Risk Management) Directions, 2026", "regulation", 3, [BANK]),
    _d("scam_scenarios", "corpus", "jinal/Untitled spreadsheet.xlsx",
       "Scam scenario guide (practical tips; not legal authority)", "synthetic", 3, [BANK, UPI, LOAN],
       note="Unknown origin, advice-style (UPI refund scam, fake QR code, KYC SMS ...). Same treatment as the synthetic cases: "
            "never shown as a legal source. The .docx in the same folder holds the same table."),

    # ---------------- EXCLUDED (tier 0) ----------------
    _d("x_rbi_kyc_mislabeled", "corpus", "RBI/RBI_KYC_Master_Direction_Current.pdf", "(mislabeled)", "regulation", 0, [GEN],
       note="Text is identical to the Credit/Debit Card Directions. Replace with the real KYC Master Direction."),
    _d("x_cfcfrms_mislabeled", "corpus", "CFCFRMS_Money_Restoration_Mule_Accounts_2026.pdf", "(mislabeled)", "govt_release", 0, [GEN],
       note="Actually the PIB 'Misleading Mobile Applications' release - already included from the .txt."),
    _d("x_kyc_hub_pdf", "corpus", "KYC_HUB_CASES.pdf", "(duplicate)", "case_study", 0, [GEN],
       note="Duplicate of text_extrected_data/kyc_hub_cases_extracted_text.txt"),
    _d("x_linkedin_pdf", "corpus", "Real_case_find_on_Linked_In.pdf", "(duplicate)", "case_study", 0, [GEN],
       note="Duplicate of text_extrected_data/real_case_on_linkedin_extracted_text.txt"),
    _d("x_it_act_content", "corpus", "IT_ACT_content.pdf", "(duplicate)", "statute", 0, [GEN],
       note="Another copy of the IT Act; we index the curated extract + one full copy."),
    _d("x_it_act_2009_10", "corpus", "IT_ACT_2009-10.pdf", "(duplicate)", "statute", 0, [GEN],
       note="Another IT Act copy (amendment era). Revisit if we need the amendment history."),
    _d("x_jan_vishwas_preprocessed", "text", "Jan_Vishwas_Act_2023_preprocessed_full_text.txt", "(duplicate)", "statute", 0, [GEN],
       note="Duplicate of Jan_Vishwas_Act_2023_training_text.txt"),
    _d("x_investigation_scanned", "corpus", "RESEARCH_PAPERS/Investigation_Cyber_Frauds_India_Legal_Digital_Forensics_2026.pdf",
       "(scanned)", "research", 0, [BANK], note="Scanned images, no text layer. Needs OCR (Tesseract) - pending."),
    _d("x_book_mangalore_syllabus", "corpus", "books/Mangalore_University_IT_Laws_Cyber_Crime_Banking_Syllabus.pdf",
       "(syllabus)", "textbook", 0, [GEN], note="Course syllabus, little substantive content."),
]


def active(tiers=(1, 2)):
    """Manifest entries whose tier is in `tiers` (tier 0 is never returned)."""
    return [m for m in MANIFEST if m["tier"] in tiers]
