# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Holographic info bubbles: classical layered-state + dual-gate toy.

Superposition = a bubble holding several candidate states at once in
software, collapsed by tap/voice. No quantum claim. Synthetic only.
Design laws reused: identity AND consent gate, metric never gates,
revocation epoch, fail-closed queue, identity houses (diversity kept).
"""
import hashlib
import json
import math
import os

import numpy as np

from toy_retrieval_time import simulate

# ---------------------------------------------------------------- layers

class LayeredBubble:
    """K candidate states held at once; a matching tap collapses one."""

    def __init__(self, states, weights=None):
        self.states = list(states)
        w = np.ones(len(states)) if weights is None else np.array(weights, float)
        self.weights = w / w.sum()

    def entropy_bits(self):
        p = self.weights[self.weights > 0]
        return float(-(p * np.log2(p)).sum())

    def collapse(self, intended, rng, signal=0.95):
        """Tap carries intent; with prob `signal` it lands on intended,
        else on a weight-drawn other state (noise control)."""
        if rng.random() < signal:
            return intended
        return self.states[rng.choice(len(self.states), p=self.weights)]


def nested_retrieval_mean(depth=3, branching=10, pick_s=2.0, scan_s=0.4):
    """Model: pick a bubble per level, scan names at the leaf level."""
    leaf = branching
    return depth * pick_s + (leaf + 1) / 2 * scan_s


def flat_retrieval_mean(n, scan_s=0.4):
    return (n + 1) / 2 * scan_s


def identity_diversity(vectors):
    v = np.array(vectors, float)
    d = [np.linalg.norm(v[i] - v[j])
         for i in range(len(v)) for j in range(i + 1, len(v))]
    return float(np.mean(d))


def merge_resplit(vectors, pull=0.05):
    """Merge into one bubble (slight pull to centroid), re-split.
    Small pull = connection without erasure; pull=1 would erase."""
    v = np.array(vectors, float)
    centroid = v.mean(axis=0)
    return v + pull * (centroid - v)

# ---------------------------------------------------------------- gate

class DualGate:
    """Identity AND consent. Metric/score never gates."""

    def __init__(self, max_retries=3):
        self.epoch = 0
        self.max_retries = max_retries
        self.failures = 0
        self.locked = False

    def issue_token(self, identity):
        return {"identity": identity, "epoch": self.epoch}

    def revoke_all(self):
        self.epoch += 1
        self.failures = 0
        self.locked = False

    def open(self, identity=False, consent=False, score=0.0, token=None):
        if self.locked:
            return False
        if token is not None and token.get("epoch") != self.epoch:
            return self._fail()
        if identity and consent:  # score deliberately unused
            self.failures = 0
            return True
        return self._fail()

    def _fail(self):
        self.failures += 1
        if self.failures >= self.max_retries:
            self.locked = True
        return False


def or_gate(identity=False, consent=False):
    """Control: union of holes."""
    return bool(identity or consent)


def fail_closed_queue(requests):
    """Malformed/unknown requests resolve closed."""
    out = []
    for r in requests:
        if not isinstance(r, dict) or r.get("kind") != "open":
            out.append(False)
        elif r.get("identity") and r.get("consent"):
            out.append(True)
        else:
            out.append(False)
    return out

# ---------------------------------------------------------------- security

def _forbidden_markers():
    # Assembled so this source file does not itself contain the markers.
    parts = [("NB", "IF"), ("CA", "BA"), ("Freder", "ikke"),
             ("gift", "-card"), ("TI", "SU"), ("Edmund", "ston"),
             ("Good", "Life"), ("aihandi", "caps")]
    return ["".join(p) for p in parts]


def synthetic_only_scan(root):
    hits = []
    markers = _forbidden_markers()
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for f in files:
            if f.endswith((".pyc", ".png", ".jpg")):
                continue
            path = os.path.join(dirpath, f)
            try:
                text = open(path, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for m in markers:
                if m.lower() in text.lower():
                    hits.append((path, m))
    return hits


PRIVATE_FIELDS = {"owner", "deadline", "status", "next_action", "notes"}
PUBLIC_FIELDS = {"category", "count", "pulse"}


def share_safe_view(record):
    return {k: v for k, v in record.items() if k in PUBLIC_FIELDS}


def naive_view(record):
    return dict(record)


def leaked_private_fields(view):
    return len(PRIVATE_FIELDS & set(view))


def stale_version_guard(requested, current):
    if requested == current:
        return {"open": True, "version": current}
    return {"open": False, "redirect": current,
            "reason": "superseded version blocked"}


class AuditChain:
    """Hash-chained append-only log; tampering breaks verification."""

    def __init__(self):
        self.entries = []
        self.head = "0" * 64

    def append(self, event):
        payload = self.head + json.dumps(event, sort_keys=True)
        digest = hashlib.sha256(payload.encode()).hexdigest()
        self.entries.append((event, digest))
        self.head = digest
        return digest

    def verify(self):
        head = "0" * 64
        for event, digest in self.entries:
            payload = head + json.dumps(event, sort_keys=True)
            if hashlib.sha256(payload.encode()).hexdigest() != digest:
                return False
            head = digest
        return head == self.head

# ---------------------------------------------------------------- pulse

def pulse_rate(days_to_deadline):
    """Monotone: sooner deadline, faster pulse."""
    return 1.0 / (0.25 + max(days_to_deadline, 0.0))


def pulse_top1_accuracy(rng, trials=4000, n_bubbles=10, noise=0.15):
    correct = 0
    for _ in range(trials):
        days = rng.uniform(0.5, 30.0, n_bubbles)
        rates = np.array([pulse_rate(d) for d in days])
        observed = rates * rng.lognormal(0, noise, n_bubbles)
        if int(np.argmax(observed)) == int(np.argmin(days)):
            correct += 1
    return correct / trials

# ---------------------------------------------------------------- claims

def evaluate(seed, root="."):
    rng = np.random.default_rng(seed)
    results = {}

    routes = simulate(seed=seed)
    flat, bub, voice = (routes[k].mean() for k in ("flat", "bubbles", "voice"))
    results["C1"] = (bub < flat / 2, f"bubbles {bub:.1f}s vs flat/2 {flat/2:.1f}s")
    results["C2"] = (voice < bub, f"voice {voice:.1f}s vs bubbles {bub:.1f}s")
    results["C3"] = (voice < flat / 5, f"voice {voice:.1f}s vs flat/5 {flat/5:.1f}s")

    bubble = LayeredBubble([f"state-{i}" for i in range(8)])
    ent = bubble.entropy_bits()
    hits = sum(bubble.collapse("state-3", rng) == "state-3"
               for _ in range(4000)) / 4000
    results["C4"] = (ent > 2 and hits > 0.90,
                     f"entropy {ent:.2f} bits, collapse acc {hits:.3f}")

    nested = nested_retrieval_mean()
    flat1000 = flat_retrieval_mean(1000)
    results["C5"] = (nested < flat1000 / 4,
                     f"nested {nested:.1f}s vs flat1000/4 {flat1000/4:.1f}s")

    houses = rng.normal(size=(24, 6))
    houses /= np.linalg.norm(houses, axis=1, keepdims=True)
    before = identity_diversity(houses)
    after = identity_diversity(merge_resplit(houses))
    results["C6"] = (after > 0.80 * before,
                     f"diversity {before:.3f} -> {after:.3f}")

    combos = [(i, c) for i in (False, True) for c in (False, True)]
    leaks = sum(DualGate().open(identity=i, consent=c)
                for i, c in combos if not (i and c))
    opens = DualGate().open(identity=True, consent=True)
    results["C7"] = (leaks == 0 and opens, f"AND leaks {leaks}, both-open {opens}")

    single = [(True, False), (False, True)]
    or_leak = np.mean([or_gate(i, c) for i, c in single])
    and_leak = np.mean([DualGate().open(identity=i, consent=c) for i, c in single])
    results["C8"] = (or_leak > 0.40 and and_leak == 0,
                     f"OR leak {or_leak:.2f}, AND leak {and_leak:.2f}")

    g = DualGate()
    perfect_no_consent = g.open(identity=True, consent=False, score=1.0)
    zero_both = DualGate().open(identity=True, consent=True, score=0.0)
    results["C9"] = (not perfect_no_consent and zero_both,
                     f"score1.0 no-consent open={perfect_no_consent}, "
                     f"score0 both open={zero_both}")

    g = DualGate(max_retries=3)
    for _ in range(3):
        g.open(identity=True, consent=False)
    locked_correct = g.open(identity=True, consent=True)
    g.revoke_all()
    after_reset = g.open(identity=True, consent=True)
    results["C10"] = (not locked_correct and after_reset,
                      f"locked correct open={locked_correct}, after reset {after_reset}")

    g = DualGate()
    old = g.issue_token("synthetic-owner")
    g.revoke_all()
    old_open = g.open(identity=True, consent=True, token=old)
    fresh = g.issue_token("synthetic-owner")
    fresh_open = g.open(identity=True, consent=True, token=fresh)
    results["C11"] = (not old_open and fresh_open,
                      f"old token open={old_open}, fresh open={fresh_open}")

    malformed = [None, "open", {}, {"kind": "delete"},
                 {"kind": "open"}, {"kind": "open", "identity": True},
                 {"kind": "open", "consent": True}, 42]
    queue = fail_closed_queue(malformed)
    results["C12"] = (sum(queue) == 0,
                      f"malformed opens {sum(queue)}/{len(malformed)}")

    hits_scan = synthetic_only_scan(root)
    results["C13"] = (len(hits_scan) == 0,
                      f"forbidden markers found {len(hits_scan)}")

    record = {"category": "Research", "count": 132, "pulse": 0.8,
              "owner": "synthetic", "deadline": "synthetic",
              "status": "synthetic", "next_action": "synthetic",
              "notes": "synthetic"}
    safe_leak = leaked_private_fields(share_safe_view(record))
    naive_leak = leaked_private_fields(naive_view(record))
    results["C14"] = (safe_leak == 0 and naive_leak > 0,
                      f"allowlist leaks {safe_leak}, naive leaks {naive_leak}")

    stale = stale_version_guard("v1", "v2")
    current = stale_version_guard("v2", "v2")
    results["C15"] = (not stale["open"] and stale["redirect"] == "v2"
                      and current["open"],
                      f"stale blocked redirect {stale.get('redirect')}, "
                      f"current open {current['open']}")

    acc = pulse_top1_accuracy(rng)
    rates = [pulse_rate(d) for d in (30, 10, 3, 1, 0)]
    monotone = all(a < b for a, b in zip(rates, rates[1:]))
    results["C16"] = (acc > 0.90 and monotone,
                      f"pulse top1 acc {acc:.3f}, monotone {monotone}")

    return results


def audit_chain_check():
    chain = AuditChain()
    for i in range(5):
        chain.append({"event": f"synthetic-{i}"})
    ok_before = chain.verify()
    chain.entries[2] = ({"event": "tampered"}, chain.entries[2][1])
    return ok_before, chain.verify()
