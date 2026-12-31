# 09 — Candidate Related Work (Stage 4)

> **Verification Policy:** Papers below were identified via web search summaries in this session. Per Rule #1, **NONE** are marked `VERIFIED (full text opened)` — all are marked **`CANDIDATE — author must open & re-check DOI/venue/authors`** before citing in ICCICSS 2027.

| # | Authors / Year | Title & Venue | DOI / Link | Relevance to NexusJob AI | Verification Status |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | Zinjad et al. (2024) | *ResumeFlow: An LLM-facilitated Pipeline for Personalized Resume Generation and Refinement* (SIGIR 2024) | `10.1145/3626772.3657680` / https://arxiv.org/abs/2402.06221 | Direct source of adapted E3 metrics (`job_alignment`, `content_preservation`) | `CANDIDATE — re-check` |
| 2 | Reimers & Gurevych (2019) | *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks* (EMNLP 2019) | `10.18653/v1/D19-1410` | Foundational bi-encoder dense embedding matching baseline | `CANDIDATE — re-check` |
| 3 | Hayes & Krippendorff (2007) | *Answering the Call for a Standard Reliability Measure for Coding Data* (*Commun. Methods Meas.*) | `10.1080/19312450709336664` | Exact ordinal Krippendorff's α formula used in E2 | `CANDIDATE — re-check` |
| 4 | Greshake et al. (2023) | *Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection* (ACM AISec 2023) | `10.1145/3605764.3623985` / https://arxiv.org/abs/2302.12173 | Threat model for untrusted resume/JD text fed to LLMs | `CANDIDATE — re-check` |
| 5 | Liu et al. (2024) | *Formalizing and Benchmarking Prompt Injection Attacks and Defenses* (USENIX Security 2024) | https://arxiv.org/abs/2310.12815 / https://www.usenix.org/conference/usenixsecurity24/presentation/liu-yupei | Prompt injection taxonomy & delimiter limitations | `CANDIDATE — re-check` |
| 6 | Jia et al. (2025) | *A Critical Evaluation of Defenses against Prompt Injection Attacks* | https://arxiv.org/abs/2505.18333 | Shows static delimiter defenses are insufficient under adaptive attacks | `CANDIDATE — re-check` |
| 7 | Chen et al. (2025) | *DefensiveTokens* (test-time prompt-injection defense) | https://arxiv.org/abs/2507.07974 | Future-work alternative to static XML delimiters | `CANDIDATE — re-check` |
| 8 | Shi et al. (2025) | *PromptArmor* (pre-processing defense) | https://arxiv.org/abs/2507.15219 | Secondary filter architecture for future hardening | `CANDIDATE — re-check` |
| 9 | Wang et al. (2025) | *DataFilter* (test-time sanitization) | https://arxiv.org/abs/2510.19207 | Sanitizing untrusted document text before LLM calls | `CANDIDATE — re-check` |
| 10 | Iso et al. (2025) | LLM job-resume matching implicit bias study (NAACL / arXiv) | https://arxiv.org/abs/2503.19182 | Implicit educational/prestige bias in LLM resume scoring | `CANDIDATE — re-check` |
| 11 | Ganuthula & Varshney (2025) | Comparative human-expert vs. LLM resume screening | https://arxiv.org/abs/2507.08019 | Framing sensitivity & divergence between LLMs and HR experts | `CANDIDATE — re-check` |
| 12 | Alansari & Luqman (2025) | LLM hallucination survey | https://arxiv.org/abs/2510.06265 | Motivates E3 unsupported-claim auditing & `503` honesty | `CANDIDATE — re-check` |
| 13 | IAES IJAI (2025) | *Comparing BERT and Sentence-BERT for Automated Resume Screening* | `10.11591/ijai.v14.i4.pp3404-3411` | Compares dense embeddings vs. baseline encoders for screening | `CANDIDATE — re-check` |
| 14 | *Electronics* Vol. 14 No. 4 (2025) | *Resume2Vec: Transforming ATS with Intelligent Resume Embeddings* | `10.3390/electronics14040794` | Semantic ATS matching & skill normalization | `CANDIDATE — re-check` |

*Author action:* Open each URL/DOI directly, verify exact author list, title, venue, year, volume/pages, and drop any entry that does not match or lacks a peer-reviewed venue.
