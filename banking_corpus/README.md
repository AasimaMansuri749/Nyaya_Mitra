# Banking & Cyber Fraud Legal Corpus

A curated, deduplicated corpus of **152 files (~555.6 MB)** covering Indian banking regulations, cybercrime statutes, RBI directions, court judgments, citizen reporting manuals, crime statistics, and legal QA datasets for Retrieval-Augmented Generation (RAG).

## Dataset Structure

| Folder | Files | Size (MB) | Description |
|---|---:|---:|---|
| 01_statutes_and_acts/ | 13 | 7.89 | Indian Acts, criminal codes, and section tables (IT Act 2000, BNS, BNSS, BSA, PMLA, Banking Regulation Act, Payment & Settlement Systems Act, IPC/BNS CSVs) |
| 02_rbi_directions_and_sops/ | 17 | 13.55 | Reserve Bank of India Master Directions, Fraud Risk Management Directions (2024 & 2026), Customer Protection Circulars, Annual Fraud Reports, and NCRP/CFCFRMS SOPs |
| 03_case_law_and_judgments/ | 32 | 34.96 | High Court & Supreme Court judgments, Banking Ombudsman cases, mule-account/UPI fraud case studies, and Supreme Court judgments CSV |
| 04_fraud_guides_and_educational/ | 36 | 365.82 | MHA/NCRP citizen reporting manuals, CERT-In handbooks, Cyber Dost & bank awareness booklets, and university cyber-law course material |
| 05_research_and_parliament_qa/ | 18 | 43.72 | Academic research papers on digital banking/UPI/cybercrime and Lok Sabha / Rajya Sabha Parliament Q&A responses |
| 06_crime_statistics_datasets/ | 11 | 9.58 | NCRB & NCRP tabular datasets, state/district cybercrime statistics, and synthesized cybersecurity datasets |
| 07_rag_qa_and_scenarios/ | 25 | 80.10 | Legal QA datasets (IndicLegalQA 10K Revised, NyayaAI, data.jsonl), victim assistance chatbot datasets, user queries, and fraud scenarios |
| **Total** | **152** | **555.63** | |

## GitHub Upload Notes

- All files are under GitHub's **100 MB** hard per-file limit.
- The following 3 files are between **50 MB and 85 MB** (GitHub shows a warning above 50 MB; optionally track them with git lfs track before pushing):
  - 04_fraud_guides_and_educational/PocketBook-CyberSafetyTips_EnglishWH-5inch.pdf (81.83 MB)
  - 04_fraud_guides_and_educational/IGNOU_Block_3_Cyber_Laws.pdf (81.52 MB)
  - 07_rag_qa_and_scenarios/data.jsonl (66.89 MB)
