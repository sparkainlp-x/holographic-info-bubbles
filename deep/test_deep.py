# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deep_audit import (  # noqa: E402
    count_private_leaks, lockout_totals, nested_record, recursive_view,
    shallow_view, truncation_check,
)


class TestDeep(unittest.TestCase):
    def test_global_lockout_caps_guesses(self):
        per_bubble, global_total = lockout_totals()
        assert global_total == 3
        assert per_bubble == 30


    def test_recursive_view_leaks_nothing(self):
        rec = nested_record(3)
        assert count_private_leaks(recursive_view(rec)) == 0
        assert count_private_leaks(shallow_view(rec)) > 0


    def test_truncation_needs_anchored_head(self):
        internal_ok, mismatch = truncation_check()
        assert internal_ok and mismatch


if __name__ == "__main__":
    unittest.main()
