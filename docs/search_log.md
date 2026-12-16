# Focused literature search log

Search date 16 December 2026. The review focuses on reputation inflation and graph or behavioral screening in rating networks.

## Searches completed

| Search interface | Query | Decision and reason |
|---|---|---|
| Open web academic search | `"reputation inflation" Sybil attack rating systems graph` | Kept Filippas et al. because they measure rating inflation over time. The author page and MIT record identify the published article. |
| Open web academic search | `REV2 Fraudulent User Prediction in Rating Platforms WSDM 2018 authors DOI` | Kept REV2 because it uses rating networks and behavioral information to identify fraudulent users. The Stanford author page and paper provide the citation and evaluation details. |
| Open web academic search | `BIRDNEST Bayesian Inference Ratings-Fraud Detection SDM 2016 DOI Hooi Shah Beutel` | Kept BIRDNEST because it combines rating profiles and timing. The SIAM proceedings record provides the citation and evaluation description. |
| Open web academic search, including indexed DBLP records | `"REV2: Fraudulent User Prediction in Rating Platforms" DOI` and `"Structure-Based Sybil Detection in Social Networks via Local Rule-Based Propagation" DOI` | Kept REV2 and SybilSCAR. The DBLP and university records helped check the published details. SybilSCAR provides a social-graph comparison. |
| Open web academic search | `site:ndss-symposium.org "Smoke Screener or Straight Shooter" authors` | Kept the NDSS study because it examines dispersed review-network attacks. |
| Open web search restricted to DBLP records | `site:dblp.org/rec "rating fraud" graph detection`, `site:dblp.org/rec "reputation inflation" ratings`, and `site:dblp.org/rec "fraudulent user" rating network` | Kept Yu et al. MRFS because it directly studies fraud in bipartite rating graphs. Opened the author-hosted paper to compare its injected-fraud datasets, F1 outcomes, and baselines with this study. Other hits were screened for relevance. |
| Open web academic search | `site:usenix.org "Aiding the Detection of Fake Accounts"` | Kept SybilRank for its social-graph setting and deployment comparison. The USENIX proceedings record was opened. |

The selected comparison also uses foundational Sybil, reputation, and trust papers and the NIST framework for context. The bibliography contains 14 records. Two candidate sources were excluded because their publisher metadata could not be verified reliably.

## Additional focused search, 16 December 2026

The interface was web search over publicly indexed scholarly records and publisher pages. The DBLP-indexed query below searched indexed DBLP pages. Direct subscription-database searches were not performed. Search engines do not provide a reliable total screening count, so no database-wide counts are claimed.

| Interface | Exact query | Decision |
|---|---|---|
| Web search, IEEE-indexed pages | `site:ieeexplore.ieee.org rating network sybil detection reputation inflation graph` | Reviewed IEEE results. Excluded mobile-network and physical-layer studies because their outcomes do not measure rating inflation or screening in rating networks. |
| Web search, DBLP-indexed pages | `site:dblp.org graph rating network fraudulent users REV2 BIRDNEST` | Kept REV2 and BIRDNEST for graph or rating-based fraud screening. The indexed ASONAM record also led to Kudo et al. |
| Web search | `"reputation inflation" online ratings empirical study marketplace Filippas ratings inflation` | Kept Filippas et al. for decomposing rating changes over time. Identified Janssen and Ribar as a related contextual study of inflation. |
| Web search | `"rating networks" "fraudulent user" graph detection ratings fraud REV2 BIRDNEST` | Kept Kudo et al. after opening the Springer full text. Their graph model is a direct comparison for rating-network screening. |
| Web search | `"rating" "fraud" "bipartite" graph detection rating manipulation review network reputation inflation` | Kept MRFS for user and item detection in rating graphs. Excluded non-rating fraud applications. |
| Web search, ACM-indexed pages | `site:dl.acm.org "rating platforms" fraudulent user prediction graph ratings` | Checked related records against publisher or author pages. Retained REV2. |

### Full-text comparison and decisions

- **Filippas, Horton and Golden (2022)**, [published article](https://doi.org/10.1287/mksc.2022.1350). The author-hosted article uses marketplace feedback over time and separates changes in satisfaction from inflation. Our synthetic experiment measures score changes under simulated manipulation and the fraction of honest accounts flagged.
- **Kudo, Nishiguchi and Toriumi (2020)**, [Springer full text](https://doi.org/10.1007/s13278-020-00697-w). The article evaluates graph convolution on rating networks against REV2 and other models using AUC, including a setting with newly observed users. We use a logistic screening model and report paired inflation reduction and honest-account FPR. Added as reference 15.
- **Janssen and Ribar (2025)**, [Cambridge full text](https://doi.org/10.1017/jwe.2025.10090). The study compares numerical ratings with predictions from review text on Vivino. It is relevant context for inflation, but was excluded from the core graph-screening comparison because it does not test the proposed Sybil screening intervention.
- **MRFS (2024)**, [published record](https://doi.org/10.1109/TCSS.2022.3233821). Kept for its bipartite rating graph and user/item detection evaluation. Its detection outcomes differ from our paired score-change outcome.

The retained records are in `references/references.ris`. Import into Zotero, merge duplicates, and read the selected full texts. If the instructor specifically expects a native database search, run the queries below in an accessible academic database and record the actual results.

### Suggested native database queries

1. `("reputation inflation" OR "rating inflation") AND (ratings OR reviews)`
2. `(Sybil OR collusion OR "fraudulent user") AND (rating OR review) AND (graph OR network)`

Record the database, date, exact syntax, results screened, retained studies and reasons. These suggested searches have not been recorded as completed.
