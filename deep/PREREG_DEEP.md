<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration — Deep round (make100), Holographic Info Bubbles

Frozen 2026-12-28 before running `deep/run_deep.py`. Classical toy/model
only, synthetic data only, no quantum claim. Bars frozen; breaks kept,
never re-barred. Fresh seeds, disjoint from base audit: deep A seed
20261229, deep B seed 888001. A claim passes a set only if its bar is met
on that set.

Target 1 is the base break C16 (pulse top-1 0.895/0.898, bar > 0.90).
The bar does not move; the mechanism may change, with its cost stated.

- D1. Pulse fix by averaging: observing each pulse rate 3 times and
  averaging in log domain (same noise sigma 0.15 per look, cost = 3x
  observation time, stated) raises top-1 accuracy above the frozen
  0.90 bar.
- D2. Sham control: shuffled urgency labels with the same averaged
  observations give top-1 accuracy < 0.20 (random = 0.10), so D1 is
  signal, not procedure.
- D3. Pulse fix alternative, steeper rate law (rate ~ 1/(0.25+days)^2,
  single look): top-1 accuracy above 0.90 without extra observation
  cost, but rate dynamic range (max/min over 0.5..30 days) grows by
  more than 10x versus base law (saturation trade-off, stated).
- D4. Imperfect reviewer pass-through: a review queue whose reviewer
  wrongly approves malformed requests with probability e = 0.05 leaks
  at rate within [e-0.02, e+0.02] (error passes through ~1:1; the gate
  cannot be better than its reviewer).
- D5. Two independent reviewers, both must approve (AND): leak rate
  < e^2 + 0.01 with e = 0.05 each.
- D6. Correlated compromise: identity and consent each leak with
  p = 0.30. Independent leaks give AND false-accept within
  [p^2-0.03, p^2+0.03]; perfectly correlated leaks (one event takes
  both) give false-accept > 2 x p^2.
- D7. Step-up third factor under correlated compromise (p = 0.30
  correlated pair, third factor independent p = 0.30): false-accept
  < 0.5 x correlated-pair false-accept.
- D8. Nested depth 5, branching 10 (100,000 dossiers): model retrieval
  time < flat list of 100,000 / 100.
- D9. Depth error compounding: per-level pick accuracy 0.95 gives
  depth-5 end-to-end success > 0.90. (Expected hard: 0.95^5 = 0.774.
  Frozen anyway; a break here is the honest depth ceiling.)
- D10. Retry lockout scope: lockout counted per bubble lets a
  distributed attacker get 3 tries x 10 bubbles = 30 guesses before
  any lock; global lockout caps total guesses at 3. Claim: global
  total <= 3 and per-bubble total >= 30 under the same attack script.
- D11. Nested share-safe view: a shallow allowlist view leaks private
  fields nested one level down (> 0 leaks); a recursive allowlist
  view leaks 0 at any depth tested (depth 3).
- D12. Audit chain truncation: truncating the log and presenting the
  truncated head verifies internally (True) but mismatches the stored
  original head; claim: internal verify True AND head mismatch
  detected, i.e. truncation is only caught against an anchored head.

Breaks kept. Zero external replication.
