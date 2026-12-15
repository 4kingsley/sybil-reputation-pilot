"""Reproducible, synthetic Stage 4 experiment for the Stage 3 plan.

This is a small educational simulation, not evidence about live platforms.
Only Python's standard library is required.
"""
import csv
import math
import random
from itertools import combinations
from pathlib import Path

N = 1000
EVENTS_PER_USER = 10
TOTAL_EVENTS = N * EVENTS_PER_USER
SHARES = (0.05, 0.10, 0.20)
SEEDS = range(30)
TRAIN_SEEDS = set(range(18))
VALIDATION_SEEDS = set(range(18, 24))
TEST_SEEDS = set(range(24, 30))
FEATURES = ('reciprocity', 'local_density', 'burst', 'age', 'diversity')


def make_base(seed):
    rng = random.Random(900_000 + seed)
    quality = [min(5.0, max(1.0, rng.gauss(3.0, 0.65))) for _ in range(N)]
    ages = [rng.randint(1, 365) for _ in range(N)]
    events = []
    for rater in range(N):
        for _ in range(EVENTS_PER_USER):
            target = rng.randrange(N - 1)
            if target >= rater:
                target += 1
            rating = int(round(min(5.0, max(1.0, rng.gauss(quality[target], 0.75)))))
            events.append((rater, target, rating, rng.randrange(100)))
    return quality, ages, events


def attacker_groups(seed, share):
    count = int(N * share)
    shuffled = list(range(N))
    random.Random(100_000 + seed).shuffle(shuffled)
    attackers = set(shuffled[:count])
    ordered = shuffled[:count]
    groups = [ordered[i:i + 10] for i in range(0, len(ordered), 10)]
    targets = [group[0] for group in groups if len(group) > 1]
    return attackers, groups, targets


