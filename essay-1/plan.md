# Plan: essay-1 (TEST PLACEHOLDER QUESTION)

**Question (placeholder):** Critically evaluate the effectiveness of Zero Trust Architecture (ZTA) as an approach to securing enterprise networks against modern cyber threats.
**Length:** 2,000 words (±10%), excluding references. Harvard (Cite Them Right).
**Target:** the top band (95+) on all five criteria. Source numbers refer to `checked-sources.md`. "(opened)" means the checker read the page itself. "(snippet)" means it was checked from search results only.

**Thesis:** ZTA is more effective than perimeter security against modern threats, but only when it is implemented fully. Its real-world effectiveness is limited by the cost and difficulty of adoption, and generative AI now attacks the assumptions it relies on.

| # | Section | Words | Criteria | Argument | VERIFIED sources |
|---|---|---|---|---|---|
| 1 | Introduction | 170 | C1, C5 | Define the problem, state the thesis, signpost the structure | Kindervag 2010 [20] (snippet); Rose et al. 2020 [14] (opened) |
| 2 | Theoretical foundations of ZTA | 300 | C2, C3 | Never trust, always verify; assume breach; least privilege; the policy decision and enforcement model. Compare how NIST, the UK NCSC and CISA each define the constructs and where they differ | Rose 2020 [14] (opened); Saltzer and Schroeder 1975 [1] (snippet); Syed et al. 2022 [5] (snippet); NCSC [15] (snippet); CISA 2023 [16] (snippet) |
| 3 | Perimeter security and defence in depth: the construct ZTA is measured against | 230 | C3, C2 | Evaluate the perimeter ("chewy centre") model, then argue that ZTA is not a replacement for defence in depth but a re-implementation of it | Kindervag 2010 [20] (snippet); Stytz 2004 [2] (snippet); Rose 2020 [14] |
| 4 | The threat context | 220 | C2, C4 | Use evidence, not assertion: incident data and the supply-chain case study show where trust assumptions were exploited. The hybrid-work shift weakens the perimeter | ENISA 2025 [18] (opened, state the version); Zohaib et al. 2024 [7] (opened); Herr et al. 2021 Sunburst [24] (snippet); Verizon DBIR 2025 [19] (snippet, use qualitatively only, no figures) |
| 5 | Evidence for effectiveness | 320 | C3, C4 | Weigh the strengths: micro-segmentation, access control, and a large-scale deployment (BeyondCorp). Judge which evidence is strongest (peer-reviewed surveys) and which is weakest (vendor or practitioner accounts, preprints) | Syed 2022 [5]; Dhiman et al. 2024 [6] (opened); He et al. 2022 [4] (snippet); Ward and Beyer 2014 [22] (snippet); Aiello 2025 [12] (opened, preprint) |
| 6 | Limitations and the cost of adoption | 320 | C3, C4 | Critique: no implementation meets all security dimensions, the long tail of migration, and the organisational factors (culture, investment, legacy systems). Decide whether these are flaws in the theory or in practice | Mushtaq et al. 2025 [9] (opened); Pigola and Meirelles 2025 [10] (opened); Gonçalves et al. 2023 [23] (snippet); Gambo and Almulhem 2025 [11] (opened, preprint); Rais et al. 2024 [13] (snippet) |
| 7 | A challenge to the core assumptions: generative AI | 220 | C3, C2 | Evaluate the claim that AI undermines "verify explicitly" and "assume breach", and how this affects the earlier judgement. Note the survey's own point that ZTA research is under-powered empirically | Xu et al. 2025 [8] (opened) |
| 8 | Synthesis: how effective is ZTA? | 130 | C3, C1 | A direct, qualified answer to the question, drawing on sections 4-7 | (no new sources) |
| 9 | Conclusion | 90 | C1, C5 | Restate the judgement and its conditions. No new evidence | (none) |
| | **Total** | **2,000** | | | |

Sources used: all 21 verified sources. The 2 preprints, the book and the 2 practitioner articles (BeyondCorp) are used with caution and graded as weaker evidence in the text. Not used because REMOVED: [3] Buck et al., [17] NIST SP 800-207A, [21] Gligor, [25] Blount testimony.

## How the plan targets each criterion
- **C1 Structure:** each section has one job and feeds the next. The thesis is stated in section 1 and tested in sections 3-7, then answered in section 8.
- **C2 Knowledge:** specific detail from NIST SP 800-207, the NCSC and CISA models, and the surveys, not general description.
- **C3 Critical evaluation:** the constructs are evaluated against the perimeter and defence-in-depth models, and against each other. The strength of evidence is graded in sections 5-7.
- **C4 Citations and range:** 21 sources across peer-reviewed journals, standards, agency guidance, books, industry reports and case studies. Every claim is cited.
- **C5 Presentation:** formal British English, signposting, consistent Harvard formatting.

## Checks the student must do before submission (from the checker)
1. **12 of the 21 verified sources were checked from search snippets only**, because their hosts blocked the checker: [1], [2], [4], [5], [13], [15], [16], [19], [20], [22], [23], [24]. Open each one and confirm the claim before submitting. Nobody has read any full text.
2. **Verizon [19]:** the 22% and 20% figures came from news coverage. Don't quote them unless you check the report.
3. **NCSC [15]:** the "keep traditional controls during transition" point came from a news article, not the NCSC page. Don't attribute it to NCSC. The date is unconfirmed, so keep "(n.d.)" unless you find one.
4. **Mushtaq [9]:** the abstract says 2016-2025 for the studies reviewed (an earlier check saw 2016-2021 in another version). Don't state the range without reading the full text.
5. **Gambo and Almulhem [11]:** cite as an arXiv preprint. A journal version exists (J Netw Syst Manage 34, 25, 2026) but wasn't opened.
6. **ENISA [18]:** state the version used (v1.3 is current; a 2026 edition also exists).
7. **He et al. [4]:** don't quote the "limited enterprise awareness" claim.

## Unresolved: NIST SP 800-207A [17]
This source is REMOVED, but the checks disagree. The first checker (search snippets) said NIST's title is "Multi-**Location** Environments". The second checker opened NIST's own page and found "Multi-**Cloud** Environments", which was the wording in the original reference, before the finder changed it. The opened page is the stronger evidence, so the first removal looks wrong and the finder's "correction" introduced the error. I haven't reinstated it, because only the checker may mark a source verified. The plan doesn't use it.

## Not covered by the essay
The process mark depends on your own engagement (use of feedback, attendance) and can't be earned by the essay text.
