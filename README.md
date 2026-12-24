# Measuring Reputation Inflation and False Positives with Graph-Based Sybil Detection

**Author:** Okeke Uchenna Kingsley  
**Course:** Trusted AI for Blockchain Systems  
**Status:** synthetic, off-chain research pilot

This repository contains Version 2 of a focused simulation. It measures two outcomes: change in target reputation inflation after graph-based account screening, and the false-positive rate (FPR) among honest accounts. The reputation-only baseline is the ordinary arithmetic mean of ratings. The classifier flags accounts; the study does not implement a blockchain, real identity verification, human review, or an appeal process. See [`docs/REVISION_STATUS.md`](docs/REVISION_STATUS.md).

## Reproduce the analyses

Requires Python 3.10 or later. Version 2 was run with Python 3.13 and scikit-learn 1.6.1; the model dependency is pinned in `requirements.txt`.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/run_experiment.py
python src/summarize.py
python src/plot_results.py
python src/extended_revision_experiments.py
python src/summarize_extended.py
python src/plot_extended.py
python src/make_explanation_example.py
python src/export_datasets.py
python src/independent_sklearn_check.py
python src/verify_paired_network.py
python -m unittest discover -s tests -v
```

The Version 2 analysis fits standardized logistic regression with scikit-learn's LBFGS solver, balanced class weights, L2 regularization, and training-only feature scaling. It selects the operating threshold on validation seeds and freezes it for all test conditions. The alternate scenario uses new seeds and the original full model and threshold without refitting. The earlier `run_experiment.py` and `original_stage4_summary.csv` preserve the initial 100-step custom fit for comparison; the independent check documents that this earlier fit did not converge. Paper-facing Version 2 results come from `extended_revision_experiments.py`. Data-generation and analysis scripts do not access the network.

## Study design

- 1,000 synthetic accounts and a fixed 10,000 directed rating events per network.
- Attacker shares: 5%, 10%, and 20%.
- Training seeds: 0–17; validation seeds: 18–23; original-pattern test seeds: 24–53; independent all-honest control seeds: 54–83; alternate-scenario seeds: 84–113. The six initial pilot seeds 24–29 are included in, and are not independent of, the expanded 24–53 test set.
- Original collusion groups have size 10. The alternate scenario uses groups of 5 and 20, less-bursty attacks, and dense ten-account honest communities. The final model and operating threshold are frozen before this alternate test.
- The full model uses five observed features: reciprocity, local neighbor density, burst concentration, account age, and outgoing-neighbor diversity. Supporting comparisons include age-only, no-age, non-graph, simple-rule, and leave-one-feature-out models.
- Each model threshold is selected on validation data by maximizing pooled F1 under a pooled honest-account FPR ceiling of 5%; ties favor recall and then the higher threshold.
- For each test network, the arithmetic mean without filtering is the reputation-only baseline. Attacked and clean networks share the same underlying honest events and target accounts. The flag set is calculated once from the attacked network and applied to both paired conditions. Inflation reduction is computed per network and then averaged across networks.

## Data and outputs

- `data/synthetic_events.csv.gz` — generated clean and attacked event records for both scenarios.
- `data/synthetic_accounts.csv.gz` — synthetic account ages, simulated quality, and ground-truth labels.
- `data/extended_test_networks.csv` and `data/extended_robustness_networks.csv` — raw network-level results, including the two primary outcomes.
- `data/extended_test_summary.csv`, `data/extended_robustness_summary.csv`, and `data/extended_no_attack_summary.csv` — means, SDs, ranges, 95% intervals, and target counts.
- `data/extended_thresholds.csv`, `data/validation_precision_recall.csv`, and `data/model_coefficients.csv` — validation thresholds, curve data, and fitted coefficients with training-only scaling parameters.
- `data/independent_implementation_check.csv` — custom and library model comparison on the same splits.
- `figures/` — SVGs for validation and primary outcomes.
- `src/independent_sklearn_check.py` — implementation comparison and convergence diagnostics.
- `src/verify_paired_network.py` and `docs/paired_calculation_check.md` — independent paired-outcome recalculation from the archived CSV data.
- `references/references.ris` — an importable bibliography file; it is not itself proof that sources were read.
- `paper/Stage5_Okeke_v2.docx` — the current revised course-paper draft.
- `docs/search_log.md` — dated search record, screening decisions, and remaining institutional database searches.

`src/export_datasets.py` deterministically regenerates the compressed synthetic data. Fixed seeds and matching clean/attacked records are documented in the scripts and paper.

## Public repository

https://github.com/4kingsley/sybil-reputation-pilot

## Historical files

The Version 1 paper, initial custom-model outputs, and original pilot figures remain for context. They use the earlier implementation. Use the Version 2 paper and the `extended_*` outputs for the revised findings. The independent comparison documents why the initial fit was replaced.

## Final submission

- [Final research paper](paper/Stage5_Okeke_Final.docx)
- [Project presentation](paper/Stage7_Okeke_Defense.pptx)
- [Zero-score audit](docs/zero_score_audit.md), with saved counts in [data/zero_score_audit.csv](data/zero_score_audit.csv)

The final paper retains the pinned evaluation snapshot cited in its text. To reproduce the additional zero-score audit, run `python src/check_zero.py` from the repository root. The presentation uses the saved synthetic results.
