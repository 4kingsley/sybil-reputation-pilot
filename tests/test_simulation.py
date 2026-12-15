"""Small invariant tests for the synthetic Sybil pilot (standard library only)."""
import math
import unittest

import src.run_experiment as experiment


class SimulationTests(unittest.TestCase):
    def test_base_data_is_deterministic_and_has_fixed_event_budget(self):
        first = experiment.make_base(7)
        second = experiment.make_base(7)
        self.assertEqual(first, second)
        quality, ages, events = first
        self.assertEqual(len(quality), experiment.N)
        self.assertEqual(len(ages), experiment.N)
        self.assertEqual(len(events), experiment.TOTAL_EVENTS)

    def test_attacked_data_is_deterministic_and_has_no_self_ratings(self):
        _, ages, clean = experiment.make_base(9)
        a = experiment.attacked_events(9, 0.10, clean)
        b = experiment.attacked_events(9, 0.10, clean)
        self.assertEqual(a, b)
        events, attackers, targets, quiet = a
        self.assertEqual(len(events), experiment.TOTAL_EVENTS)
        self.assertEqual(len(attackers), 100)
        self.assertTrue(targets)
        self.assertTrue(quiet <= attackers)
        self.assertTrue(all(rater != target for rater, target, _, _ in events))

    def test_features_are_bounded_finite_and_label_free(self):
        _, ages, clean = experiment.make_base(12)
        features = experiment.get_features(clean, ages)
        self.assertEqual(len(features), experiment.N)
        self.assertTrue(all(len(row) == len(experiment.FEATURES) for row in features))
        self.assertTrue(all(math.isfinite(x) and 0 <= x <= 1 for row in features for x in row))

    def test_logistic_model_returns_finite_probabilities(self):
        rows = [[0.0] * len(experiment.FEATURES), [1.0] * len(experiment.FEATURES)] * 8
        labels = [0, 1] * 8
        model = experiment.fit_logistic(rows, labels)
        probs = experiment.predict(rows, model)
        self.assertEqual(len(probs), len(labels))
        self.assertTrue(all(math.isfinite(p) and 0 <= p <= 1 for p in probs))


if __name__ == "__main__":
    unittest.main()
