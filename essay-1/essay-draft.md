# Critically evaluate the effectiveness of Zero Trust Architecture as an approach to securing enterprise networks against modern cyber threats

## 1. Introduction

Enterprise networks were long defended on the assumption that location implies trustworthiness: traffic originating inside the boundary was trusted, and effort concentrated on the boundary itself. Kindervag (2010) argued that this model, with its hard exterior and soft interior, fails once insiders, or attackers who have breached the boundary, move freely within it. Zero Trust Architecture (ZTA) inverts the assumption by removing implicit trust from network position and requiring continuous verification of every access request (Rose et al., 2020). This essay evaluates how effective ZTA is against modern threats, namely credential abuse, vulnerability exploitation, supply-chain compromise and dispersed hybrid workforces.

It argues that ZTA is more effective than perimeter-centred security against these threats, but only when implemented comprehensively; that its practical effectiveness is constrained by the cost and difficulty of adoption; that critics doubt it can be fully achieved; and that generative AI now attacks assumptions on which it depends. Section 2 sets out the theoretical constructs. Sections 3 to 7 test the thesis against the perimeter model, the threat evidence, the evidence of effectiveness, the critiques and the AI challenge. Section 8 answers the question directly.

## 2. Theoretical foundations of ZTA

ZTA rests on three interlocking constructs. 'Never trust, always verify' denies implicit trust to any user, device or network segment and requires each access request to be authenticated and authorised before a session is granted (Rose et al., 2020). 'Assume breach' treats compromise as the planning baseline, which justifies segmentation, monitoring and limiting the blast radius of any single failure. Least privilege confines access to what a task requires. The last is the oldest: Saltzer and Schroeder (1975) set out protection design principles decades before the term zero trust appeared, so ZTA is better read as applying established principles to network access than as inventing new ones.

NIST SP 800-207 operationalises these constructs by separating a policy decision point, comprising a policy engine and a policy administrator, from a policy enforcement point that mediates each connection (Rose et al., 2020). Its strength is that decisions can draw on identity, device state and context. Its weakness, in this essay's assessment, is that the decision point becomes a critical dependency and an obvious target.

The Cybersecurity and Infrastructure Security Agency (2023) takes a different emphasis, organising zero trust into five pillars (identity, devices, networks, applications and workloads, and data) with progressive stages of maturity. The two approaches are complementary: NIST specifies what an architecture must do, whereas the maturity model helps an organisation judge how far it has progressed. The difference nevertheless matters for evaluation. A maturity model implies that ZTA is reached incrementally, whereas the NIST model reads as a binary design; section 6 shows why this tension is consequential. Syed et al. (2022) provide a comprehensive survey of the wider ZTA literature.

## 3. Perimeter security and defence in depth: the construct ZTA is measured against

The perimeter model is the construct against which ZTA must be judged. Its logic is economical: concentrate controls at a few choke points. Kindervag (2010) contends that this has become ineffective because of insiders and newer attack methods, leaving a soft interior in which one breach grants wide movement. Ward and Beyer (2014) likewise begin from the near-universal reliance on firewalls for perimeter security before presenting Google's alternative. Both sources are nonetheless advocacy: Kindervag's report is a commercial analyst publication that introduced the Zero Trust model, and Ward and Beyer describe their own employer's solution. Neither is independent evidence that the perimeter model failed.

A stronger criticism is that ZTA should not be presented as displacing defence in depth. Stytz (2004) addresses defence in depth for software applications, favouring layered protection over reliance on a single line of defence. The context differs from network security, so the application here is analogical, but the logic transfers: a perimeter is one layer, and the error was to treat it as the only one. ZTA, with identity checks, segmentation and per-request authorisation, is better understood as re-implementing layering at finer granularity, with enforcement moved closer to resources (Rose et al., 2020). This reframing explains why ZTA's gains depend on completeness: an architecture that retains implicit trust in some segments reproduces a perimeter in miniature. ZTA is therefore a refinement of an established principle, and its claim to novelty is weaker than its advocates suggest.

## 4. The threat context

