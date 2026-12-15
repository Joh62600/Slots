"""Une partie complète de Megaways (jeu de base + free spins), sans le Math SDK.

`play_round` renvoie les événements du book (même format que celui lu par le front) et les gains.
Le jeu SDK (gamestate.py) appelle cette même fonction : il n'y a qu'une seule logique de jeu.
"""

from __future__ import annotations

import game_settings as gs
from megaways import MegawaysEngine

ENGINE = MegawaysEngine(gs.PAYTABLE, gs.WILD, gs.SCATTER, gs.TOP_REELS, gs.MIN_KIND)
_STRIPS: dict = {}


def strips(name):
    if name not in _STRIPS:
        _STRIPS[name] = gs.load_strips(name)
    return _STRIPS[name]


def cents(x: float) -> int:
    return int(round(x * 100))


def round_tenth(x: float) -> float:
    """Stake Engine : chaque paiement est un multiple de 0,1 x mise (au moins 0,1 s'il y a un gain)."""
    if x <= 0:
        return 0.0
    return max(0.1, round(round(x * 10) / 10, 1))


class Round:
    def __init__(self, rng, strip_names=None):
        self.rng = rng
        self.names = strip_names or {"basegame": "BR0", "freegame": "FR0"}
        self.events: list[dict] = []
        self.total = 0.0           # gain total de la partie (plafonné)
        self.wins = {"basegame": 0.0, "freegame": 0.0}
        self.multiplier = 1
        self.wincap = False
        self.fs = self.tot_fs = 0
        self.triggered = False
        self.trigger_count = 0
        self.records: list[dict] = []   # statistiques par symbole (feuille de stats du SDK)

    # ----------------------------------------------------------------------- #
    def add(self, event: dict):
        self.events.append({"index": len(self.events), **event})

    def board_json(self, b):
        return {"board": [list(r) for r in b.reels], "top": list(b.top) if b.top else None,
                "heights": b.heights, "ways": ENGINE.total_ways(b)}

    def anticipation(self, b) -> list[int]:
        """Rouleaux à faire tourner plus longtemps : ceux qui suivent le 3e scatter (il en faut 4)."""
        need = min(gs.FS_TRIGGER) - 1
        out, seen, count = [0] * len(b.reels), 0, 0
        for r in range(len(b.reels)):
            if seen >= need:
                count += 1
                out[r] = count
            seen += sum(1 for s, _ in ENGINE.column(b, r) if s == gs.SCATTER)
        return out

    # ----------------------------------------------------------------------- #
    def spin(self, gametype: str, force_scatters: int = 0):
        """Un tour : tirage, gains, cascades jusqu'à ce qu'il n'y ait plus de gain."""
        mset = gs.MULTIPLIER[gametype]
        if not mset["persist"]:
            self.multiplier = mset["start"]  # sinon il continue depuis le tour précédent
        main, top = strips(self.names[gametype])
        b = ENGINE.spin(self.rng, main, gs.HEIGHTS[gametype], top)
        if force_scatters:
            ENGINE.force_scatters(self.rng, b, force_scatters, gs.LOW_SYMBOLS)
        self.add({"type": "reveal", "gameType": gametype, **self.board_json(b),
                  "anticipation": self.anticipation(b)})
        spin_win = 0.0
        while not self.wincap:
            _, wins = ENGINE.evaluate(b, self.multiplier)
            if not wins:
                break
            step = round_tenth(sum(w["win"] for w in wins))
            step = min(step, round(gs.WINCAP - self.total, 2))
            # l'arrondi (et le plafond) est porté sur le plus gros gain pour que la somme tombe juste
            wc = [cents(w["win"]) for w in wins]
            big = max(range(len(wc)), key=lambda i: wc[i])
            wc[big] += cents(step) - sum(wc)
            self.add({"type": "winInfo", "totalWin": cents(step), "multiplier": self.multiplier,
                      "wins": [{"symbol": w["symbol"], "kind": w["kind"], "ways": w["ways"],
                                "win": wc[i], "positions": w["positions"]} for i, w in enumerate(wins)]})
            self.records += [{"kind": w["kind"], "symbol": w["symbol"], "gametype": gametype} for w in wins]
            spin_win = round(spin_win + step, 2)
            self.total = round(self.total + step, 2)
            self.add({"type": "updateTumbleWin", "amount": cents(spin_win)})
            if self.total >= gs.WINCAP:
                self.wincap = True
                self.add({"type": "wincap", "amount": cents(gs.WINCAP)})
                break
            detail = ENGINE.tumble(b, wins)
            self.add({"type": "tumbleBoard", **detail, "ways": ENGINE.total_ways(b)})
            if mset["increment"]:
                self.multiplier += mset["increment"]
                self.add({"type": "updateGlobalMult", "globalMult": self.multiplier})
        self.wins[gametype] = round(self.wins[gametype] + spin_win, 2)
        if spin_win > 0:
            self.add({"type": "setWin", "amount": cents(spin_win)})
        self.add({"type": "setTotalWin", "amount": cents(self.total)})
        return b, spin_win

    # ----------------------------------------------------------------------- #
    def play(self, force_scatters: int = 0, allow_natural_trigger: bool = True) -> dict:
        b, _ = self.spin("basegame", force_scatters)
        scat = ENGINE.scatter_positions(b)
        valid = True
        if len(scat) >= min(gs.FS_TRIGGER) and not self.wincap:
            if force_scatters or allow_natural_trigger:
                self.free_spins(len(scat), scat)
            else:
                valid = False  # le SDK rejoue ce tirage : ce critère ne doit pas contenir de free spins
        elif force_scatters:
            valid = False
        return {"events": self.events, "win": self.total, "base": self.wins["basegame"],
                "free": self.wins["freegame"], "triggered": self.triggered,
                "scatters": self.trigger_count, "records": self.records, "wincap": self.wincap, "valid": valid}

    def free_spins(self, count: int, positions):
        self.triggered = True
        self.trigger_count = count
        self.tot_fs = gs.FS_TRIGGER[min(count, max(gs.FS_TRIGGER))]
        self.multiplier = gs.MULTIPLIER["freegame"]["start"]
        self.add({"type": "freeSpinTrigger", "totalFs": self.tot_fs, "positions": positions})
        while self.fs < self.tot_fs and not self.wincap:
            self.fs += 1
            self.add({"type": "updateFreeSpin", "amount": self.fs, "total": self.tot_fs})
            b, _ = self.spin("freegame")
            scat = ENGINE.scatter_positions(b)
            if len(scat) >= min(gs.FS_RETRIGGER) and not self.wincap:
                self.tot_fs += gs.FS_RETRIGGER[min(len(scat), max(gs.FS_RETRIGGER))]
                self.add({"type": "freeSpinRetrigger", "totalFs": self.tot_fs, "positions": scat})
        self.add({"type": "freeSpinEnd", "amount": cents(self.wins["freegame"])})


def play_round(rng, force_scatters: int = 0, allow_natural_trigger: bool = True, strip_names=None) -> dict:
    return Round(rng, strip_names).play(force_scatters, allow_natural_trigger)
