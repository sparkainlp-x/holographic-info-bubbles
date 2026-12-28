# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Deep round: attack the C16 pulse break + gate/security edges.

Classical toy/model only, synthetic only. Prereg: PREREG_DEEP.md,
frozen before running. Fresh seeds disjoint from the base audit.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bubbles import (  # noqa: E402
    AuditChain, DualGate, flat_retrieval_mean, nested_retrieval_mean,
    pulse_rate,
)

PRIVATE = {"owner", "deadline", "status", "next_action", "notes"}
PUBLIC = {"category", "count", "pulse"}


def pulse_top1(rng, trials=4000, n=10, noise=0.15, looks=1, exponent=1,
               shuffle=False):
    correct = 0
    for _ in range(trials):
        days = rng.uniform(0.5, 30.0, n)
        rates = 1.0 / (0.25 + days) ** exponent
        obs = np.zeros(n)
        for _ in range(looks):  # average in log domain
            obs += np.log(rates * rng.lognormal(0, noise, n))
        obs /= looks
        truth = int(np.argmin(days))
        if shuffle:
            truth = int(rng.integers(0, n))
        if int(np.argmax(obs)) == truth:
            correct += 1
    return correct / trials


def reviewer_leak(rng, trials=20000, e=0.05, reviewers=1):
    approvals = np.ones(trials, dtype=bool)
    for _ in range(reviewers):
        approvals &= rng.random(trials) < e
    return float(approvals.mean())


def compromise(rng, trials=20000, p=0.30, correlated=False, third=False):
    if correlated:
        pair = rng.random(trials) < p
        ident = consent = pair
    else:
        ident = rng.random(trials) < p
        consent = rng.random(trials) < p
    opened = ident & consent
    if third:
        opened &= rng.random(trials) < p
    return float(opened.mean())


def lockout_totals(n_bubbles=10, max_retries=3):
    # Per-bubble lockout: attacker rotates bubbles, 3 guesses each.
    per_bubble = 0
    for _ in range(n_bubbles):
        g = DualGate(max_retries=max_retries)
        while not g.locked:
            g.open(identity=True, consent=False)
            per_bubble += 1
    # Global lockout: one shared counter.
    g = DualGate(max_retries=max_retries)
    global_total = 0
    while not g.locked:
        g.open(identity=True, consent=False)
        global_total += 1
    return per_bubble, global_total


def shallow_view(record):
    return {k: v for k, v in record.items() if k in PUBLIC | {"child"}}


def recursive_view(record):
    out = {}
    for k, v in record.items():
        if k in PUBLIC:
            out[k] = v
        elif k == "child" and isinstance(v, dict):
            out[k] = recursive_view(v)
    return out


def count_private_leaks(view):
    leaks = len(PRIVATE & set(view))
    child = view.get("child")
    if isinstance(child, dict):
        leaks += count_private_leaks(child)
    return leaks


def nested_record(depth):
    rec = {"category": "synthetic", "count": 7, "pulse": 0.5,
           "owner": "synthetic", "deadline": "synthetic",
           "status": "synthetic", "next_action": "synthetic",
           "notes": "synthetic"}
    if depth > 0:
        rec["child"] = nested_record(depth - 1)
    return rec


def truncation_check():
    chain = AuditChain()
    for i in range(6):
        chain.append({"event": f"synthetic-{i}"})
    anchored_head = chain.head
    truncated = AuditChain()
    truncated.entries = chain.entries[:3]
    truncated.head = truncated.entries[-1][1]
    return truncated.verify(), truncated.head != anchored_head


def evaluate_deep(seed):
    rng = np.random.default_rng(seed)
    r = {}

    acc_avg = pulse_top1(rng, looks=3)
    r["D1"] = (acc_avg > 0.90,
               f"pulse 3-look log-avg top1 {acc_avg:.3f} (bar 0.90, cost 3x obs)")
    acc_sham = pulse_top1(rng, looks=3, shuffle=True)
    r["D2"] = (acc_sham < 0.20, f"shuffled-urgency sham top1 {acc_sham:.3f}")
    acc_steep = pulse_top1(rng, exponent=2)
    range_base = pulse_rate(0.5) / pulse_rate(30.0)
    range_steep = (1 / 0.75 ** 2) / (1 / 30.25 ** 2)
    r["D3"] = (acc_steep > 0.90 and range_steep > 10 * range_base,
               f"steep-law top1 {acc_steep:.3f}, dynamic range "
               f"{range_base:.1f}x -> {range_steep:.0f}x")

    leak1 = reviewer_leak(rng, e=0.05, reviewers=1)
    r["D4"] = (0.03 <= leak1 <= 0.07,
               f"imperfect reviewer e=0.05 leak {leak1:.3f} (~1:1 pass-through)")
    leak2 = reviewer_leak(rng, e=0.05, reviewers=2)
    r["D5"] = (leak2 < 0.05 ** 2 + 0.01,
               f"two-reviewer AND leak {leak2:.4f} (e^2={0.05**2:.4f})")

    indep = compromise(rng, p=0.30, correlated=False)
    corr = compromise(rng, p=0.30, correlated=True)
    r["D6"] = (abs(indep - 0.09) <= 0.03 and corr > 2 * 0.09,
               f"independent {indep:.3f} vs p^2 0.090; correlated {corr:.3f}")
    corr3 = compromise(rng, p=0.30, correlated=True, third=True)
    r["D7"] = (corr3 < 0.5 * corr,
               f"correlated pair {corr:.3f} -> +third factor {corr3:.3f}")

    nested5 = nested_retrieval_mean(depth=5, branching=10)
    flat100k = flat_retrieval_mean(100_000)
    r["D8"] = (nested5 < flat100k / 100,
               f"depth5 nested {nested5:.1f}s vs flat100k/100 {flat100k/100:.1f}s (model)")

    success5 = float(np.mean(rng.random((20000, 5)).max(axis=1) < 0.95))
    r["D9"] = (success5 > 0.90,
               f"depth5 pick success at 0.95/level {success5:.3f} (bar 0.90)")

    per_bubble, global_total = lockout_totals()
    r["D10"] = (global_total <= 3 and per_bubble >= 30,
                f"attacker guesses: per-bubble lockout {per_bubble}, "
                f"global lockout {global_total}")

    rec = nested_record(3)
    shallow_leaks = count_private_leaks(shallow_view(rec))
    recursive_leaks = count_private_leaks(recursive_view(rec))
    r["D11"] = (shallow_leaks > 0 and recursive_leaks == 0,
                f"shallow allowlist nested leaks {shallow_leaks}, "
                f"recursive leaks {recursive_leaks}")

    internal_ok, head_mismatch = truncation_check()
    r["D12"] = (internal_ok and head_mismatch,
                f"truncated log internal verify {internal_ok}, "
                f"anchored-head mismatch detected {head_mismatch}")
    return r
