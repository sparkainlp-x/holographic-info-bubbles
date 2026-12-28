# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Fresh-seed double audit of the 16 preregistered claims. Breaks kept."""
import os

from bubbles import audit_chain_check, evaluate

ROOT = os.path.dirname(os.path.abspath(__file__))


def main():
    total = {}
    for label, seed in [("A seed 20261228", 20261228),
                        ("B seed 777001 (fresh)", 777001)]:
        results = evaluate(seed, root=ROOT)
        passed = sum(ok for ok, _ in results.values())
        total[label] = passed
        print(f"\n== Audit {label}: {passed}/16 ==")
        for claim in sorted(results, key=lambda c: int(c[1:])):
            ok, detail = results[claim]
            print(f"{claim:4s} {'PASS' if ok else 'BREAK'}  {detail}")
    ok_before, ok_after = audit_chain_check()
    print(f"\nAudit hash chain: intact verify={ok_before}, "
          f"tampered verify={ok_after} (tamper detected: {ok_before and not ok_after})")
    print("\nClassical toy/model only, synthetic data only, "
          "zero external replication. Breaks kept.")


if __name__ == "__main__":
    main()