def attacked_events(seed, share, base_events):
    attackers, groups, targets = attacker_groups(seed, share)
    event_lists = [[] for _ in range(N)]
    for event in base_events:
        event_lists[event[0]].append(event)
    rng = random.Random(200_000 + seed * 101 + int(share * 1000))
    burst_bin = rng.randrange(100)
    quiet_users = set()
    for group_index, group in enumerate(groups):
        target = group[0]
        # Half of the identities use a quieter collusion pattern: they still
        # reinforce the selected target, but spread other ratings and timing.
        quiet = set(rng.sample(group, len(group) // 2))
        quiet_users.update(quiet)
        for node in group:
            replacements = []
            for j in range(EVENTS_PER_USER):
                if node != target and j < 2:
                    recipient = target
                elif node not in quiet and j < 8:
                    recipient = group[1 + ((group.index(node) + j) % (len(group) - 1))]
                else:
                    recipient = rng.randrange(N - 1)
                    if recipient >= node:
                        recipient += 1
                if recipient == node:
                    recipient = group[(group.index(node) + 1) % len(group)]
                if node not in quiet and j < 8:
                    time_bin = burst_bin
                else:
                    time_bin = rng.randrange(100)
                replacements.append((node, recipient, 5, time_bin))
            event_lists[node] = replacements
    events = [event for per_user in event_lists for event in per_user]
    assert len(events) == TOTAL_EVENTS
    return events, attackers, targets, quiet_users


def get_features(events, ages):
    out = [set() for _ in range(N)]
    incoming = [set() for _ in range(N)]
    times = [[] for _ in range(N)]
    for rater, target, _rating, time_bin in events:
        out[rater].add(target)
        incoming[target].add(rater)
        times[rater].append(time_bin)
    adjacency = out
    result = []
    for user in range(N):
        neighbors = out[user]
        degree = max(1, len(neighbors))
        reciprocity = sum(1 for v in neighbors if user in adjacency[v]) / degree
        density = 0.0
        if len(neighbors) > 1:
            pairs = list(combinations(neighbors, 2))
            links = sum(1 for a, b in pairs if b in adjacency[a] or a in adjacency[b])
            density = links / len(pairs)
        counts = {}
        for t in times[user]:
            counts[t] = counts.get(t, 0) + 1
        burst = max(counts.values()) / max(1, len(times[user]))
        age = ages[user] / 365.0
        diversity = len(neighbors) / EVENTS_PER_USER
        result.append((reciprocity, density, burst, age, diversity))
    return result


def sigmoid(z):
    if z >= 30:
        return 1.0
    if z <= -30:
        return 0.0
    return 1.0 / (1.0 + math.exp(-z))


def fit_logistic(rows, labels, epochs=100, lr=0.16, l2=0.001):
    means = [sum(row[j] for row in rows) / len(rows) for j in range(len(FEATURES))]
    scales = []
    for j in range(len(FEATURES)):
        variance = sum((row[j] - means[j]) ** 2 for row in rows) / len(rows)
        scales.append(math.sqrt(variance) or 1.0)
    xrows = [[(row[j] - means[j]) / scales[j] for j in range(len(FEATURES))] for row in rows]
    positives = sum(labels)
    negatives = len(labels) - positives
    pos_weight = len(labels) / (2 * positives)
    neg_weight = len(labels) / (2 * negatives)
    weights = [0.0] * len(FEATURES)
    bias = 0.0
    for epoch in range(epochs):
        grad = [0.0] * len(FEATURES)
        grad_b = 0.0
        for x, y in zip(xrows, labels):
            p = sigmoid(bias + sum(w * v for w, v in zip(weights, x)))
            err = (p - y) * (pos_weight if y else neg_weight)
            grad_b += err
            for j, v in enumerate(x):
                grad[j] += err * v
        factor = 1.0 / len(rows)
        step = lr / (1.0 + epoch * 0.012)
        bias -= step * grad_b * factor
        for j in range(len(weights)):
            weights[j] -= step * (grad[j] * factor + l2 * weights[j])
    return means, scales, weights, bias


def predict(features, model):
    means, scales, weights, bias = model
    return [sigmoid(bias + sum(w * ((x[j] - means[j]) / scales[j]) for j, w in enumerate(weights))) for x in features]


def confusion(labels, preds):
    tp = sum(1 for y, p in zip(labels, preds) if y == 1 and p)
    fp = sum(1 for y, p in zip(labels, preds) if y == 0 and p)
    fn = sum(1 for y, p in zip(labels, preds) if y == 1 and not p)
    tn = sum(1 for y, p in zip(labels, preds) if y == 0 and not p)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    fpr = fp / (fp + tn) if fp + tn else 0.0
    return {'tp': tp, 'fp': fp, 'fn': fn, 'tn': tn,
            'precision': precision, 'recall': recall, 'f1': f1, 'fpr': fpr}


def target_reputation(events, targets, flagged=None):
    buckets = {t: [] for t in targets}
    for rater, target, score, _ in events:
        if target in buckets and (flagged is None or rater not in flagged):
            buckets[target].append(score)
    scores = [sum(v) / len(v) if v else 0.0 for v in buckets.values()]
    return sum(scores) / len(scores) if scores else 0.0


def main():
    train_rows, train_labels = [], []
    validation_rows, validation_labels = [], []
    saved_test = []
    for seed in SEEDS:
        quality, ages, honest_events = make_base(seed)
        for share in SHARES:
            events, attackers, targets, _quiet_users = attacked_events(seed, share, honest_events)
            feats = get_features(events, ages)
            labels = [int(i in attackers) for i in range(N)]
            if seed in TRAIN_SEEDS:
                train_rows.extend(feats); train_labels.extend(labels)
            elif seed in VALIDATION_SEEDS:
                validation_rows.extend(feats); validation_labels.extend(labels)
            else:
                saved_test.append((seed, share, events, honest_events, attackers, targets, feats, labels))

    model = fit_logistic(train_rows, train_labels)
    val_probs = predict(validation_rows, model)
    best = None
    # Select the validation threshold with the best F1 under the <=5% FPR constraint.
    for threshold in sorted(set(val_probs), reverse=True):
        preds = [int(p >= threshold) for p in val_probs]
        stats = confusion(validation_labels, preds)
        if stats['fpr'] <= 0.05:
            key = (stats['f1'], stats['recall'], threshold)
            if best is None or key > best:
                best = key
    if best is None:
        threshold = 1.0
    else:
        threshold = best[2]

    by_share = {share: [] for share in SHARES}
    raw_rows = []
    for seed, share, events, honest_events, attackers, targets, feats, labels in saved_test:
        probs = predict(feats, model)
        preds = [int(p >= threshold) for p in probs]
        stats = confusion(labels, preds)
        flagged = {i for i, pred in enumerate(preds) if pred}
        baseline_attack_rep = target_reputation(events, targets)
        baseline_honest_rep = target_reputation(honest_events, targets)
        adjusted_attack_rep = target_reputation(events, targets, flagged)
        adjusted_honest_rep = target_reputation(honest_events, targets, flagged)
        raw_inflation = baseline_attack_rep - baseline_honest_rep
        adjusted_inflation = adjusted_attack_rep - adjusted_honest_rep
        reduction = (1 - adjusted_inflation / raw_inflation) if raw_inflation > 0 else float('nan')
        row = {
            **stats, 'raw_inflation': raw_inflation,
            'adjusted_inflation': adjusted_inflation, 'reduction': reduction,
            'attack_rep': baseline_attack_rep, 'honest_rep': baseline_honest_rep,
            'adjusted_attack_rep': adjusted_attack_rep, 'adjusted_honest_rep': adjusted_honest_rep,
            'flagged_count': len(flagged),
        }
        by_share[share].append(row)
        raw_rows.append({
            'seed': seed, 'attack_share': f'{share:.0%}', 'threshold': f'{threshold:.9f}',
            **stats, **{k: row[k] for k in ('raw_inflation', 'adjusted_inflation', 'reduction',
                'attack_rep', 'honest_rep', 'adjusted_attack_rep', 'adjusted_honest_rep', 'flagged_count')}
        })

    out = Path('data/summary.csv')
    out.parent.mkdir(parents=True, exist_ok=True)
    fields = ['attack_share', 'test_networks', 'precision_mean', 'recall_mean', 'f1_mean', 'fpr_mean',
              'baseline_inflation_mean', 'adjusted_inflation_mean', 'inflation_reduction_mean',
              'inflation_reduction_sd', 'baseline_attack_target_score_mean',
              'baseline_matched_score_mean', 'adjusted_attack_target_score_mean',
              'adjusted_matched_score_mean', 'flagged_accounts_mean', 'decision_threshold']
    with out.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for share, runs in by_share.items():
            avg = lambda name: sum(r[name] for r in runs) / len(runs)
            reductions = [r['reduction'] for r in runs if math.isfinite(r['reduction'])]
            reduction_mean = sum(reductions) / len(reductions)
            reduction_sd = math.sqrt(sum((x - reduction_mean) ** 2 for x in reductions) / max(1, len(reductions) - 1))
            writer.writerow({
                'attack_share': f'{share:.0%}', 'test_networks': len(runs),
                'precision_mean': f'{avg("precision"):.4f}', 'recall_mean': f'{avg("recall"):.4f}',
                'f1_mean': f'{avg("f1"):.4f}', 'fpr_mean': f'{avg("fpr"):.4f}',
                'baseline_inflation_mean': f'{avg("raw_inflation"):.4f}',
                'adjusted_inflation_mean': f'{avg("adjusted_inflation"):.4f}',
                'inflation_reduction_mean': f'{reduction_mean:.4f}', 'inflation_reduction_sd': f'{reduction_sd:.4f}',
                'baseline_attack_target_score_mean': f'{avg("attack_rep"):.4f}',
                'baseline_matched_score_mean': f'{avg("honest_rep"):.4f}',
                'adjusted_attack_target_score_mean': f'{avg("adjusted_attack_rep"):.4f}',
                'adjusted_matched_score_mean': f'{avg("adjusted_honest_rep"):.4f}',
                'flagged_accounts_mean': f'{avg("flagged_count"):.2f}',
                'decision_threshold': f'{threshold:.6f}',
            })

    raw_out = Path('data/per_network_results.csv')
    raw_fields = ['seed', 'attack_share', 'threshold', 'tp', 'fp', 'fn', 'tn', 'precision',
                  'recall', 'f1', 'fpr', 'raw_inflation', 'adjusted_inflation', 'reduction',
                  'attack_rep', 'honest_rep', 'adjusted_attack_rep', 'adjusted_honest_rep', 'flagged_count']
    with raw_out.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=raw_fields)
        writer.writeheader()
        for row in raw_rows:
            writer.writerow(row)
    print('threshold', threshold)
    for share, runs in by_share.items():
        avg = lambda name: sum(r[name] for r in runs) / len(runs)
        print(f'{share:.0%}: precision={avg("precision"):.4f} recall={avg("recall"):.4f} '
              f'f1={avg("f1"):.4f} fpr={avg("fpr"):.4f} '
              f'inflation={avg("raw_inflation"):.4f} adjusted={avg("adjusted_inflation"):.4f} '
              f'reduction={avg("reduction"):.4f} flags={avg("flagged_count"):.2f}')
    print(out.resolve())


if __name__ == '__main__':
    main()
