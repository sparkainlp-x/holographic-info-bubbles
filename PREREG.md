<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration — Holographic Info Bubbles v1.0.0

Frozen 2026-12-28 before running `run_all.py`. Classical toy/model only.
"Superposition" here means a bubble holding several layered candidate
states at once in software, collapsed to one by a tap or a voice name.
No quantum claim. All data synthetic. Bars below are frozen; breaks are
kept, never re-barred after seeing results.

Two seed sets: audit A seed 20261228, audit B seed 777001 (fresh).
A claim passes a set only if its bar is met on that set.

## Retrieval (model assumptions in toy_retrieval_time.py docstring)

- C1. Bubbles mean retrieval < flat mean / 2.
- C2. Voice mean retrieval < bubbles mean.
- C3. Voice mean retrieval < flat mean / 5.

## Superposition layers (classical layered states)

- C4. A layered bubble (K=8 candidate states) has pre-collapse entropy
  > 2 bits, and a matching tap collapses it to the intended state with
  accuracy > 0.90 (random = 0.125).
- C5. Nested bubbles (depth 3, branching 10, 1000 dossiers) retrieve in
  mean model time < flat list of 1000 / 4.
- C6. Identity-house diversity: after merging then re-splitting bubble
  contents, mean pairwise identity distance stays > 0.80 of its
  pre-merge value (connection without erasure).

## Dual gate (identity AND consent; metric never gates)

- C7. AND gate: opens only when identity AND consent are both present;
  leak rate over all other combinations = 0.
- C8. OR control leaks: identity OR consent opens in > 40% of
  single-factor cases (union of holes), while AND leaks 0 there.
- C9. Metric never gates: a perfect relevance score without consent
  stays closed, and a zero score with identity+consent opens.
- C10. Retry limit: after 3 failed attempts the gate locks; further
  attempts (even correct) stay closed until an epoch reset.
- C11. Revocation epoch: a token issued before an epoch bump is rejected
  after the bump; a fresh token in the new epoch opens.
- C12. Fail-closed queue: malformed/unknown requests in a review queue
  resolve closed, never open (0 opens over malformed cases).

## Security and ordering

- C13. Synthetic-only gate: scanning this package finds 0 forbidden
  private markers (list assembled in code, checked by run_all).
- C14. Share-safe allowlist view leaks 0 private fields; a naive
  full-record view leaks > 0 (control).
- C15. Stale-version guard: opening a superseded version is blocked and
  redirected to the current version; current version opens.
- C16. Deadline pulse ordering: ranking bubbles by pulse rate puts the
  most urgent bubble first with accuracy > 0.90 under noise
  (random = 1/10), and pulse rate is monotone in urgency.

Breaks kept. Zero external replication.
