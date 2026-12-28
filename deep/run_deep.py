# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Fresh-seed double audit of the 12 deep preregistered claims."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deep_audit import evaluate_deep  # noqa: E402


def main():
    for label, seed in [("A seed 20261229", 20261229),
                        ("B seed 888001 (fresh)", 888001)]:
        results = evaluate_deep(seed)
        passed = sum(ok for ok, _ in results.values())
        print(f"\n== Deep audit {label}: {passed}/12 ==")
        for claim in sorted(results, key=lambda c: int(c[1:])):
            ok, detail = results[claim]
            print(f"{claim:4s} {'PASS' if ok else 'BREAK'}  {detail}")
    print("\nClassical toy/model only, synthetic data only, "
          "zero external replication. Breaks kept.")


if __name__ == "__main__":
    main()
