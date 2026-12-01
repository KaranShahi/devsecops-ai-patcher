# Sources for essay-1: critically evaluate Zero Trust Architecture (ZTA) for enterprise networks

Access date for all links: 1 December 2026. 10 of 10 sources found. Each was opened this session (by curl through the proxy, because WebFetch could not resolve hosts). Exceptions are flagged in the notes.

Notes on verification:
- IEEE Xplore returned a bot-challenge page (HTTP 202), so source 1 was checked through its DOAJ record (doaj.org API), which gave title, authors, year, volume and pages.
- Source 6 is the arXiv preprint. The arXiv page names a journal DOI (10.1007/s10922-025-09998-x), but the Springer page returned a client challenge, so I could not open it. Check the journal version before citing it as peer-reviewed.
- CISA, ScienceDirect, ACM and the Hindawi/Elsevier DOI targets returned 403 and were not used.

## Peer-reviewed (journals and conference papers)

1. Syed, N.F., Shah, S.W., Shaghaghi, A., Anwar, A., Baig, Z. and Doss, R. (2022) 'Zero Trust Architecture (ZTA): a comprehensive survey', *IEEE Access*, 10, pp. 57143-57179. doi:10.1109/ACCESS.2022.3174679. Available at: https://doi.org/10.1109/ACCESS.2022.3174679 (Accessed: 1 December 2026).
   - Type: peer-reviewed (journal survey). Checked via DOAJ record https://doaj.org/article/431390b698d84859b2c2979ee732804d, which opened; IEEE page gave a bot challenge.
   - Relevance: Surveys ZTA concepts, components and open problems. Supports the knowledge and understanding section (principles and context).

2. Mushtaq, S., Mohsin, M. and Mushtaq, M.M. (2025) 'A systematic literature review on the implementation and challenges of Zero Trust Architecture across domains', *Sensors*, 25(19), article 6118. doi:10.3390/s25196118. Available at: https://www.mdpi.com/1424-8220/25/19/6118 (Accessed: 1 December 2026).
   - Type: peer-reviewed (journal, systematic review).
   - Relevance: Recent evidence on implementation barriers and compliance across domains. Supports the limitations and critical evaluation section.

3. Dhiman, P., Saini, N., Gulzar, Y., Turaev, S., Kaur, A., Nisa, K.U. and Hamid, Y. (2024) 'A review and comparative analysis of relevant approaches of Zero Trust network model', *Sensors*, 24(4), article 1328. doi:10.3390/s24041328. Available at: https://www.mdpi.com/1424-8220/24/4/1328 (Accessed: 1 December 2026).
   - Type: peer-reviewed (journal review).
   - Relevance: Compares ZT network approaches (authentication, cloud, blockchain). Supports the comparison of ZTA approaches and their trade-offs.

4. Zohaib, S.M., Sajjad, S.M., Iqbal, Z., Yousaf, M., Haseeb, M. and Muhammad, Z. (2024) 'Zero Trust VPN (ZT-VPN): a systematic literature review and cybersecurity framework for hybrid and remote work', *Information*, 15(11), article 734. doi:10.3390/info15110734. Available at: https://doi.org/10.3390/info15110734 (Accessed: 1 December 2026).
   - Type: peer-reviewed (journal, systematic review).
   - Relevance: Applies zero trust to replacing VPN-based remote access. Supports the effectiveness argument against modern threats (remote and hybrid work).

5. Xu, D., Gondal, I., Yi, X., Susnjak, T., Watters, P. and McIntosh, T.R. (2025) 'The erosion of cybersecurity zero-trust principles through generative AI: a survey on the challenges and future directions', *Journal of Cybersecurity and Privacy*, 5(4), article 87. doi:10.3390/jcp5040087. Available at: https://doi.org/10.3390/jcp5040087 (Accessed: 1 December 2026).
   - Type: peer-reviewed (journal survey).
   - Relevance: Argues generative AI threats can undermine zero trust assumptions. Supports the "modern cyber threats" and competing views part of the evaluation.

## Preprint

6. Gambo, M.L. and Almulhem, A. (2025) *Zero Trust Architecture: a systematic literature review*. arXiv preprint 2503.11659. Available at: https://arxiv.org/abs/2503.11659 (Accessed: 1 December 2026).
   - Type: preprint (arXiv page opened; the metadata lists a later journal version, doi:10.1007/s10922-025-09998-x, which I could not open).
   - Relevance: PRISMA review of ZTA research 2016-2025 with a taxonomy and a critical look at adoption barriers. Supports the structure of the critical analysis.

## Standards

7. Rose, S., Borchert, O., Mitchell, S. and Connelly, S. (2020) *Zero Trust Architecture*. NIST Special Publication 800-207. Gaithersburg, MD: National Institute of Standards and Technology. doi:10.6028/NIST.SP.800-207. Available at: https://csrc.nist.gov/pubs/sp/800/207/final (Accessed: 1 December 2026).
   - Type: standard.
   - Relevance: The reference definition of ZTA, its tenets and logical components. Supports the knowledge and understanding section.

8. Rose, S., Borchert, O., Kerman, A., Souppaya, M. et al. (2025) *Implementing a Zero Trust Architecture: high-level document*. NIST Special Publication 1800-35. Gaithersburg, MD: National Institute of Standards and Technology. doi:10.6028/NIST.SP.1800-35. Available at: https://csrc.nist.gov/pubs/sp/1800/35/final (Accessed: 1 December 2026).
   - Type: standard (practice guide, published 10 June 2025; the page lists five author entries including "et al.").
   - Relevance: Practical implementation guidance covering ICAM, microsegmentation, SASE and SDP. Supports the practical effectiveness and implementation section.

9. Chandramouli, R. and Butcher, Z. (2023) *A Zero Trust Architecture model for access control in cloud-native applications in multi-cloud environments*. NIST Special Publication 800-207A. Gaithersburg, MD: National Institute of Standards and Technology. doi:10.6028/NIST.SP.800-207A. Available at: https://csrc.nist.gov/pubs/sp/800/207/a/final (Accessed: 1 December 2026).
   - Type: standard.
   - Relevance: Extends ZTA to cloud-native and multi-cloud access control. Supports discussion of modern enterprise (cloud) environments.

## Report

10. European Union Agency for Cybersecurity (ENISA) (2025) *ENISA Threat Landscape 2025*. Athens: ENISA. Available at: https://www.enisa.europa.eu/publications/enisa-threat-landscape-2025 (Accessed: 1 December 2026).
    - Type: report (publication date 1 October 2025 per the ENISA page; the page gave no DOI and I did not open the PDF).
    - Relevance: Current threat evidence to test how well ZTA addresses real threats. Supports the "modern cyber threats" framing.

## Not used
- IEEE Proceedings "Is Trust Misplaced? A Zero-Trust Survey" (IEEE page returned a bot challenge, no metadata checked).
- CISA Zero Trust Maturity Model (cisa.gov returned 403).
