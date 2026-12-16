# Source-to-claim notes

The numbers match the Version 2 paper and its RIS export. Verify the full texts and bibliographic details in your reference manager before submission.

| Source | Role in the paper |
|---|---|
| Douceur [1] | Multiple identities can undermine assumptions about independent participants. The simulation assumes attacker labels. |
| SybilGuard and SybilLimit [2, 3] | Social trust graphs provide assumptions about graph mixing and scarce edges between honest and Sybil regions. Rating edges have different properties. |
| Filippas et al. [4] | Studies inflation in marketplace ratings over time. The pilot measures a controlled change in target scores. |
| REV2 [5] | Combines rating networks and behavior to identify fraudulent users. Its real-platform evaluation differs from the paired synthetic outcome. |
| BIRDNEST [6] | Combines rating profiles and temporal evidence and evaluates review fraud on real data. |
| Hoffman et al. [7] and Alvisi et al. [8] | Survey reputation attacks and social-network Sybil defenses, respectively. Their assumptions help define the scope of the simulation. |
| EigenTrust [9] | Aggregates local trust in a distributed scheme. The pilot uses an arithmetic mean. |
| SybilRank [10] and SybilSCAR [11] | Use social graph structure for ranking or propagating information. This study uses directed rating edges. |
| Zheng et al. [12] | Examines dispersed elite Sybil attacks in review networks. The pilot uses generated attacks. |
| NIST AI RMF [13] | Provides general context on validity, transparency and accountability. The simulation does not evaluate governance or appeals. |
| Yu et al. / MRFS [14] | Uses unsupervised bipartite subgraph detection and evaluates user and item detection with F1 on rating datasets with injected fraud. The pilot measures paired score changes and honest-account FPR. |
| Kudo et al. [15] | Evaluate graph convolution against rating-network classifiers using AUC, including newly observed users. Our study measures paired score changes and honest-account FPR. |

The focused comparison is in the related-work text and Table 1. Search coverage and remaining database work are recorded in `search_log.md`.