Whether ZTA addresses modern threats should be settled by evidence rather than assertion. Verizon Business (2025) reports, in its 2025 Data Breach Investigations Report, that use of stolen credentials stood at 22% and exploitation of vulnerabilities at 20% of initial access vectors. The European Union Agency for Cybersecurity (ENISA) (2025) analysed 4,875 incidents between 1 July 2024 and 30 June 2025. As compilations of observed incidents, both are indicative rather than representative of all enterprises.

These patterns align with ZTA's logic unevenly. Stolen credentials are valuable under a perimeter model precisely because they confer trusted position; under ZTA, authentication alone should not grant broad access, since device state and context are also assessed (Rose et al., 2020). Vulnerability exploitation is more ambiguous: ZTA does not prevent initial exploitation, but 'assume breach' design aims to constrain what follows. The Sunburst compromise illustrates the limits of any architectural answer. Herr et al. (2021) describe a supply-chain compromise delivered through trusted updates and treat it as a failure of strategy rather than of a single control. Whether ZTA would have contained it is counterfactual and cannot be established from these sources. Finally, Zohaib et al. (2024) propose a zero trust VPN framework for remote and hybrid work as protection against contemporary threats. This confirms that dispersed workforces erode the perimeter, although a proposed framework is not evidence of efficacy.

## 5. Evidence for effectiveness

The evidence base is better judged by its strength than its volume. At the stronger end are peer-reviewed surveys. Dhiman et al. (2024) compare Zero Trust approaches and state that they overcome shortcomings of standard network security, and Syed et al. (2022) offer a comprehensive survey of ZTA. He et al. (2022) examine identity authentication, access control and trust assessment, but caution that zero trust remains in its infancy and that enterprises are not fully aware of its advantages and disadvantages. This caveat matters because it qualifies enthusiasm within the same literature that supplies the favourable conclusions.

Evidence for specific technical controls is weaker. Aiello (2025) identifies identity verification, microsegmentation, encryption, analytics and orchestration as key controls and proposes a four-tier maturity model, but this is a single-author arXiv preprint that has not been peer reviewed, so it should be treated as hypothesis rather than finding. Practitioner texts such as Rais et al. (2024), a book on building secure systems in untrusted networks, indicate an implementation literature but not measured effectiveness. The most persuasive demonstration of feasibility at scale is BeyondCorp, Google's deployment (Ward and Beyer, 2014). Yet it is a self-reported account by the adopting organisation, concerns one enterprise whose circumstances may not generalise, and predates the formal NIST model.

Taken together, the abstracts of these sources describe analysis and comparison rather than measured reductions in breach rates, so a controlled before-and-after comparison appears absent from this evidence base; full-text review would be needed to confirm this. ZTA's superiority is therefore well supported in principle and architectural argument, but only weakly supported by outcome data.

## 6. Limitations, critique and the cost of adoption

The strongest critique is theoretical. Gligor (2022), in a university technical report rather than a journal article, argues that zero trust is unachievable in any enterprise network and that NIST's architectures cannot counter many common attacks and are not penetration resistant. Because the claim targets NIST's architectures, it bears on that standard's realisation of the constructs; whether it also condemns the underlying principles is a separate question that the abstract does not settle. Mushtaq et al. (2025) reach a convergent conclusion by a different method: their systematic review of 74 peer-reviewed articles finds that no single implementation satisfies all core cybersecurity dimensions and that no approach yet achieves a fully comprehensive Zero Trust system. Convergence between an analytical argument and a literature review strengthens the claim that complete ZTA is at present unattained, although neither measures how much protection partial implementations provide.

Organisational evidence suggests why. Pigola and Meirelles (2025), using 27 interviews and a survey of 267 experts, find that security culture and investment influence implementation, and that leadership, cross-functional collaboration and legacy readiness are important. This is the most direct empirical evidence reviewed here, though the abstract does not permit judgement of how representative the sample is. Gambo and Almulhem (2025), in a systematic review available only as an arXiv preprint and therefore not peer reviewed, report a taxonomy and adoption barriers; their work corroborates the other findings but should not carry independent weight.

