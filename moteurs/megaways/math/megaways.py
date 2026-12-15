"""Moteur Megaways pur : plateau à hauteurs variables, rouleau du haut, ways, cascades.

Ce module ne dépend pas du Math SDK. Il est utilisé par le jeu SDK (game_executables.py),
par le simulateur rapide (tools/quick_sim.py) et par les tests.

Conventions
-----------
- `board[reel][row]` : symboles d'un rouleau, row 0 = en haut.
- `top[i]` : rouleau horizontal du haut. La case i est posée au-dessus du rouleau `top_reels[i]`.
  Une case du haut se note (reel, -1) dans les positions.
- Les gains sont en x mise totale. Les ways comptent le symbole et le wild, rouleau par rouleau,
  en partant du rouleau 1, avec la case du haut ajoutée aux rouleaux qu'elle couvre.
"""

from __future__ import annotations

import csv
import random as _random
from dataclasses import dataclass, field


# --------------------------------------------------------------------------- #
#  Bandes de rouleaux
# --------------------------------------------------------------------------- #

def read_strips(path: str) -> list[list[str]]:
    """Lit un CSV au format du SDK (une colonne par rouleau, une ligne par position)."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.reader(f) if r]
    n = len(rows[0])
    return [[rows[i][c].strip() for i in range(len(rows))] for c in range(n)]


def weighted(rng, weights: dict):
    """Tirage pondéré dans un dict {valeur: poids}."""
    total = sum(weights.values())
    x = rng.random() * total
    for k, w in weights.items():
        x -= w
        if x < 0:
            return k
    return k  # arrondi flottant


# --------------------------------------------------------------------------- #
#  Plateau
# --------------------------------------------------------------------------- #

@dataclass
class Board:
    reels: list[list[str]]                 # symboles visibles par rouleau
    top: list[str] | None                  # rouleau du haut (ou None)
    stops: list[int]                       # position de la 1re case visible sur chaque bande
    top_stop: int = 0                      # position de la 1re case du haut sur sa bande
    strips: list[list[str]] = field(default_factory=list, repr=False)
    top_strip: list[str] | None = field(default=None, repr=False)

    @property
    def heights(self) -> list[int]:
        return [len(r) for r in self.reels]

    def copy(self) -> "Board":
        return Board([list(r) for r in self.reels], list(self.top) if self.top else None,
                     list(self.stops), self.top_stop, self.strips, self.top_strip)


class MegawaysEngine:
    """Toute la logique d'un Megaways, paramétrée par un dict de réglages (voir game_config.py)."""

    def __init__(self, paytable: dict, wild: str = "W", scatter: str = "S",
                 top_reels: list[int] | None = None, min_kind: int = 3):
        # paytable : {(kind, symbole): gain par way}
        self.paytable = paytable
        self.wild = wild
        self.scatter = scatter
        self.top_reels = top_reels or []
        self.min_kind = min_kind
        self.paying = sorted({s for (_, s) in paytable})

    # ----- tirage ---------------------------------------------------------- #

    def spin(self, rng, strips, height_weights, top_strip=None) -> Board:
        """Tire les hauteurs puis les arrêts des bandes. `height_weights[reel]` = {hauteur: poids}."""
        reels, stops = [], []
        for r, strip in enumerate(strips):
            h = weighted(rng, height_weights[r])
            p = rng.randrange(len(strip))
            stops.append(p)
            reels.append([strip[(p + i) % len(strip)] for i in range(h)])
        top, tstop = None, 0
        if top_strip and self.top_reels:
            tstop = rng.randrange(len(top_strip))
            top = [top_strip[(tstop + i) % len(top_strip)] for i in range(len(self.top_reels))]
        return Board(reels, top, stops, tstop, strips, top_strip)

    def force_scatters(self, rng, board: Board, count: int, filler: list[str]) -> None:
        """Place exactement `count` scatters sur `count` rouleaux différents (un par rouleau).
        Les autres scatters du plateau sont remplacés par un symbole de `filler`."""
        for r, reel in enumerate(board.reels):
            for i, s in enumerate(reel):
                if s == self.scatter:
                    reel[i] = rng.choice(filler)
        if board.top:
            board.top = [rng.choice(filler) if s == self.scatter else s for s in board.top]
        for r in rng.sample(range(len(board.reels)), count):
            board.reels[r][rng.randrange(len(board.reels[r]))] = self.scatter

    # ----- lecture --------------------------------------------------------- #

    def column(self, board: Board, reel: int) -> list[tuple[str, tuple[int, int]]]:
        """Cases d'un rouleau, case du haut comprise, avec leur position."""
        cells = [(s, (reel, row)) for row, s in enumerate(board.reels[reel])]
        if board.top and reel in self.top_reels:
            cells.insert(0, (board.top[self.top_reels.index(reel)], (reel, -1)))
        return cells

    def total_ways(self, board: Board) -> int:
        n = 1
        for r in range(len(board.reels)):
            n *= len(self.column(board, r))
        return n

    def scatter_positions(self, board: Board) -> list[list[int]]:
        out = []
        for r in range(len(board.reels)):
            out += [list(p) for s, p in self.column(board, r) if s == self.scatter]
        return out

    def evaluate(self, board: Board, multiplier: int = 1) -> tuple[float, list[dict]]:
        """Gains en ways. Retourne (total, liste des gains)."""
        wins, total = [], 0.0
        first = {s for s, _ in self.column(board, 0)}
        for sym in self.paying:
            if sym not in first and self.wild not in first:
                continue
            if sym == self.wild:
                continue
            ways, kind, positions = 1, 0, []
            for r in range(len(board.reels)):
                hit = [p for s, p in self.column(board, r) if s == sym or s == self.wild]
                if not hit:
                    break
                kind += 1
                ways *= len(hit)
                positions += hit
            pay = self.paytable.get((kind, sym))
            if kind >= self.min_kind and pay:
                base = round(pay * ways, 2)
                win = round(base * multiplier, 2)
                total += win
                wins.append({"symbol": sym, "kind": kind, "ways": ways, "win": win,
                             "baseWin": base, "multiplier": multiplier,
                             "positions": [list(p) for p in positions]})
        return round(total, 2), wins

    # ----- cascade --------------------------------------------------------- #

    def tumble(self, board: Board, wins: list[dict]) -> dict:
        """Retire les cases gagnantes. Sur les rouleaux, les symboles restants tombent et les nouveaux
        arrivent du haut (on remonte la bande). Sur le rouleau du haut, les symboles restants glissent
        vers la gauche et les nouveaux entrent par la droite. Retourne le détail pour le front."""
        gone = {tuple(p) for w in wins for p in w["positions"]}
        new_syms = [[] for _ in board.reels]
        for r, reel in enumerate(board.reels):
            keep = [s for row, s in enumerate(reel) if (r, row) not in gone]
            n = len(reel) - len(keep)
            strip = board.strips[r]
            for _ in range(n):
                board.stops[r] = (board.stops[r] - 1) % len(strip)
                new_syms[r].insert(0, strip[board.stops[r]])
            board.reels[r] = new_syms[r] + keep
        new_top = []
        if board.top:
            keep = [s for i, s in enumerate(board.top) if (self.top_reels[i], -1) not in gone]
            n = len(board.top) - len(keep)
            ts = board.top_strip
            for k in range(n):
                new_top.append(ts[(board.top_stop + len(board.top) + k) % len(ts)])
            board.top_stop = (board.top_stop + n) % len(ts)
            board.top = keep + new_top
        return {"explode": sorted([list(p) for p in gone]), "newSymbols": new_syms, "newTop": new_top}


def demo(seed: int = 1):
    """Petit essai en console : python megaways.py"""
    import game_settings as gs
    eng = MegawaysEngine(gs.PAYTABLE, gs.WILD, gs.SCATTER, gs.TOP_REELS, gs.MIN_KIND)
    strips, top = gs.load_strips("BR0")
    b = eng.spin(_random.Random(seed), strips, gs.HEIGHTS["basegame"], top)
    print("hauteurs", b.heights, "haut", b.top, "ways", eng.total_ways(b))
    for r in b.reels:
        print(" ", r)
    print(eng.evaluate(b))


if __name__ == "__main__":
    demo()
