"""Simulateur rapide, sans le Math SDK : estime le RTP brut, la fréquence des free spins, etc.
Sert à régler les bandes et les gains avant de lancer le SDK (qui optimise ensuite le RTP exact).

    python tools/quick_sim.py --spins 200000
    python tools/quick_sim.py --bonus 5000      # simule l'achat des free spins
"""
import argparse
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import game_settings as gs  # noqa: E402
from round import play_round  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spins", type=int, default=100_000)
    ap.add_argument("--bonus", type=int, default=0, help="nombre d'achats de free spins à simuler")
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    t = time.time()
    if a.bonus:
        wins = [play_round(rng, force_scatters=rng.choice([4, 4, 4, 5, 5, 6]))["win"] for _ in range(a.bonus)]
        print(f"achat bonus : gain moyen {sum(wins)/len(wins):.1f}x pour un prix de {gs.BONUS_BUY_COST}x, "
              f"max {max(wins):.0f}x, {time.time()-t:.0f}s")
        return
    tot = base = fs = hits = trig = 0
    big = 0
    for _ in range(a.spins):
        r = play_round(rng)
        tot += r["win"]; base += r["base"]; fs += r["free"]
        hits += r["win"] > 0; trig += r["triggered"]; big = max(big, r["win"])
    n = a.spins
    print(f"{n} tours en {time.time()-t:.0f}s")
    print(f"RTP brut {tot/n:.2%} (base {base/n:.2%}, free spins {fs/n:.2%})")
    print(f"hit rate 1 sur {n/max(hits,1):.2f}, free spins 1 sur {n/max(trig,1):.0f}, plus gros gain {big:.1f}x")


if __name__ == "__main__":
    main()
