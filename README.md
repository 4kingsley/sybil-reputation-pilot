# Sybil and collusion detection pilot

**Author:** Okeke Uchenna Kingsley  
**Course:** Trusted AI for Blockchain Systems  
**Status:** educational synthetic simulation; not a deployed blockchain defense

This repository reproduces the Stage 4 pilot results reported in the accompanying first paper draft. It contains a standard-library Python simulation, exact per-network held-out results, aggregate tables and confidence intervals, two SVG summary plots, basic invariant tests, a RIS reference export, and a source-to-claim note. The present code does **not** implement the additional baselines, robustness scenarios, human review, or blockchain integration requested in the instructor's annotated feedback. See [`docs/REVISION_STATUS.md`](docs/REVISION_STATUS.md) before interpreting the results.

## Run

Requires Python 3.10 or later; no third-party Python packages are used.

From this repository directory:

```sh
python3 src/run_experiment.py
python3 src/summarize.py
python3 src/plot_results.py
python3 -m unittest discover -s tests -v
```

This takes approximately a minute on a typical laptop and overwrites:

- `data/summary.csv` — means by attacker share, with the mean and sample SD of per-network inflation reduction.
- `data/per_network_results.csv` — one row per held-out network and attacker share, including confusion counts and all score quantities used in the inflation calculation.
- `data/summary_with_ci.csv` — mean, sample SD, range, and 95% Student-t interval for every saved metric, plus the number of networks meeting both thresholds.

The script fixes all seed ranges and model settings in its source. It prints the frozen validation threshold and the aggregate metrics. It does not access the network or use external data.

## Experiment specification

- 1,000 synthetic identities and 10 rating events per identity (10,000 events/network).
- Attacker shares: 5%, 10%, and 20%; colluding groups are formed in groups of ten, with a final smaller group where needed.
- Thirty seeds: 0–17 training, 18–23 validation, 24–29 held-out testing. The same base-seed mechanism supplies the matched no-attack ratings and account ages.
- Logistic regression uses five features: directed-edge reciprocity, local neighbor density, rating-time-bin concentration, account age, and outgoing-neighbor diversity. Feature calculations use observed events and account ages; they do not receive ground-truth labels or colluding-group membership.
- Training-only standardization; class-balanced weighted logistic loss; zero initialization; 100 gradient-descent epochs; initial learning rate 0.16 decayed by `1 / (1 + 0.012 * epoch)`; L2 coefficient 0.001 on feature weights. There is no early-stopping convergence check.
- The validation threshold maximizes pooled F1 subject to pooled honest-user FPR ≤ 5%; ties are resolved by recall, then the larger threshold. The selected threshold is frozen for the six test seeds.
- Reputation is the arithmetic mean of ratings received by selected attack targets. Inflation is attacked mean minus matched clean mean. Per-network reduction is `1 - adjusted_inflation / baseline_inflation`; the table averages these six per-network ratios (mean of ratios). An account flag removes all its ratings in the offline adjusted calculation. Targets with no remaining ratings receive score 0.

## Reproducibility and limitations

The per-network CSV is the raw held-out **metric** output, not a dump of all 10,000 generated events for every simulation. Those events are regenerated deterministically by the script. The reported test sample is six networks per condition, not the 20–30 suggested by the reviewer. It mixes overt and quieter attacker behaviors within a network, so no separate pattern-specific result is claimed. It has no no-attack detector evaluation, age-only baseline, non-ML defense comparison, removal-harm metrics, or unseen-pattern test. The offline blanket-removal calculation is not a tested human-review process. No blockchain ledger, consensus, privacy-preserving computation, or smart contract is implemented.

**Public repository:** https://github.com/4kingsley/sybil-reputation-pilot  
**Frozen pilot snapshot:** tag `v0.1.3-public` (published with this README update). Use the tag link when citing this exact version. The paper draft is included under `paper/` and is also available as a separate Word file for email submission.

## Contents

- `src/run_experiment.py` — complete simulation, model fitting, threshold selection, evaluation and CSV export.
- `src/summarize.py` — computes the per-condition uncertainty summary from per-network rows.
- `src/plot_results.py` — regenerates two SVG plots with network-level 95% intervals.
- `tests/test_simulation.py` — checks basic determinism, event counts, feature bounds, and probability output.
- `data/per_network_results.csv`, `data/summary.csv` — generated outputs (produced by the run command).
- `data/original_stage4_summary.csv` — previously reported aggregate values, retained for comparison.
- `figures/` — SVG plots of held-out inflation reduction and false-positive rates.
- `references/references.ris` — bibliographic import file for Zotero, Mendeley or similar.
- `docs/source_to_claim_notes.md` — what each selected source is used to support; verify full text and save/read sources in your reference manager before claiming completion of that requirement.
- `docs/search_log.md` — actual search scope and database-access limitations.
- `docs/REVISION_STATUS.md` — outstanding reviewer requests and claim boundaries.
- `docs/REVIEW_RESPONSE.md` — a point-by-point status map separating completed revisions from unrun analyses.
- `docs/PUBLISHING_GUIDE.md` — repository publication and version tags.
- `src/rule_baseline_reference_only.py` — retained source file for a rule-based idea; it is not run by the reported experiment and its results are not included.
- `paper/Stage5_Okeke_v1_First_Draft.docx` — the current first paper draft; it still identifies additional reviewer-requested work as outstanding.

