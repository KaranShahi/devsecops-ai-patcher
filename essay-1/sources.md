# Sources for essay-1: critically evaluate Zero Trust Architecture (ZTA) for enterprise networks

Access date for all links: 1 December 2026. 25 sources listed.

## IMPORTANT: verification status (read first)

WebFetch could not open ANY host this session. doi.org, www.mdpi.com, www.usenix.org, www.cylab.cmu.edu and arxiv.org all returned ENOTFOUND (outside the session's allowed network domains). No Bash/curl tool was available. So NO link below was opened directly. Every source is marked "UNOPENED" and was checked only through WebSearch result summaries (publisher, DOAJ, PMC, Crossref, NIST, Google Research, library and repository records). I did not read any full text. "Search-confirmed" means the title, authors, venue and year matched in those results. Details I could not confirm are flagged inline as "UNCONFIRMED". Before citing, open each link yourself and check the details. The hosts above need to be allowed in the session's network settings for me to open them.

Changes from the earlier list: the two removed sources are not reused as before. NIST SP 1800-35 stays out (author list still unresolved). NIST SP 800-207A is reinstated (no. 17) because this session's search results show NIST's own title is "...in Multi-Location Environments" (title corrected from "Multi-Cloud"); authors and DOI also matched in those results.

Gap coverage: defence in depth / perimeter theory (1, 2, 14, 21); cost and organisational/human factors (3, 10, 12, 20); critiques of Zero Trust (4, 11, 23); case studies (22, 24, 25, 16).

## Peer-reviewed (journals and conference papers)

1. Saltzer, J.H. and Schroeder, M.D. (1975) 'The protection of information in computer systems', *Proceedings of the IEEE*, 63(9), pp. 1278 onwards (end page UNCONFIRMED). Available at: https://web.mit.edu/saltzer/www/publications/protection/ (Accessed: 1 December 2026).
   - Type: peer-reviewed (seminal journal paper). UNOPENED; search results confirmed authors, Proceedings of the IEEE, September 1975, vol. 63 no. 9, start page 1278 (MIT, Wisconsin and UW hosted copies).
   - Relevance: Foundational design principles (e.g. least privilege, complete mediation, fail-safe defaults). Supports the theory section: ZTA as a re-expression of classic protection principles.

2. Stytz, M.R. (2004) 'Considering defense in depth for software applications', *IEEE Security & Privacy*, 2(1), pp. 72-75. doi:10.1109/MSECP.2004.1264860. Available at: https://doi.org/10.1109/MSECP.2004.1264860 (Accessed: 1 December 2026).
   - Type: peer-reviewed (magazine/journal article). UNOPENED; confirmed via a Crossref API record in search results (title, volume, issue, pages, DOI).
   - Relevance: Argues defence in depth should be tested for resilience and cost-effectiveness against a single line of defence. Supports the perimeter and layered-defence theory comparison with ZTA.

3. Buck, C., Olenberger, C., Schweizer, A., Voelter, F. and Eymann, T. (2021) 'Never trust, always verify: a multivocal literature review on current knowledge and research gaps of zero-trust', *Computers & Security*, article 102436 (volume UNCONFIRMED). doi:10.1016/j.cose.2021.102436. Available at: https://doi.org/10.1016/j.cose.2021.102436 (Accessed: 1 December 2026).
   - Type: peer-reviewed (journal, multivocal review). UNOPENED; authors, year and DOI confirmed via Fraunhofer repository and dblp results. Check the exact spelling of "Voelter" (Völter) against the publisher page.
   - Relevance: Finds economic analyses and user-related studies neglected by academia and practice. Supports the cost and human-factors gap in the critical evaluation.

4. He, Y., Huang, D., Chen, L., Ni, Y. and Ma, X. (2022) 'A survey on zero trust architecture: challenges and future trends', *Wireless Communications and Mobile Computing*, 2022, article 6476274. doi:10.1155/2022/6476274. Available at: https://doi.org/10.1155/2022/6476274 (Accessed: 1 December 2026).
   - Type: peer-reviewed (journal survey). UNOPENED; confirmed via British Library catalogue and a Crossref-based reference listing in search results.
   - Relevance: Analyses identity authentication, access control and trust assessment, and notes limited enterprise awareness of advantages and drawbacks. Supports critical evaluation of ZTA components.

5. Syed, N.F., Shah, S.W., Shaghaghi, A., Anwar, A., Baig, Z. and Doss, R. (2022) 'Zero Trust Architecture (ZTA): a comprehensive survey', *IEEE Access*, 10, pp. 57143-57179. doi:10.1109/ACCESS.2022.3174679. Available at: https://doi.org/10.1109/ACCESS.2022.3174679 (Accessed: 1 December 2026).
   - Type: peer-reviewed (journal survey). UNOPENED; search-confirmed (DOAJ, IEEE Xplore listing, Deakin repository) in the earlier check and again this session.
   - Relevance: Covers ZTA principles, micro-segmentation, SDP and open challenges. Supports knowledge and understanding of the architecture.

6. Dhiman, P., Saini, N., Gulzar, Y., Turaev, S., Kaur, A., Nisa, K.U. and Hamid, Y. (2024) 'A review and comparative analysis of relevant approaches of Zero Trust network model', *Sensors*, 24(4), article 1328. doi:10.3390/s24041328. Available at: https://doi.org/10.3390/s24041328 (Accessed: 1 December 2026).
   - Type: peer-reviewed (journal review). UNOPENED; search-confirmed (MDPI, PMC10892953, DOAJ, dblp).
   - Relevance: Compares ZT approaches and contrasts them with conventional perimeter models. Supports the comparison of ZTA with traditional network security.

7. Zohaib, S.M., Sajjad, S.M., Iqbal, Z., Yousaf, M., Haseeb, M. and Muhammad, Z. (2024) 'Zero Trust VPN (ZT-VPN): a systematic literature review and cybersecurity framework for hybrid and remote work', *Information*, 15(11), article 734. doi:10.3390/info15110734. Available at: https://doi.org/10.3390/info15110734 (Accessed: 1 December 2026).
   - Type: peer-reviewed (journal, systematic review). UNOPENED; search-confirmed (DOAJ, Crossref/OpenAlex, MDPI).
   - Relevance: Applies zero trust to replacing VPN-based remote access. Supports effectiveness against modern threats (remote and hybrid work).

8. Xu, D., Gondal, I., Yi, X., Susnjak, T., Watters, P. and McIntosh, T.R. (2025) 'The erosion of cybersecurity zero-trust principles through generative AI: a survey on the challenges and future directions', *Journal of Cybersecurity and Privacy*, 5(4), article 87. doi:10.3390/jcp5040087. Available at: https://doi.org/10.3390/jcp5040087 (Accessed: 1 December 2026).
   - Type: peer-reviewed (journal survey). UNOPENED; search-confirmed (MDPI, Massey repository).
   - Relevance: Argues generative AI undermines "verify explicitly" and "assume breach". Supports the modern-threats and limits-of-ZTA evaluation.

9. Mushtaq, S., Mohsin, M. and Mushtaq, M.M. (2025) 'A systematic literature review on the implementation and challenges of Zero Trust Architecture across domains', *Sensors*, 25(19), article 6118. doi:10.3390/s25196118. Available at: https://doi.org/10.3390/s25196118 (Accessed: 1 December 2026).
   - Type: peer-reviewed (journal, systematic review). UNOPENED; search-confirmed (MDPI, PMC12526847). Do not state the review's date range without checking the full text (MDPI and PMC differ).
   - Relevance: Finds no single implementation meets all security dimensions; reports gaps. Supports the limitations and critical evaluation section.

10. Pigola, A. and Meirelles, F. de S. (2025) 'Zero Trust in practice: a mixed-methods study under the TOE framework', *Journal of Cybersecurity and Privacy*, 5(4), article 99. doi:10.3390/jcp5040099. Available at: https://doi.org/10.3390/jcp5040099 (Accessed: 1 December 2026).
    - Type: peer-reviewed (journal, empirical mixed methods). UNOPENED; search-confirmed (MDPI record: 27 interviews and a survey of 267 experts). I did not see its findings, only the design, so do not cite specific results without reading it.
    - Relevance: Empirical study of ZT adoption through technology, organisation and environment factors. Supports the organisational, cultural and cost-of-adoption discussion.

## Preprints (not peer-reviewed)

11. Gambo, M.L. and Almulhem, A. (2025) *Zero Trust Architecture: a systematic literature review*. arXiv preprint 2503.11659. Available at: https://arxiv.org/abs/2503.11659 (Accessed: 1 December 2026).
    - Type: preprint. UNOPENED; search-confirmed (arXiv v1/v2, KFUPM repository). A journal version may exist (earlier notes cite a Springer DOI, 10.1007/s10922-025-09998-x, not opened); cite the journal version instead if you can confirm it.
    - Relevance: PRISMA review (2016-2025) with a taxonomy and adoption challenges. Supports the structure of the critical analysis.

12. Aiello, S. (2025) *Prescriptive Zero Trust: assessing the impact of zero trust on cyber attack prevention*. arXiv preprint 2508.12953. Available at: https://arxiv.org/abs/2508.12953 (Accessed: 1 December 2026).
    - Type: preprint (derived from a 2024 Dakota State University master's thesis). UNOPENED; author, title and date (18 August 2025) from search results.
    - Relevance: Proposes key technical controls and a four-tier transformation model, assessing impact on attack prevention. Supports effectiveness and implementation-cost evaluation. Treat claims cautiously (single author, not peer-reviewed).

## Books

13. Rais, R., Morillo, C., Gilman, E. and Barth, D. (2024) *Zero Trust Networks: building secure systems in untrusted networks*. 2nd edn. O'Reilly Media. ISBN 978-1-4920-9659-7. Available at: https://www.oreilly.com/library/view/zero-trust-networks/9781492096580/ (Accessed: 1 December 2026).
    - Type: book. UNOPENED; authors, edition, February 2024 date and ISBNs from search results (print ISBN from retailer and library records; O'Reilly page lists the ebook ISBN 9781492096580). Place of publication UNCONFIRMED.
    - Relevance: Practitioner text on zero trust design, including migration and the removal of the trusted internal network. Supports knowledge and understanding and implementation practicalities.

## Standards and official guidance

14. Rose, S., Borchert, O., Mitchell, S. and Connelly, S. (2020) *Zero Trust Architecture*. NIST Special Publication 800-207. Gaithersburg, MD: National Institute of Standards and Technology. doi:10.6028/NIST.SP.800-207. Available at: https://csrc.nist.gov/pubs/sp/800/207/final (Accessed: 1 December 2026).
    - Type: standard. UNOPENED; search-confirmed (csrc.nist.gov, NIST PDF listing).
    - Relevance: Reference definition of ZTA, its tenets and logical components; frames the shift from static network perimeters. Supports the core theory and the perimeter versus ZTA comparison.

15. National Cyber Security Centre (n.d.) *Zero trust architecture design principles*. London: NCSC. Available at: https://www.ncsc.gov.uk/collection/zero-trust/architecture-design-principles (Accessed: 1 December 2026).
    - Type: official guidance (UK). UNOPENED; the eight principles and the advice to keep traditional controls during transition are from search results. Publication date UNCONFIRMED, hence (n.d.); check the page.
    - Relevance: UK government view of ZTA, including the advice to retain existing controls while migrating. Supports the UK context and the complement-versus-replace (defence in depth) argument.

16. Cybersecurity and Infrastructure Security Agency (2023) *Zero Trust Maturity Model, Version 2.0*. Washington, DC: CISA. Available at: https://www.cisa.gov/sites/default/files/2023-04/zero_trust_maturity_model_v2_508.pdf (Accessed: 1 December 2026).
    - Type: official guidance (maturity model). UNOPENED; cover date April 2023 and release 11 April 2023 per search results. Note the document's own revision history shows a March 2022 entry for v2.0; use the cover date. The earlier check found cisa.gov returning 403 to curl.
    - Relevance: Five pillars (identity, devices, network, data, applications) and maturity stages. Supports evaluating how effectively ZTA can be measured and staged in practice.

17. Chandramouli, R. and Butcher, Z. (2023) *A Zero Trust Architecture model for access control in cloud-native applications in multi-location environments*. NIST Special Publication 800-207A. Gaithersburg, MD: National Institute of Standards and Technology. doi:10.6028/NIST.SP.800-207A. Available at: https://csrc.nist.gov/pubs/sp/800/207/a/final (Accessed: 1 December 2026).
    - Type: standard. UNOPENED; title, authors, DOI and approval date (8 September 2023) matched in NIST CSRC and nvlpubs search results this session.
    - Relevance: Extends ZTA to cloud-native, multi-location access control. Supports discussion of modern enterprise (cloud and hybrid) environments.

## Reports (industry, agency, think-tank and practitioner; not peer-reviewed)

18. European Union Agency for Cybersecurity (ENISA) (2025) *ENISA Threat Landscape 2025*. Athens: ENISA. Available at: https://www.enisa.europa.eu/publications/enisa-threat-landscape-2025 (Accessed: 1 December 2026).
    - Type: report. UNOPENED; search-confirmed in the earlier check (1 October 2025; versions 1.2 and 1.3 exist, so state which PDF you used).
    - Relevance: Current threat evidence to test how well ZTA addresses real threats. Supports the modern-threats framing.

19. Verizon Business (2025) *2025 Data Breach Investigations Report*. Verizon. Available at: https://www.verizon.com/business/resources/reports/dbir/ (Accessed: 1 December 2026).
    - Type: report (industry). UNOPENED. Search results gave Verizon as publisher and April 2025 release, and reported (secondhand) credentials at 22% and vulnerability exploitation at 20% of initial access vectors. I could not check those figures in the primary report; confirm before quoting.
    - Relevance: Breach statistics on initial access (credentials, exploited edge devices, third parties). Supports evidence on which threats ZTA does and does not address.

20. Kindervag, J. (2010) *No more chewy centers: introducing the Zero Trust model of information security*. Cambridge, MA: Forrester Research, 14 September 2010. Available at: https://media.paloaltonetworks.com/documents/Forrester-No-More-Chewy-Centers.pdf (Accessed: 1 December 2026).
    - Type: report (analyst, seminal). UNOPENED; title, author and date from search results. The link is a vendor-hosted copy of a paywalled Forrester report; place of publication UNCONFIRMED.
    - Relevance: Origin of the Zero Trust term; argues the perimeter "chewy centre" model is broken for insider and targeted threats. Supports the perimeter-security theory and the origin of the concept.

21. Gligor, V.D. (2022) *Zero trust in zero trust?* CMU-CyLab-22-002. Pittsburgh, PA: Carnegie Mellon University CyLab, 17 December 2022. Available at: https://www.cylab.cmu.edu/_files/pdfs/tech_reports/CMUCyLab22002.pdf (Accessed: 1 December 2026).
    - Type: report (university technical report, not peer-reviewed). UNOPENED; title, author, number and date from search results. Title punctuation (question mark) as shown in search summaries; verify.
    - Relevance: Argues zero trust is unachievable in any enterprise network and that NIST's ZTAs are not penetration resistant. Key theoretical critique for the evaluation section.

22. Ward, R. and Beyer, B. (2014) 'BeyondCorp: a new approach to enterprise security', *;login:*, 39(6), pp. 6-11. Available at: https://research.google/pubs/beyondcorp-a-new-approach-to-enterprise-security/ (Accessed: 1 December 2026).
    - Type: practitioner magazine article (USENIX ;login:, not peer-reviewed). UNOPENED; authors, issue, pages confirmed via Google Research and USENIX listings in search results.
    - Relevance: Google's case study of dropping the privileged corporate network for device- and user-based access. Supports the case-study evidence of ZTA in practice.

23. Gonçalves, G., O'Malley, K. and Saltonstall, M. (2023) 'BeyondCorp and the long tail of Zero Trust', *;login: Online*, 5 June 2023. Available at: https://www.usenix.org/publications/loginonline/beyondcorp-and-long-tail-zero-trust (Accessed: 1 December 2026).
    - Type: practitioner article (USENIX, not peer-reviewed). UNOPENED; authors and date from search results (search summary said the full author list should be checked on the page). Search summaries said the last 20% of migration took disproportionate effort; verify wording before quoting.
    - Relevance: Google's own account of hard cases in migration (legacy needs, buy-in, tooling). Supports the case-study and adoption-cost critique.

24. Herr, T., Loomis, W., Schroeder, E., Scott, S., Handler, S. and Zuo, T. (2021) *Broken trust: lessons from Sunburst*. Washington, DC: Atlantic Council Cyber Statecraft Initiative, 29 March 2021. Available at: https://www.atlanticcouncil.org/in-depth-research-reports/report/broken-trust-lessons-from-sunburst/ (Accessed: 1 December 2026).
    - Type: report (think-tank). UNOPENED; six authors and date from search results (the PDF spells the last surname "Zuo" on the title page and "Zhou" in one footnote; verify).
    - Relevance: Case study of the SolarWinds/Sunburst supply-chain compromise where trusted software updates were the attack path. Supports the case-study section on what ZTA can and cannot contain.

25. Blount, J. (2021) *Testimony of Joseph Blount, President and CEO, Colonial Pipeline Company*. Hearing before the US Senate Committee on Homeland Security and Governmental Affairs, 8 June 2021. Available at: https://www.hsgac.senate.gov/imo/media/doc/Testimony-Blount-2021-06-08.pdf (Accessed: 1 December 2026).
    - Type: report (primary-source congressional testimony). UNOPENED; search results said the VPN had no multifactor authentication, was a legacy account the IT team did not know about, and that the hearing was on 8 June 2021. Check the PDF's exact title wording.
    - Relevance: Primary evidence for the Colonial Pipeline case: single-factor legacy VPN access. Supports the case-study argument that identity-centric ZT controls address real breaches (note: commentary linking ZT to this attack, e.g. from Forrester, is analyst opinion).

## Summary
25 sources: 10 peer-reviewed (1-10), 2 preprints (11-12), 1 book (13), 4 standards/official guidance (14-17), 8 reports (18-25, of which 22-23 are practitioner magazine articles and 25 is testimony). All 25 are UNOPENED. All 25 were search-confirmed only.

## Not used
- NIST SP 1800-35 (high-level document): author list and DOI still unconfirmed from the earlier check; excluded.
- "Beyond the Buzzword" (ACM CCS, CISPA listing, 27 interviews): relevant to human factors but I could not find the author names, so excluded.
- Ganiyu preprint on ZTA social consequences (arXiv 2504.14601): author name form could not be confirmed (search gave "Ganiyu Oladimeji"), so excluded.
- Vendor and trade articles (Forrester/Xage Colonial blogs, Gartner via VentureBeat, ISACA, Twingate): vendor or commentary, not used.
