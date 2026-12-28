# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from bubbles import (AuditChain, DualGate, LayeredBubble, evaluate,
                     fail_closed_queue, identity_diversity, merge_resplit,
                     or_gate, pulse_rate, share_safe_view, stale_version_guard,
                     synthetic_only_scan)

ROOT = os.path.join(os.path.dirname(__file__), "..")


class TestLayers(unittest.TestCase):
    def test_entropy_uniform_8(self):
        b = LayeredBubble(list(range(8)))
        self.assertAlmostEqual(b.entropy_bits(), 3.0, places=6)

    def test_collapse_accuracy_beats_random(self):
        rng = np.random.default_rng(1)
        b = LayeredBubble(list(range(8)))
        acc = np.mean([b.collapse(3, rng) == 3 for _ in range(2000)])
        self.assertGreater(acc, 0.90)

    def test_diversity_preserved_small_pull(self):
        rng = np.random.default_rng(2)
        v = rng.normal(size=(16, 4))
        self.assertGreater(identity_diversity(merge_resplit(v)),
                           0.8 * identity_diversity(v))

    def test_full_pull_erases(self):
        rng = np.random.default_rng(2)
        v = rng.normal(size=(16, 4))
        self.assertAlmostEqual(identity_diversity(merge_resplit(v, pull=1.0)),
                               0.0, places=9)


class TestGate(unittest.TestCase):
    def test_and_only(self):
        self.assertTrue(DualGate().open(True, True))
        self.assertFalse(DualGate().open(True, False))
        self.assertFalse(DualGate().open(False, True))
        self.assertFalse(DualGate().open(False, False))

    def test_or_control_leaks(self):
        self.assertTrue(or_gate(True, False))
        self.assertTrue(or_gate(False, True))

    def test_metric_never_gates(self):
        self.assertFalse(DualGate().open(True, False, score=1.0))
        self.assertTrue(DualGate().open(True, True, score=0.0))

    def test_retry_lockout_and_epoch_reset(self):
        g = DualGate(max_retries=3)
        for _ in range(3):
            g.open(True, False)
        self.assertFalse(g.open(True, True))
        g.revoke_all()
        self.assertTrue(g.open(True, True))

    def test_revocation_epoch(self):
        g = DualGate()
        old = g.issue_token("synthetic")
        g.revoke_all()
        self.assertFalse(g.open(True, True, token=old))
        self.assertTrue(g.open(True, True, token=g.issue_token("synthetic")))

    def test_fail_closed_queue(self):
        out = fail_closed_queue([None, {}, {"kind": "open"},
                                 {"kind": "open", "identity": True,
                                  "consent": True}])
        self.assertEqual(out, [False, False, False, True])


class TestSecurity(unittest.TestCase):
    def test_synthetic_only_scan_clean(self):
        self.assertEqual(synthetic_only_scan(ROOT), [])

    def test_share_safe_allowlist(self):
        rec = {"category": "X", "count": 3, "pulse": 1.0,
               "owner": "synthetic", "notes": "synthetic"}
        self.assertEqual(set(share_safe_view(rec)),
                         {"category", "count", "pulse"})

    def test_stale_version_guard(self):
        self.assertFalse(stale_version_guard("v1", "v2")["open"])
        self.assertTrue(stale_version_guard("v2", "v2")["open"])

    def test_audit_chain_tamper(self):
        chain = AuditChain()
        chain.append({"event": "a"})
        chain.append({"event": "b"})
        self.assertTrue(chain.verify())
        chain.entries[0] = ({"event": "tampered"}, chain.entries[0][1])
        self.assertFalse(chain.verify())

    def test_pulse_monotone(self):
        rates = [pulse_rate(d) for d in (30, 10, 3, 1, 0)]
        self.assertEqual(rates, sorted(rates))


class TestClaims(unittest.TestCase):
    def test_all_16_both_seeds(self):
        for seed in (20261228, 777001):
            results = evaluate(seed, root=ROOT)
            self.assertEqual(len(results), 16)
            breaks = [c for c, (ok, _) in results.items() if not ok]
            # C16 break kept: pulse top1 0.895/0.898 under frozen 0.90 bar.
            self.assertEqual(breaks, ["C16"], f"seed {seed} breaks {breaks}")


if __name__ == "__main__":
    unittest.main()
