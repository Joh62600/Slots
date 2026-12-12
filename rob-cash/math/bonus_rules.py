"""Règles des 5 bonus de Rob Cash (une mécanique par univers).

Utilisé par le Math SDK (gamestate.py) et par les simulations rapides : même code, mêmes résultats.
  hotel  : wilds multiplicateurs collants (x2/x3/x5/x10) ; un objet touchant plusieurs wilds est multiplié par leur produit (max x1000)
  museum : bonus « livre » ; un objet est choisi au départ, chaque fois qu'il tombe il s'étend sur le bric-à-brac de sa ligne ;
           chaque clé ajoute +1 au multiplicateur
  casino : affiche VS ; chaque affiche lance un duel Rob contre l'Inspecteur, le multiplicateur du gagnant s'applique à la fouille
  police : bounty mystère ; les caisses mystère révèlent toutes le même prix et font monter la prime (multiplicateur) de +1 chacune
  bank   : piratage de coffres ; les coffres restent en place avec 3 verrous, chaque clé USB pirate retire un verrou à tous,
           un coffre ouvert paie son prix x multiplicateur ; chaque clé violette ajoute +1 au multiplicateur
"""
from drawer import ITEMS, ROWS
from ways import evaluate, FAMILY, book_pay

WILD_IDS = {"WL2": 2, "WL3": 3, "WL5": 5, "WL10": 10}
BOOK_PICK = {"U9": 40, "U8": 35, "D": 25}
VS_MULT = {2: 30, 3: 25, 5: 20, 10: 14, 25: 7, 50: 3, 100: 1}
MYSTERY = {"C": 26, "X3": 22, "A1": 18, "R": 14, "B6": 10, "D": 6, "WL": 4}  # symbole révélé par les caisses mystère
SAFE_PRIZE = {5: 35, 10: 25, 25: 18, 50: 12, 100: 6, 250: 3, 1000: 1}
SAFE_LOCKS = 3


def pick(rng, dist):
    r = rng.random() * sum(dist.values())
    for k, v in dist.items():
        r -= v
        if r < 0:
            return k
    return k


def touches(a, b):
    """Vrai si l'objet a touche l'objet b (cases voisines, diagonales comprises)."""
    aw, ah, _ = ITEMS[a["id"]]
    bw, bh, _ = ITEMS[b["id"]]
    return not (a["x"] > b["x"] + bw or b["x"] > a["x"] + aw or a["y"] > b["y"] + bh or b["y"] > a["y"] + ah)


class Bonus:
    def __init__(self, loc, rng):
        self.loc, self.rng = loc, rng
        self.mult = 1
        self.wilds = []
        self.safes = []  # {"x","y","locks","prize"}
        self.book = pick(rng, BOOK_PICK) if loc == "museum" else None
        self.start_events = [{"type": "bookSymbol", "item": self.book}] if self.book else []

    def fixed(self):
        if self.loc == "hotel":
            return [dict(w) for w in self.wilds]
        if self.loc == "bank":
            return [{"id": "SF", "x": s["x"], "y": s["y"]} for s in self.safes]
        return None

    def resolve(self, items, keys):
        """Applique la règle du lieu après le remplissage, puis paie en ways (ways.py).
        Renvoie (événements, gains, multiplicateur affiché, total en x mise)."""
        ev, loc, extra, override, mult = [], self.loc, [], {}, 1

        if loc == "hotel":
            have = {(w["x"], w["y"]) for w in self.wilds}
            self.wilds += [{"id": it["id"], "x": it["x"], "y": it["y"]} for it in items
                           if it["id"] in WILD_IDS and (it["x"], it["y"]) not in have]
            ev.append({"type": "stickyItems", "positions": [[w["x"], w["y"]] for w in self.wilds]})
            shown = len(self.wilds)

        elif loc == "museum":
            if keys:
                self.mult += keys
                ev.append({"type": "updateGlobalMult", "globalMult": self.mult})
            cols = sorted({it["x"] + i for it in items if it["id"] == self.book for i in range(ITEMS[it["id"]][0])})
            mult = shown = self.mult
            if len(cols) >= 3:
                # le livre s'étend sur ses colonnes entières (après le paiement normal) et paie n'importe où
                ev.append({"type": "expand", "item": self.book, "cols": cols})
                bp = book_pay(self.book, cols, mult)
                extra.append(bp)

        elif loc == "casino":
            vs = [it for it in items if it["id"] == "VS"]
            if vs:
                duels = []
                for it in vs:
                    a, b = pick(self.rng, VS_MULT), pick(self.rng, VS_MULT)
                    side = 0 if self.rng.random() < 0.5 else 1
                    m = (a, b)[side]
                    duels.append([a, b, side, it["x"]])
                    for y in range(ROWS):
                        override[(it["x"], y)] = "WX%d" % m  # toute la colonne devient wild xm
                ev.append({"type": "vsDuel", "duels": duels})
            shown = max([d[d[2]] for d in duels], default=1) if vs else 1

        elif loc == "police":
            my = [it for it in items if it["id"] == "MY"]
            if my:
                sym = pick(self.rng, MYSTERY)
                self.mult += len(my)
                for it in my:
                    override[(it["x"], it["y"])] = sym
                ev.append({"type": "mysteryReveal", "item": sym, "cells": [[it["x"], it["y"]] for it in my],
                           "bounty": self.mult})
            mult = shown = self.mult

        elif loc == "bank":
            if keys:
                self.mult += keys
                ev.append({"type": "updateGlobalMult", "globalMult": self.mult})
            have = {(s["x"], s["y"]) for s in self.safes}
            for it in items:
                if it["id"] == "SF" and (it["x"], it["y"]) not in have:
                    self.safes.append({"x": it["x"], "y": it["y"], "locks": SAFE_LOCKS, "prize": pick(self.rng, SAFE_PRIZE)})
            hacks = sum(1 for it in items if it["id"] == "HK")
            for s in self.safes:
                s["locks"] = max(0, s["locks"] - hacks)
            opened = [s for s in self.safes if s["locks"] == 0]
            ev.append({"type": "hack", "hacks": hacks, "safes": [[s["x"], s["y"], s["locks"]] for s in self.safes],
                       "opened": [[s["x"], s["y"], int(round(s["prize"] * 100))] for s in opened]})
            for s in opened:
                extra.append({"symbol": "safe", "kind": 0, "ways": 0, "win": round(s["prize"] * self.mult, 2),
                              "positions": [[s["x"], s["y"]]]})
            self.safes = [s for s in self.safes if s["locks"] > 0]
            ev.append({"type": "stickyItems", "positions": [[s["x"], s["y"]] for s in self.safes]})
            mult = shown = self.mult

        total, wins = evaluate(items, mult, override)
        wins += extra
        total = round(total + sum(w["win"] for w in extra), 2)
        return ev, wins, shown, total
