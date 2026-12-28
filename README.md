<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Holographic Info Bubbles

**For a five-year-old:** your folders float in glowing bubbles. Big bubbles
hold many folders. A bubble that pulses needs you soon. Touch a bubble and
it tells you the one next thing to do. Or just say the folder's name out
loud, and it pops up by itself.

**Pour un enfant de cinq ans :** tes dossiers flottent dans des bulles de
lumière. Les grosses bulles contiennent beaucoup de dossiers. Une bulle qui
pulse a besoin de toi bientôt. Touche une bulle, elle te dit la prochaine
chose à faire. Ou dis simplement le nom du dossier à voix haute, et il
apparaît tout seul.

## The concept / Le concept

A dossier-management interface built for speed and for an arm that hurts:

- **One floating bubble per dossier category.** Bubble size = how many
  dossiers live inside. Ten bubbles replace one long flat list.
- **Pulse = deadline.** The closer a deadline inside the bubble, the faster
  and brighter it pulses. Your eyes find urgency without reading.
- **Tap = next action.** Opening a bubble shows its key dossiers, their
  status, and exactly one next action per dossier, with minutes attached.
- **Voice shortcut.** Say a dossier name; the assistant pops it up with its
  link and next step. Zero searching, near-zero taps.

Une interface de gestion de dossiers pensée pour la vitesse et pour un bras
qui fait mal : une bulle flottante par catégorie (taille = nombre de
dossiers), pulse = échéance qui approche, toucher = prochaine action,
raccourci voix = le dossier apparaît quand on dit son nom.

## Synthetic demo only / Démo synthétique seulement

Everything in this package is **synthetic demo data**: invented categories,
invented dossiers, invented deadlines. There are no personal dossiers, no
real names, no real dates in here. The concept is public; the information
it manages stays private on the owner's machine. That separation is the
design: share the bubbles, never the contents.

Tout ici est **synthétique** : catégories, dossiers et échéances inventés.
Aucune donnée personnelle. Le concept est public; l'information reste
privée. On partage les bulles, jamais le contenu.

## Play with it / Joue avec

Open `index.html` in any browser. No build, no network, no external assets.
Bubbles float, can be dragged, and open a panel on tap/click showing
synthetic dossiers, status, and one next action each. A "voice shortcut"
box simulates saying a name: type a synthetic dossier name and it pops up.

Ouvre `index.html` dans un navigateur. Aucune installation, aucun réseau.
Les bulles flottent, se déplacent au doigt, et s'ouvrent au toucher.

## Retrieval-time model / Modèle de temps de recherche

`toy_retrieval_time.py` models finding one dossier among 327, three ways.
**This is a model with stated assumptions, not measured human data.**

Assumptions, frozen in the code before running:

- 327 dossiers in 10 categories (aggregate synthetic counts).
- Scanning one name in a flat list: 0.4 s mean (lognormal, sigma 0.5),
  target position uniform.
- Bubble route: 2.0 s to pick a bubble, then scan inside its category.
- Voice shortcut: 3.0 s to say the name + 1.0 s pop-up; 80% of asks hit a
  shortcut (Pareto assumption, stated, not measured), else fall back to
  bubbles.
- Seconds only; arm pain from tapping is real, extra, and unmodelled.

Model output (20,000 draws, seed 20261228):

| Route | Mean time to find one dossier |
|---|---|
| Flat list of 327 | **74.5 s** |
| 10 bubbles | **20.9 s** (3.6× faster) |
| Voice shortcut | **7.9 s** (9.4× faster) |

At 10 dossier asks a day, the model gives roughly 12 minutes a day flat
versus about 1.3 minutes by voice — over an hour a week, with near-zero
taps. Treat these as model numbers to test in real use, not as results
about people.

## What this is not

Not a hologram, not augmented reality, not a claim about brains or
consciousness. It is a glowing-bubble interface concept plus a small
retrieval-time model, built so a person with a painful arm can run a large
dossier collection by voice and by eye. Zero external replication.

## Measured toy audit / Audit mesuré

`PREREG.md` froze 16 claims before running. `run_all.py` double audit
(seed A 20261228, fresh seed B 777001): **15/16 + 15/16**, breaks kept.

Passed both: retrieval bubbles/voice vs flat; layered-state entropy
3.00 bits with collapse accuracy 0.959/0.960; nested depth-3 retrieval
8.2 s vs flat-1000/4 50.1 s (model); identity diversity preserved
1.355 -> 1.287; dual gate identity AND consent leaks 0 while the OR
control leaks 1.00; metric never gates; retry lockout; revocation
epoch; fail-closed queue 0/8 malformed opens; synthetic-only scan
0 forbidden markers; share-safe allowlist leaks 0 private fields
(naive view leaks 5); stale-version guard blocks and redirects.
Audit hash chain detects tampering.

**Break kept, both seeds:** C16 deadline-pulse top-1 accuracy
0.895 / 0.898, under the frozen 0.90 bar (pulse rate itself is
monotone in urgency). Noise at this level sometimes crowns the
second-most-urgent bubble. Bar not moved.


## Deep round (make100) / Ronde profonde

`deep/PREREG_DEEP.md` froze 12 more claims before running, fresh seeds
20261229 / 888001, attacking the C16 break and gate/security edges.
`deep/run_deep.py`: **11/12 + 11/12**, breaks kept.

- C16 pulse break repaired by mechanism, bar unmoved: averaging 3
  pulse looks in log domain gives top-1 **0.938 / 0.936** (cost: 3x
  observation time, stated); shuffled-urgency sham 0.102 / 0.104.
  A steeper pulse law also passes single-look (0.948 / 0.942) but its
  dynamic range grows 40x -> 1627x (saturation trade-off).
- Imperfect reviewer error passes through ~1:1 (e=0.05 -> leak
  0.050 / 0.048); two reviewers AND: 0.0024 / 0.0027 (~e^2).
- Correlated compromise: independent leaks 0.091 / 0.092 (~p^2),
  correlated 0.305 / 0.301; step-up third factor cuts it to
  0.088 / 0.092.
- Depth-5 nesting (100,000 dossiers): 12.2 s model vs flat/100
  200.0 s. Lockout must be global: per-bubble lockout gives a rotating
  attacker 30 guesses, global gives 3. Shallow allowlist leaks 15
  nested private fields, recursive allowlist leaks 0. Audit-chain
  truncation verifies internally and is caught only against an
  anchored head.

**Break kept, both seeds:** D9 depth-5 pick success at 0.95 accuracy
per level is 0.773 / 0.777, under the frozen 0.90 bar. Depth compounds
pick error: deep nesting is fast, but each level must be near-certain
or voice shortcut must bypass levels. Bar not moved.

## Files

- `index.html` — standalone playable synthetic demo (superposition
  ghost layers, private-bubble identity+consent lock).
- `PREREG.md` — 16 frozen claims.
- `bubbles.py` — layered states, dual gate, security guards, claims.
- `run_all.py` — fresh-seed double audit.
- `toy_retrieval_time.py` — the model above, assumptions in the docstring.
- `deep/` — make100 deep round: prereg, audit, runner, tests (11/12 + 11/12).
- `tests/` — extensive tests for model, layers, gate, security.
- `CITATION.cff`, `.zenodo.json` — citation/archiving metadata, v1.0.0.
  No DOI yet; one appears only after a release is archived.

## Licence

AGPL-3.0-only. Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP).
