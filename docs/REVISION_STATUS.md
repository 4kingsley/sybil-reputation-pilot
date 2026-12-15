# Revision status for the instructor's comments

This version adds a larger reproducible synthetic evaluation and updates the first draft. It remains a **synthetic, off-chain course pilot**. It does not claim to implement a deployed trusted-AI defense or blockchain system. The first draft is not final until the instructor reviews these changes.

## Addressed in the current revision

- **Scope and threat model:** the paper states that the reputation score is an arithmetic mean, the classifier detects account-level patterns, and the simulator has no real identity verification or blockchain. It distinguishes Sybil identities controlled by one adversary from the simulated coordinated rating behavior.
- **Primary and robustness questions:** the primary question is evaluated under the original generator; a separate, independently parameterized less-bursty scenario uses new seeds, dense honest communities, and group sizes 5 and 20. The original model and threshold remain frozen in this alternate test.
- **Paired comparison and metric:** matched clean and attacked networks use the same account ages, honest event records, target set, and event budget. Inflation, adjusted inflation, percentage reduction, zero/no-score treatment, and mean-of-network-ratios are defined in the paper and code.
- **Evaluation scale and baselines:** 30 independent test networks per attacker share are reported for the original scenario; 30 per share and group-size condition for the alternate scenario. Comparisons include age-only, no-age, non-graph, rule-based, and five leave-one-feature-out models, each with a separately selected validation threshold. A separate 30-network all-honest control is included.
- **Pattern-specific results and harms:** separate overt/quieter recall, valid ratings removed, honest rank movement, and accounts with fewer than three ratings are reported. Oracle removal is a ceiling benchmark; half-weighting is a counterfactual, not a validated review policy.
- **Explainability and figures:** standardized coefficients, validation precision-recall data/plot, and one true-positive and one honest false-positive feature-contribution example are included. Results include means, SDs, 95% intervals, ranges, and per-network rows.
- **Reproducibility:** the public repository includes source, scripts, compressed generated event and account datasets, per-network results, exact seed ranges, run commands, figures, a test suite, and the Word draft.
- **Paper formatting:** the abstract, introduction, related work, methods, results, discussion, and conclusion are within the lecturer’s suggested word ranges; references are numbered in first-citation order.
- **Selected citation correction:** the Platt–McBurney author list and DOI metadata were corrected in the bibliography export. A source-to-claim map and search log are present.

## Still open before a final or publication-ready paper

1. Search Scopus, Web of Science, IEEE Xplore, ACM Digital Library, and eLIBRARY using institutional access; record actual dates, queries, inclusion criteria, and results. The present search log discloses that these searches were not completed.
2. Read and verify every cited paper against the publisher copy and import/organize it in Zotero, Mendeley, or another manager. The `.ris` file is importable, but it does not prove that the student has read the sources or that a manager library has been created.
3. Expand recent related work, including robust aggregation and additional 2025–2026 papers where relevant. SybilRank, SybilSCAR, and one 2026 Ethereum study were added after checking primary records; the literature table is still selected rather than comprehensive.
4. Interpret the leave-one-feature-out comparisons cautiously: predictors can be correlated and each ablation has its own validation-selected threshold, so these results are not causal feature effects.
5. Independently validate the custom logistic-regression implementation against a trusted library or a documented hand calculation, and add convergence/optimization diagnostics. No early stopping or convergence test is currently used.
6. Add a precise system architecture and trust-boundary diagram if the course requires one. The paper currently limits its claims to an off-chain simulation and does not model storage, feature computation, model operation, review, or appeals.
7. Replace the marked UDC, postal-address, and phone placeholders using the official template or confirmed university details. Do not guess these fields.

## Reviewer interpretation

The revised results support scenario-specific findings only. The original-pattern results are substantially stronger than results in the alternate less-bursty scenario. No claim is made that the model is robust to real adversaries, that a human-review policy is safe, or that blockchain security has been demonstrated. The instructor's approval is still pending.