These findings expose a paradox central to the thesis. If ZTA's effectiveness depends on comprehensive implementation (section 3), and comprehensive implementation is both costly and, on Gligor's view, unachievable, realised effectiveness will be partial. The limitations are of two kinds. Unachievability would be a flaw in theory, since it concerns design limits; cost, culture and legacy dependence are flaws in practice. On balance the evidence points to practice as the dominant constraint, because the organisational findings are empirical and mutually consistent, whereas the theoretical claim rests largely on one source. The tension noted in section 2 resolves accordingly: the staged logic of the CISA maturity model (Cybersecurity and Infrastructure Security Agency, 2023) is a more realistic account of adoption than a binary reading of NIST.

## 7. A challenge to the core assumptions: generative AI

Xu et al. (2025) argue, in a survey, that generative-AI-enabled attacks undermine the "verify explicitly" and "assume breach" principles. The mechanisms below are this essay's own reasoning rather than claims drawn from that source. Verification depends on evidence that an adversary can increasingly synthesise or imitate, so confidence in any single verification signal falls. The 'assume breach' principle is strained if attack speed and volume outpace monitoring and response, since containment presupposes that anomalies are detected in time.

This does not overturn the earlier judgement, but it reshapes it. The advantage ZTA holds over perimeter models in credential-based attacks (section 4) weakens if authentication can be spoofed. Least privilege and segmentation, however, do not depend on the quality of verification; they limit what a successfully impersonated identity can reach. Resilience therefore lies more in these structural controls than in authentication, which implies that organisations should weight investment accordingly. This is a reasoned inference, not an established finding.

Xu et al. (2025) also critique ZTA research as empirically under-powered. That observation reinforces section 5: the threat is credible but poorly measured, and the evidence on both sides of the argument remains thin. As a 2025 survey the work is prospective, and its claims await empirical testing.

## 8. Synthesis: how effective is ZTA?

ZTA is substantially more effective than perimeter-only security against the dominant modern threats, because it removes the value of trusted position and limits lateral movement. This conclusion rests on architectural reasoning and peer-reviewed surveys rather than outcome data (section 5). Its effectiveness is conditional on comprehensive implementation, which the evidence suggests few organisations achieve because of cost, culture and legacy systems (section 6), and which Gligor (2022) doubts is achievable at all. Generative AI adds pressure on verification (section 7). The thesis is therefore supported with qualification: ZTA is effective as a direction of travel and in partial form, not as a complete guarantee.

## 9. Conclusion

ZTA is best understood as a rigorous re-implementation of defence in depth and least privilege, not a replacement for them. It is more effective than perimeter security where it is fully applied, but its realised effectiveness is limited by adoption costs, contested achievability and emerging AI-enabled attacks. Better outcome evidence is needed before stronger claims can be justified.

## Reference list

Aiello, S. (2025) *Prescriptive Zero Trust: assessing the impact of zero trust on cyber attack prevention*. arXiv preprint 2508.12953. Available at: https://arxiv.org/abs/2508.12953 (Accessed: 1 December 2026).

Cybersecurity and Infrastructure Security Agency (2023) *Zero Trust Maturity Model, Version 2.0*. Washington, DC: CISA. Available at: https://www.cisa.gov/sites/default/files/2023-04/zero_trust_maturity_model_v2_508.pdf (Accessed: 1 December 2026).

Dhiman, P., Saini, N., Gulzar, Y., Turaev, S., Kaur, A., Nisa, K.U. and Hamid, Y. (2024) 'A review and comparative analysis of relevant approaches of Zero Trust network model', *Sensors*, 24(4), article 1328. doi:10.3390/s24041328. Available at: https://doi.org/10.3390/s24041328 (Accessed: 1 December 2026).

European Union Agency for Cybersecurity (ENISA) (2025) *ENISA Threat Landscape 2025*. Athens: ENISA. Available at: https://www.enisa.europa.eu/publications/enisa-threat-landscape-2025 (Accessed: 1 December 2026).

