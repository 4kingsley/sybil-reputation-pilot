# Zero-score audit

Reanalysis of archived synthetic events and frozen model coefficients. No new networks or model fits were generated.

Run from the repository root

```sh
python src/check_zero.py
```

The script reconstructs the existing flags and writes data/zero_score_audit.csv. It counts target instances separately in the attacked and paired clean datasets before and after applying the same flags. Empty targets receive score zero.

Across 270 network conditions there were 3,690 target instances. No attacked targets were empty after filtering. One paired clean target was empty in the original pattern and one in the alternate group-of-five condition. No targets were empty before filtering.

For original seed 27 at 20% attacker share, reduction was 74.2818% with zero scoring and 88.3557% after excluding the affected target from both paired datasets. For alternate seed 84 at 20%, group size five, the corresponding values were 60.8456% and 72.7213%. The paired-exclusion calculation also recomputes the baseline over the remaining targets. The reported main results retain zero scoring.
