# Plan: essay-1 (TEST PLACEHOLDER QUESTION)

**Question (placeholder):** Critically evaluate the effectiveness of Zero Trust Architecture (ZTA) as an approach to securing enterprise networks against modern cyber threats.
**Length:** 2,000 words (±10%), excluding references. Harvard (Cite Them Right).
**Target:** the top band (95+) on all five criteria. Each section below is written to earn marks on a named criterion.

**Thesis (the argument the whole essay defends):** ZTA is more effective than perimeter-based security against modern threats, but its effectiveness is conditional. It depends on how completely it is implemented, and it is increasingly tested by threats such as generative AI that attack its own core assumptions.

| # | Section | Words | Criteria earned | Content and argument | VERIFIED sources |
|---|---|---|---|---|---|
| 1 | Introduction | 200 | C1, C5 | Define the problem, state the thesis, and signpost the structure so the reader knows the route | Rose et al. (2020) |
| 2 | Theoretical foundations of ZTA | 300 | C2, C3 | The "never trust, always verify" principle, assume breach, least privilege, and the policy decision and enforcement point model. Contrast with the perimeter ("castle and moat") model as the construct being evaluated against | Rose et al. (2020); Syed et al. (2022) |
| 3 | Why perimeter security struggles with modern threats | 250 | C2, C4 | Threat evidence and the shift to remote and hybrid work. Sets up the case for ZTA with data, not assertion | ENISA (2025); Zohaib et al. (2024) |
| 4 | Evidence for ZTA's effectiveness | 350 | C3, C4 | Weigh the strengths: micro-segmentation, containing lateral movement, stronger authentication and access control, and fitness for hybrid work. Compare approaches in the literature and say which evidence is strongest | Syed et al. (2022); Dhiman et al. (2024); Zohaib et al. (2024) |
| 5 | Limitations and implementation challenges | 350 | C3, C4 | Critique: no single implementation meets all security dimensions, plus gaps and complexity in practice. Evaluate whether these are flaws in the theory or in practice, and note what the surveys do not cover | Mushtaq et al. (2025); Dhiman et al. (2024); Gambo and Almulhem (2025, preprint) |
| 6 | A challenge to the core assumptions: generative AI | 250 | C3, C2 | Evaluate the argument that generative AI weakens "verify explicitly" and "assume breach". Judge how serious this is and how far it shows that ZTA must evolve | Xu et al. (2025) |
| 7 | Synthesis: how effective is ZTA? | 150 | C3, C1 | Bring sections 4-6 together and give a clear, qualified judgement that answers the question directly | (draws on sections 4-6) |
| 8 | Conclusion | 150 | C1, C5 | Restate the judgement and its conditions. No new evidence | (none) |
| | **Total** | **2,000** | | | |

## How the plan targets each criterion
- **C1 Structure:** each section has one job, builds on the previous one, and ends by feeding the next. The thesis is stated in section 1 and tested in sections 4-7.
- **C2 Knowledge:** accurate, specific detail from the standard (NIST SP 800-207) and the surveys, not general description.
- **C3 Critical evaluation of theoretical constructs:** the constructs (never trust, assume breach, least privilege, micro-segmentation) are evaluated against the perimeter model and against each other, with the strength of evidence judged, not just reported.
- **C4 Citations and range:** every claim is cited, and sources of different types are compared. See the gaps below.
- **C5 Presentation:** formal British English, signposting, consistent Harvard formatting, and no draft-like phrasing.

## Source notes and gaps (important)
1. **Only 8 sources are verified, and 2 were removed:** NIST SP 1800-35 (author details didn't match) and NIST SP 800-207A (title mismatch). The essay may not cite either.
2. **The checks were done from search results and abstracts, not by opening the pages.** The writer should treat the attributed findings as abstract-level only. Before submission, confirm each claim against the full text. Mushtaq et al. (2025) gives two different date ranges, so the date range of its reviewed studies must not be stated until checked.
3. **Gambo and Almulhem (2025) is an arXiv preprint and must be cited as one.**
4. **The "extensive range" needed for the top band on C4 is thin.** Of the 8 verified sources, 5 are peer-reviewed journal articles, 1 is a preprint, and 2 are a standard and an agency report. There is no source on the perimeter model or defence in depth (needed for C3), and none on cost, organisational or human factors. I recommend finding about 4-6 more sources on those gaps and checking them before drafting.
5. **ENISA (2025):** state which PDF version (v1.2 or v1.3) is used.

## Not covered by the essay
The process mark depends on your own engagement (use of feedback, attendance) and can't be earned by the essay text.