Gambo, M.L. and Almulhem, A. (2025) *Zero Trust Architecture: a systematic literature review*. arXiv preprint 2503.11659. Available at: https://arxiv.org/abs/2503.11659 (Accessed: 1 December 2026).

Gligor, V.D. (2022) *Zero trust in zero trust?* CMU-CyLab-22-002. Pittsburgh, PA: Carnegie Mellon University CyLab, 17 December 2022. Available at: https://www.cylab.cmu.edu/_files/pdfs/tech_reports/CMUCyLab22002.pdf (Accessed: 1 December 2026).

He, Y., Huang, D., Chen, L., Ni, Y. and Ma, X. (2022) 'A survey on zero trust architecture: challenges and future trends', *Wireless Communications and Mobile Computing*, 2022, article 6476274. doi:10.1155/2022/6476274. Available at: https://doi.org/10.1155/2022/6476274 (Accessed: 1 December 2026).

Herr, T., Loomis, W., Schroeder, E., Scott, S., Handler, S. and Zuo, T. (2021) *Broken trust: lessons from Sunburst*. Washington, DC: Atlantic Council Cyber Statecraft Initiative, 29 March 2021. Available at: https://www.atlanticcouncil.org/in-depth-research-reports/report/broken-trust-lessons-from-sunburst/ (Accessed: 1 December 2026).

Kindervag, J. (2010) *No more chewy centers: introducing the Zero Trust model of information security*. Cambridge, MA: Forrester Research, 14 September 2010. Available at: https://media.paloaltonetworks.com/documents/Forrester-No-More-Chewy-Centers.pdf (Accessed: 1 December 2026).

Mushtaq, S., Mohsin, M. and Mushtaq, M.M. (2025) 'A systematic literature review on the implementation and challenges of Zero Trust Architecture across domains', *Sensors*, 25(19), article 6118. doi:10.3390/s25196118. Available at: https://doi.org/10.3390/s25196118 (Accessed: 1 December 2026).

Pigola, A. and Meirelles, F. de S. (2025) 'Zero Trust in practice: a mixed-methods study under the TOE framework', *Journal of Cybersecurity and Privacy*, 5(4), article 99. doi:10.3390/jcp5040099. Available at: https://doi.org/10.3390/jcp5040099 (Accessed: 1 December 2026).

Rais, R., Morillo, C., Gilman, E. and Barth, D. (2024) *Zero Trust Networks: building secure systems in untrusted networks*. 2nd edn. O'Reilly Media. ISBN 978-1-4920-9659-7. Available at: https://www.oreilly.com/library/view/zero-trust-networks/9781492096580/ (Accessed: 1 December 2026).

Rose, S., Borchert, O., Mitchell, S. and Connelly, S. (2020) *Zero Trust Architecture*. NIST Special Publication 800-207. Gaithersburg, MD: National Institute of Standards and Technology. doi:10.6028/NIST.SP.800-207. Available at: https://csrc.nist.gov/pubs/sp/800/207/final (Accessed: 1 December 2026).

Saltzer, J.H. and Schroeder, M.D. (1975) 'The protection of information in computer systems', *Proceedings of the IEEE*, 63(9), pp. 1278 onwards (end page UNCONFIRMED). Available at: https://web.mit.edu/saltzer/www/publications/protection/ (Accessed: 1 December 2026).

Stytz, M.R. (2004) 'Considering defense in depth for software applications', *IEEE Security & Privacy*, 2(1), pp. 72-75. doi:10.1109/MSECP.2004.1264860. Available at: https://doi.org/10.1109/MSECP.2004.1264860 (Accessed: 1 December 2026).

Syed, N.F., Shah, S.W., Shaghaghi, A., Anwar, A., Baig, Z. and Doss, R. (2022) 'Zero Trust Architecture (ZTA): a comprehensive survey', *IEEE Access*, 10, pp. 57143-57179. doi:10.1109/ACCESS.2022.3174679. Available at: https://doi.org/10.1109/ACCESS.2022.3174679 (Accessed: 1 December 2026).

