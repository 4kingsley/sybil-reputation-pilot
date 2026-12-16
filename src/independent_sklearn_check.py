"""Independent sklearn check of the custom logistic regression implementation.

Uses the same synthetic generator, fixed train/validation/test seed ranges,
feature scaling convention, balanced class weighting, and L2 coefficient penalty.
The custom optimizer remains fixed at 100 epochs; sklearn is optimized with LBFGS.
This check validates implementation agreement on this synthetic design only.
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

import run_experiment as base

ROOT = Path(__file__).resolve().parents[1]
L2 = 0.001
MAX_ITER = 10000
TOL = 1e-10


def build(seed_range):
    rows, labels, cases = [], [], []
    for seed in seed_range:
        _, ages, clean = base.make_base(seed)
        for share in base.SHARES:
            events, attackers, targets, _ = base.attacked_events(seed, share, clean)
            features = base.get_features(events, ages)
            y = [int(i in attackers) for i in range(base.N)]
            rows.extend(features)
            labels.extend(y)
            cases.append((seed, share, events, clean, attackers, targets, features, y))
    return np.asarray(rows, dtype=float), np.asarray(labels, dtype=int), cases


def select_threshold(probabilities, labels):
    best = None
    for threshold in sorted(set(probabilities), reverse=True):
        m = base.confusion(labels.tolist(), (probabilities >= threshold).astype(int).tolist())
        if m['fpr'] <= 0.05:
            key = (m['f1'], m['recall'], threshold)
            if best is None or key > best:
                best = key
    return best[2] if best else 1.0


def custom_training_diagnostics(x, y, model):
    means, scales, weights, bias = model
    z = (x - np.asarray(means)) / np.asarray(scales)
    p = 1 / (1 + np.exp(-np.clip(bias + z @ np.asarray(weights), -30, 30)))
    pos_weight = len(y) / (2 * int(y.sum()))
    neg_weight = len(y) / (2 * int(len(y) - y.sum()))
    sw = np.where(y == 1, pos_weight, neg_weight)
    eps = 1e-15
    objective = np.sum(sw * (-(y*np.log(np.clip(p, eps, 1)) + (1-y)*np.log(np.clip(1-p, eps, 1))))) / len(y)
    objective += 0.5 * L2 * float(np.dot(weights, weights))
    grad = z.T @ ((p-y)*sw) / len(y) + L2*np.asarray(weights)
    grad_b = float(np.mean((p-y)*sw))
    return objective, float(np.linalg.norm(np.r_[grad_b, grad]))


def sklearn_training_diagnostics(x_scaled, y, clf):
    p = clf.predict_proba(x_scaled)[:, 1]
    pos_weight = len(y) / (2 * int(y.sum()))
    neg_weight = len(y) / (2 * int(len(y) - y.sum()))
    sw = np.where(y == 1, pos_weight, neg_weight)
    eps = 1e-15
    w = clf.coef_[0]
    objective = np.sum(sw * (-(y*np.log(np.clip(p, eps, 1)) + (1-y)*np.log(np.clip(1-p, eps, 1))))) / len(y)
    objective += 0.5 * L2 * float(np.dot(w, w))
    grad = x_scaled.T @ ((p-y)*sw) / len(y) + L2*w
    grad_b = float(np.mean((p-y)*sw))
    return objective, float(np.linalg.norm(np.r_[grad_b, grad]))


def summarize_rows(rows):
    vals = np.asarray(rows, dtype=float)
    return float(vals.mean()), float(vals.std(ddof=1)), float(vals.min()), float(vals.max())


def main():
    x_train, y_train, _ = build(range(18))
    x_val, y_val, _ = build(range(18, 24))
    custom = base.fit_logistic(x_train.tolist(), y_train.tolist(), epochs=100, lr=0.16, l2=L2)
    train_obj, train_grad_norm = custom_training_diagnostics(x_train, y_train, custom)

    means, scales, custom_w, custom_b = custom
    xtr = (x_train - np.asarray(means)) / np.asarray(scales)
    xval = (x_val - np.asarray(means)) / np.asarray(scales)
    # sklearn's objective sums sample losses; this C makes its L2 penalty
    # equivalent to lambda=0.001 in the custom mean-loss objective.
    clf = LogisticRegression(
        solver='lbfgs', penalty='l2', C=1.0/(L2*len(y_train)),
        class_weight='balanced', fit_intercept=True, tol=TOL,
        max_iter=MAX_ITER, random_state=0,
    )
    clf.fit(xtr, y_train)
    sklearn_obj, sklearn_grad_norm = sklearn_training_diagnostics(xtr, y_train, clf)
    p_custom_val = np.asarray(base.predict(x_val.tolist(), custom))
    p_sklearn_val = clf.predict_proba(xval)[:, 1]
    threshold_custom = select_threshold(p_custom_val, y_val)
    threshold_sklearn = select_threshold(p_sklearn_val, y_val)
    custom_test, sklearn_test = [], []
    disagreement_same_t = []
    abs_prob_diffs = []
    for seed in range(24, 54):
        _, ages, clean = base.make_base(seed)
        for share in base.SHARES:
            events, attackers, targets, _ = base.attacked_events(seed, share, clean)
            feats = np.asarray(base.get_features(events, ages), dtype=float)
            labels = np.asarray([int(i in attackers) for i in range(base.N)], dtype=int)
            xte = (feats - np.asarray(means)) / np.asarray(scales)
            pc = np.asarray(base.predict(feats.tolist(), custom))
            ps = clf.predict_proba(xte)[:, 1]
            abs_prob_diffs.extend(np.abs(pc-ps).tolist())
            predictions_c = (pc >= threshold_custom).astype(int)
            predictions_s = (ps >= threshold_sklearn).astype(int)
            disagreement_same_t.extend((predictions_c != (ps >= threshold_custom)).astype(int).tolist())
            mc = base.confusion(labels.tolist(), predictions_c.tolist())
            ms = base.confusion(labels.tolist(), predictions_s.tolist())
            flags_c = set(np.where(predictions_c == 1)[0].tolist())
            flags_s = set(np.where(predictions_s == 1)[0].tolist())
            clean_base = base.target_reputation(clean, targets)
            raw_base = base.target_reputation(events, targets) - clean_base
            clean_adj_c = base.target_reputation(clean, targets, flags_c)
            raw_adj_c = base.target_reputation(events, targets, flags_c) - clean_adj_c
            clean_adj_s = base.target_reputation(clean, targets, flags_s)
            raw_adj_s = base.target_reputation(events, targets, flags_s) - clean_adj_s
            red_c = 1 - raw_adj_c/raw_base if raw_base > 0 else math.nan
            red_s = 1 - raw_adj_s/raw_base if raw_base > 0 else math.nan
            custom_test.append((share, mc['fpr'], red_c, mc['precision'], mc['recall']))
            sklearn_test.append((share, ms['fpr'], red_s, ms['precision'], ms['recall']))

    coeff_diff = np.r_[clf.intercept_[0]-custom_b, clf.coef_[0]-np.asarray(custom_w)]
    rows = []
    for share in base.SHARES:
        for model_name, data in [('custom_100_epoch', custom_test), ('sklearn_lbfgs', sklearn_test)]:
            subset = [r for r in data if r[0] == share]
            for idx, metric in enumerate(('fpr','inflation_reduction','precision','recall'),start=1):
                mean, sd, lo, hi = summarize_rows([r[idx] for r in subset])
                rows.append({'model':model_name,'attack_share':f'{share:.0%}','metric':metric,'n_networks':len(subset),'mean':mean,'sd':sd,'min':lo,'max':hi})
    out = ROOT/'data'/'independent_implementation_check.csv'
    with out.open('w', newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    print('sklearn_version', sklearn.__version__)
    print('train_rows',len(y_train),'validation_rows',len(y_val),'test_network_conditions',len(custom_test))
    print('custom_threshold',threshold_custom,'sklearn_threshold',threshold_sklearn)
    print('custom_training_objective_at_epoch100',train_obj,'custom_gradient_norm_at_epoch100',train_grad_norm)
    print('sklearn_training_objective',sklearn_obj,'sklearn_gradient_norm',sklearn_grad_norm)
    print('sklearn_converged',bool(clf.n_iter_[0] < MAX_ITER),'sklearn_iterations',int(clf.n_iter_[0]))
    print('coefficient_intercept_max_abs_difference',float(np.max(np.abs(coeff_diff))))
    print('mean_abs_probability_difference',float(np.mean(abs_prob_diffs)))
    print('max_abs_probability_difference',float(np.max(abs_prob_diffs)))
    print('prediction_disagreement_at_custom_threshold',float(np.mean(disagreement_same_t)))
    print('validation_auc_custom',roc_auc_score(y_val,p_custom_val),'validation_auc_sklearn',roc_auc_score(y_val,p_sklearn_val))
    print('wrote',out)
    print('thresholds selected independently on validation; test never used for threshold selection')


if __name__ == '__main__':
    main()
