# Sybil and collusion detection pilot

**Author:** Okeke Uchenna Kingsley  
**Course:** Trusted AI for Blockchain Systems  
**Status:** synthetic, off-chain research pilot

This repository contains the first paper draft and reproducible artifacts for a synthetic study of an interpretable classifier for coordinated rating behavior. The simulated reputation score is an arithmetic mean. The model flags accounts; the study does not implement a blockchain, real identity verification, human review, or an appeal process. Read [`docs/REVISION_STATUS.md`](docs/REVISION_STATUS.md) for what changed and what remains open.

## Reproduce the analyses

Requires Python 3.10 or later; the revision was run with Python 3.12.3. No third-party Python packages are needed.

From the repository root:

```sh
python3 src/run_experiment.py
python3 src/summarize.py
python3 src/plot_results.py
python3 src/extended_revision_experiments.py
python3 src/summarize_extended.py
python3 src/plot_extended.py
python3 src/make_explanation_example.py
python3 src/export_datasets.py
python3 -m unittest discover -s tests -v
```

The extended run fits the model on the fixed training seeds, chooses thresholds on validation seeds, and evaluates on new held-out seeds. The alternate scenario uses additional new seeds and the original full model/threshold without refitting. Each data file records the seed and condition. Scripts do not access the network.

## Study design

- 1,000 synthetic accounts and a fixed 10,000 directed rating events per network.
- Attacker shares: 5%, 10%, and 20%.
- Training seeds: 0–17; validation seeds: 18–23; original-pattern test seeds: 24–53; all-honest control seeds: 24–53; alternate robustness seeds: 84–113.
- Original collusion groups have size 10. The alternate scenario uses group sizes 5 and 20, less-bursty attack ratings, and dense ten-account honest communities. The full model and operating threshold are frozen before this alternate test.
- The full logistic model uses five observed features: reciprocity, local neighbor density, burst concentration, account age, and outgoing-neighbor diversity. Comparisons include age-only, no-age, non-graph, a simple rule score, and five separately retrained leave-one-feature-out models.
- Each model's threshold is chosen on validation data by maximizing pooled F1 under a pooled honest-account FPR ceiling of 5%; ties favor recall and then the higher threshold.
- Inflation reduction is calculated for each network from paired attacked and clean target scores, then averaged across networks. See the paper and scripts for formulas and missing-score handling.

## Data and outputs

- `data/synthetic_events.csv.gz` — generated clean and attacked held-out event records for both scenarios.
- `data/synthetic_accounts.csv.gz` — synthetic account ages, simulated quality, and ground-truth labels for those conditions.
- `data/extended_test_networks.csv` and `data/extended_robustness_networks.csv` — raw network-level metric rows, including confusion counts and outcome/harm metrics.
- `data/extended_test_summary.csv`, `data/extended_robustness_summary.csv`, and `data/extended_no_attack_summary.csv` — mean, SD, range, 95% intervals, and criteria counts where applicable.
- `data/extended_confusion_summary.csv` and `data/extended_robustness_confusion_summary.csv` — per-condition confusion-matrix counts.
- `data/validation_precision_recall.csv` and `data/extended_thresholds.csv` — validation curve data and frozen operating thresholds.
- `data/model_coefficients.csv` and `data/illustrative_explanations.csv` — standardized coefficients and example-level logit contributions for one true positive and one honest dense-community false positive.
- `figures/` — SVGs for the initial pilot and extended validation/results.
- `paper/Stage5_Okeke_v1.docx` — the current first draft.
- `references/references.ris` — an importable bibliography file for a reference manager; it is not itself proof of a Zotero/Mendeley library or source reading.

`src/export_datasets.py` deterministically regenerates the compressed data. Clean records are saved once per seed and scenario and matched by the common seed to each attacked condition; attacked events retain the original fixed event budget.

## Public repository

https://github.com/4kingsley/sybil-reputation-pilot

See [`docs/REVIEW_RESPONSE.md`](docs/REVIEW_RESPONSE.md), [`docs/search_log.md`](docs/search_log.md), and [`docs/source_to_claim_notes.md`](docs/source_to_claim_notes.md). The remaining student tasks are to perform institutional database searches, read and organize the sources in a reference manager, and fill the marked UDC/contact fields if required. Independent model validation and a system architecture diagram also remain open.