Verizon Business (2025) *2025 Data Breach Investigations Report*. Verizon. Available at: https://www.verizon.com/business/resources/reports/dbir/ (Accessed: 1 December 2026).

Ward, R. and Beyer, B. (2014) 'BeyondCorp: a new approach to enterprise security', *;login:*, 39(6), pp. 6-11. Available at: https://research.google/pubs/beyondcorp-a-new-approach-to-enterprise-security/ (Accessed: 1 December 2026).

Xu, D., Gondal, I., Yi, X., Susnjak, T., Watters, P. and McIntosh, T.R. (2025) 'The erosion of cybersecurity zero-trust principles through generative AI: a survey on the challenges and future directions', *Journal of Cybersecurity and Privacy*, 5(4), article 87. doi:10.3390/jcp5040087. Available at: https://doi.org/10.3390/jcp5040087 (Accessed: 1 December 2026).

Zohaib, S.M., Sajjad, S.M., Iqbal, Z., Yousaf, M., Haseeb, M. and Muhammad, Z. (2024) 'Zero Trust VPN (ZT-VPN): a systematic literature review and cybersecurity framework for hybrid and remote work', *Information*, 15(11), article 734. doi:10.3390/info15110734. Available at: https://doi.org/10.3390/info15110734 (Accessed: 1 December 2026).

---

## Notes for the student (not part of the essay)

**Word count:** approximately 2,100 to 2,150 words in the essay body (headings included, reference list and this note excluded). I had no word-count tool in this session, so this is a manual section-by-section estimate and could be out by 50 or so. It is near the top of the 1,800 to 2,200 range, so confirm it in Word and trim section 6 or 7 if it is over.

**Sources cited:** all 20 VERIFIED sources (1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 18, 19, 20, 21, 22, 24). None of the REMOVED sources (3, 15, 17, 23, 25) appears.

**[SOURCE NEEDED] gaps:** none are marked in the text, but these points rest on my own reasoning or general knowledge, not on a checked source:
- The NIST component detail in section 2 (policy engine, policy administrator, policy enforcement point) is general knowledge of SP 800-207. The checker read only the abstract, so check it against the standard.
- Least privilege being among Saltzer and Schroeder's principles was not read by the checker, who saw the abstract only. Check it.
- The reading of the CISA model [16] (five pillars, staged maturity) comes from search snippets only. The PDF has not been opened by anyone.
- Rais et al. [13] is cited only for its title and subject (a practitioner book). Check the title page.
- The criticism of the NIST decision point as a critical dependency (section 2), the mechanisms in section 7 and the argument about investment weighting are marked in the text as my own reasoning.
- In-text, I described Kindervag's report as a "commercial analyst publication". Forrester is an analyst firm, but the checker's file does not say this, so check it.

**Source-strength caveats applied:** Gambo and Almulhem [11] and Aiello [12] are described as preprints that are not peer reviewed. Gligor [21] is described as a technical report. Sources [2], [4] and [5] (DOI record only) and [13] and [16] (not opened) support only modest, abstract-level claims. Mushtaq's [9] review date range is not stated. The Verizon figures are attributed to the 2025 DBIR.

**Known reference issues to fix before submission (references were copied exactly, not altered):**
1. Verizon [19]: the URL points to the 2026 landing page, but the figures come from the 2025 report. Cite the 2025 PDF (www.verizon.com/business/resources/reports/2025-dbir-data-breach-investigations-report.pdf).
2. Kindervag [20]: the PDF also names Stephanie Balaouras and Lindsey Coit as authors. Fix the author list in the reference and change the in-text citation to match (for example Kindervag, Balaouras and Coit, 2010).
3. Saltzer and Schroeder [1]: the page range should be 1278-1308. Remove "onwards (end page UNCONFIRMED)".
4. ENISA [18]: state the version used (v1.3 is current, with corrected figures, and a 2026 edition exists). Check that the 4,875 incidents figure matches the version you cite.
5. Also worth checking: Ward and Beyer [22] (the Google listing credits both authors, as the reference does), and the Gambo and Almulhem [11] journal version (J Netw Syst Manage 34, 25, 2026), which no one has opened.
