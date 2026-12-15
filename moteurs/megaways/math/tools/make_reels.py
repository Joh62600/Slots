"""Génère les bandes de rouleaux (reels/*.csv) à partir des poids de game_settings.py.

    python tools/make_reels.py            # graine 7 par défaut
    python tools/make_reels.py --seed 42

Règles : pas deux fois le même symbole d'affilée, scatters espacés d'au moins 8 cases
(donc jamais deux scatters visibles sur un même rouleau).
"""
import argparse
import csv
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import game_settings as gs  # noqa: E402


def build_strip(rng, weights, length, scatters, scatter="S"):
    syms = list(weights)
    strip = []
    for _ in range(length):
        choices = [s for s in syms if not strip or s != strip[-1]]
        strip.append(rng.choices(choices, [weights[s] for s in choices])[0])
    if scatters:
        gap = length // scatters
        for k in range(scatters):
            strip[k * gap + rng.randrange(max(1, gap - 8))] = scatter
    return strip


def write(path, columns):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for i in range(len(columns[0])):
            w.writerow([c[i] for c in columns])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    os.makedirs(gs.REELS_DIR, exist_ok=True)
    for name, weights in gs.STRIP_WEIGHTS.items():
        cols = [build_strip(rng, weights, gs.STRIP_LENGTH, gs.SCATTERS_PER_STRIP[name], gs.SCATTER)
                for _ in range(gs.NUM_REELS)]
        write(os.path.join(gs.REELS_DIR, f"{name}.csv"), cols)
        if gs.TOP_REELS:
            write(os.path.join(gs.REELS_DIR, f"TOP_{name}.csv"),
                  [build_strip(rng, gs.TOP_WEIGHTS[name], gs.STRIP_LENGTH, 0)])
        print("écrit", name)


if __name__ == "__main__":
    main()
