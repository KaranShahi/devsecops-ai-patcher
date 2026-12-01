# Plan: essay-1 (TEST PLACEHOLDER QUESTION)

**Question (placeholder):** Critically evaluate the effectiveness of Zero Trust Architecture (ZTA) as an approach to securing enterprise networks against modern cyber threats.
**Length:** 2,000 words (±10%), excluding references. Harvard (Cite Them Right).
**Target:** the top band (95+) on all five criteria.
Source numbers refer to `checked-sources.md`. Status: **opened** = the checker read the page itself. **DOI record** = only the Crossref record could be read (publisher blocked). **not opened** = the site refused the checker, so only search results were seen.

**Thesis:** ZTA is more effective than perimeter security against modern threats, but only when implemented fully. Its real-world effectiveness is limited by the cost and difficulty of adoption, and critics argue it can't be fully achieved. Generative AI now attacks the assumptions it relies on.

| # | Section | Words | Criteria | Argument | VERIFIED sources |
|---|---|---|---|---|---|
| 1 | Introduction | 170 | C1, C5 | Define the problem, state the thesis, signpost the structure | Kindervag 2010 [20] (opened); Rose et al. 2020 [14] (opened) |
| 2 | Theoretical foundations of ZTA | 300 | C2, C3 | Never trust, always verify; assume breach; least privilege; the policy decision and enforcement model. Compare how NIST and CISA's maturity model define and operationalise these constructs, and where they differ | Rose 2020 [14] (opened); Saltzer and Schroeder 1975 [1] (opened); Syed et al. 2022 [5] (DOI record); CISA 2023 [16] (not opened) |
| 3 | Perimeter security and defence in depth: the construct ZTA is measured against | 230 | C3, C2 | Evaluate the perimeter ("chewy centre") model, then argue that ZTA is not a replacement for defence in depth but a re-implementation of it | Kindervag 2010 [20]; Stytz 2004 [2] (DOI record); Rose 2020 [14] |
| 4 | The threat context | 220 | C2, C4 | Use evidence, not assertion: incident data, with the Verizon figures now checkable (credentials 22%, exploited vulnerabilities 20% of initial access), plus the Sunburst case study and the shift to hybrid work | ENISA 2025 [18] (opened); Verizon DBIR 2025 [19] (opened); Herr et al. 2021 [24] (opened); Zohaib et al. 2024 [7] (opened) |
| 5 | Evidence for effectiveness | 300 | C3, C4 | Weigh the strengths: micro-segmentation, access control, and a large-scale deployment (BeyondCorp). Judge which evidence is strongest (peer-reviewed surveys) and which is weakest (practitioner accounts, preprints) | Syed 2022 [5]; Dhiman et al. 2024 [6] (opened); He et al. 2022 [4] (DOI record); Ward and Beyer 2014 [22] (opened); Aiello 2025 [12] (opened, preprint) |
| 6 | Limitations, critique and the cost of adoption | 340 | C3, C4 | The strongest critical section. Gligor's argument that zero trust can't be fully achieved, the finding that no implementation meets every security dimension, and the organisational factors (culture, investment, legacy systems). Decide whether these are flaws in the theory or in practice | Gligor 2022 [21] (opened); Mushtaq et al. 2025 [9] (opened); Pigola and Meirelles 2025 [10] (opened); Gambo and Almulhem 2025 [11] (opened, preprint); Rais et al. 2024 [13] (not opened) |
| 7 | A challenge to the core assumptions: generative AI | 220 | C3, C2 | Evaluate the claim that AI undermines "verify explicitly" and "assume breach", and how it affects the earlier judgement. Note the survey's own point that ZTA research is empirically under-powered | Xu et al. 2025 [8] (opened) |
| 8 | Synthesis: how effective is ZTA? | 130 | C3, C1 | A direct, qualified answer to the question, drawing on sections 4-7 | (no new sources) |
| 9 | Conclusion | 90 | C1, C5 | Restate the judgement and its conditions. No new evidence | (none) |
| | **Total** | **2,000** | | | |

Sources used: all 20 verified sources. Not used because REMOVED: [3] Buck et al., [15] NCSC, [17] NIST SP 800-207A, [23] Gonçalves et al., [25] Blount testimony.

## How the plan targets each criterion
- **C1 Structure:** each section has one job and feeds the next. The thesis is stated in section 1, tested in sections 3-7, and answered in section 8.
- **C2 Knowledge:** specific detail from NIST SP 800-207, the CISA model, and the surveys, not general description.
- **C3 Critical evaluation:** the constructs are evaluated against the perimeter and defence-in-depth models and against each other. Section 6 adds a theoretical critique (Gligor), and sections 5-7 grade the strength of the evidence.
- **C4 Citations and range:** 20 sources across peer-reviewed journals, a standard, agency guidance, a book, industry reports and case studies. Every claim is cited.
- **C5 Presentation:** formal British English, signposting, consistent Harvard formatting.

## Source status after the re-checks
- **Checks across all 20:** 15 were opened on the publisher's page or the original PDF, 3 were checked from the DOI record only ([2], [4], [5]), and 2 could not be opened at all ([13] Rais, [16] CISA). I don't have a better route to those 5; open them yourself before submission.
- **Nobody has read any full text.** The checker read landing pages, abstracts and, for a few, the opening pages of PDFs.

## Things you must fix or watch before submission
1. **Verizon [19]:** the cited link now shows the 2026 report. The 22% and 20% figures are from the **2025** report. Cite the 2025 PDF, not that landing page.
2. **Kindervag [20]:** the PDF also names Balaouras and Coit as authors, which the reference omits. Fix the author list.
3. **Saltzer and Schroeder [1]:** the full page range is 1278-1308.
4. **ENISA [18]:** state the version used (v1.3 is current; a 2026 edition also exists).
5. **Mushtaq [9]:** don't state the review's date range without reading the full text.
6. **Gambo and Almulhem [11]:** cite as an arXiv preprint. A journal version exists (J Netw Syst Manage 34, 25, 2026) but wasn't opened.
7. **Ward and Beyer [22]:** Google's listing credits one author and the USENIX page credits both. The checker used both authors.

## The 5 removed sources
- **[3] Buck et al.:** kept removed. The reference spells the fourth author "Voelter" where Crossref gives "Völter", and it has no volume (110).
- **[15] NCSC:** the page doesn't say what the relevance note claimed, and it carries a review date the reference lacks.
- **[17] NIST SP 800-207A:** NIST's own sources disagree. Its web page says "Multi-Cloud", and Crossref says "multi-location". The PDF couldn't be opened.
- **[23] Gonçalves et al.:** the reference omits the fourth author (Betsy Beyer).
- **[25] Blount testimony:** it is the real testimony, but it doesn't contain the "single-factor authentication" claim, which came from news coverage.

Several of these are fixable (an accent, a missing volume, a missing author). Only the checker can mark a source verified, so I haven't changed any of them. If you want any of them back, I can have the finder produce corrected references and send them through the checker again.

## Not covered by the essay
The process mark depends on your own engagement (use of feedback, attendance) and can't be earned by the essay text.
