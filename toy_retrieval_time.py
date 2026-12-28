# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Toy model: time to find one dossier, three ways.

MODEL, not measured human data. Assumptions frozen here BEFORE running:
- 327 dossiers in 10 categories, aggregate synthetic counts only.
- Scanning one name in a flat list: 0.4 s mean (lognormal, sigma 0.5).
  Target position uniform in the list.
- Bubble route: pick 1 of 10 bubbles = 2.0 s, then scan inside the
  category (target category drawn proportional to its count).
- Voice shortcut: say the name 3.0 s + pop-up 1.0 s; assume 80% of asks
  hit a shortcut (Pareto assumption, stated, not measured), else fall
  back to bubbles.
- Seconds only; arm pain from scanning/tapping is extra and unmodelled.
"""
import numpy as np

COUNTS = np.array([2, 1, 76, 30, 27, 132, 40, 1, 0, 18])  # synthetic
TOTAL = int(COUNTS.sum())  # 327
SCAN = 0.4
SEED = 20261228
N = 20000


def simulate(seed=SEED, n=N):
    """Return dict of mean retrieval seconds per route."""
    rng = np.random.default_rng(seed)

    def scan_time(n_items, size):
        pos = rng.integers(1, n_items + 1, size)
        per = rng.lognormal(np.log(SCAN), 0.5, size)
        return pos * per

    flat = scan_time(TOTAL, n)

    cats = rng.choice(len(COUNTS), n, p=COUNTS / TOTAL)
    bubble = np.empty(n)
    for c, count in enumerate(COUNTS):
        mask = cats == c
        if count == 0:
            bubble[mask] = 2.0
        else:
            bubble[mask] = 2.0 + scan_time(count, int(mask.sum()))

    voice_hit = rng.random(n) < 0.80
    voice = np.where(voice_hit, 4.0, bubble + 3.0)

    return {
        "flat": flat,
        "bubbles": bubble,
        "voice": voice,
    }


def main():
    routes = simulate()
    labels = [("flat list 327", "flat"), ("10 bubbles", "bubbles"),
              ("voice shortcut (80% hit)", "voice")]
    for label, key in labels:
        t = routes[key]
        print(f"{label:26s} mean {t.mean():6.1f}s  "
              f"median {np.median(t):6.1f}s  "
              f"p90 {np.percentile(t, 90):6.1f}s")
    flat, bubble, voice = (routes[k].mean() for k in
                           ("flat", "bubbles", "voice"))
    print(f"voice vs flat: {flat/voice:.1f}x faster (model)")
    print(f"bubbles vs flat: {flat/bubble:.1f}x faster (model)")
    print("Assumes 10 dossier asks/day: flat "
          f"{flat*10/60:.0f} min/day vs voice {voice*10/60:.1f} min/day")
    print("Model with stated assumptions, not measured human data.")


if __name__ == "__main__":
    main()
