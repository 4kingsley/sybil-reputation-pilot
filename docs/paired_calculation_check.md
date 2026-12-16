# Independent paired-network calculation

This check independently recalculates one Version 2 held-out network from the archived synthetic event file using `src/verify_paired_network.py`.

**Network:** original scenario, seed 24, 5% attacker share; 5 selected targets.

| Quantity | Recalculated value |
|---|---:|
| Attacked target mean before screening | 4.481890 |
| Paired clean target mean before screening | 3.505556 |
| Baseline inflation (attacked minus clean) | 0.976334 |
| Flagged accounts / attacker accounts / honest accounts | 74 / 45 / 29 |
| Attacked target mean after screening | 3.561429 |
| Paired clean target mean after screening | 3.492222 |
| Adjusted inflation | 0.069206 |
| Paired inflation reduction | 92.9116% |
| Honest-account FPR | 3.0526% |

The paired reduction is `1 − (0.069206 / 0.976334) = 0.929116`, matching the archived per-network row exactly (difference 0). For each paired dataset, the code uses the same five targets and applies the same flag set derived once from the attacked network. A target with no remaining incoming ratings is assigned score zero. In this example, no target had zero ratings either before or after filtering in either paired dataset. The paper describes the general zero-rating rule and reports that no network had a nonpositive baseline inflation denominator in the reported conditions.
