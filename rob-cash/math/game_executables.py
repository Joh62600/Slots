from ways import evaluate
"""Rob Cash : remplissage du tiroir, gains par objet, clés violettes."""

import random
from game_calculations import GameCalculations
from drawer import ITEMS, fill
from src.calculations.statistics import get_random_outcome
from src.events.events import set_win_event, set_total_event, update_global_mult_event, update_freespin_event, freespin_end_event


class GameExecutables(GameCalculations):

    def add(self, event: dict):
        event = {"index": len(self.book.events), **event}
        self.book.add_event(event)

    def draw_drawer(self, forced_keys: int = 0, fixed=None):
        """Remplit le tiroir (RNG du SDK, graine = numéro de simulation) et émet l'événement reveal."""
        set_name = self.get_current_distribution_conditions()["item_set"][self.gametype]
        if set_name == "LOC":
            set_name = self.location_set
        elif set_name == "WCAP_LOC":
            set_name = "WCAP_" + self.location_set
        self.items = fill(random, self.config.item_weights[set_name], forced_keys, fixed)
        self.add({"type": "reveal", "gameType": self.gametype,
                  "items": [[it["id"], it["x"], it["y"]] for it in self.items]})

    def count_keys(self) -> int:
        return sum(1 for it in self.items if it["id"] == "K")

    def evaluate_drawer(self, result=None):
        """Paiement en ways (ways.py). En bonus, `result` = (total, gains) vient de bonus_rules.py
        et contient déjà les multiplicateurs propres au lieu."""
        if result is None:
            result = evaluate(self.items, self.global_multiplier)
        total, pays = result
        # Stake : chaque paiement doit être un multiple de 0,1 x mise. Le total de la fouille est arrondi
        # au 0,1 le plus proche (au moins 0,1 dès qu'il y a un gain) et l'écart est porté sur le plus gros gain.
        if total > 0:
            rounded = max(0.1, round(round(total * 10) / 10, 1))
            wins = [{**p, "win": int(round(p["win"] * 100))} for p in pays]
            diff = int(round(rounded * 100)) - sum(w["win"] for w in wins)
            if wins and diff:
                big = max(range(len(wins)), key=lambda i: wins[i]["win"])
                wins[big]["win"] += diff
            total = rounded
        else:
            wins = []
        self.win_manager.update_spinwin(total)
        if total > 0:
            self.add({"type": "winInfo", "totalWin": int(round(min(total, self.config.wincap) * 100)),
                      "multiplier": int(self.global_multiplier), "wins": wins})
            self.evaluate_wincap()
        if self.win_manager.spin_win > 0:
            set_win_event(self)
        set_total_event(self)
        self.win_manager.update_gametype_wins(self.gametype)

    def key_positions(self):
        return [[it["x"], it["y"]] for it in self.items if it["id"] == "K"]

    def trigger_freegame(self, n_keys: int):
        self.tot_fs = self.config.freespin_triggers[self.config.basegame_type][n_keys]
        # Lieu du braquage. Achat bonus : le lieu est fixé par le critère tiré (1 chance sur 5 chacun).
        # Bonus naturel : 3 clés = hôtel, 4 = commissariat, 5 = musée, 6 = casino, 7+ = banque.
        loc = self.get_current_distribution_conditions().get("location") or {3: "hotel", 4: "police", 5: "museum", 6: "casino"}.get(n_keys, "bank")
        self.location = loc
        self.record({"kind": n_keys, "symbol": "scatter", "gametype": self.gametype, "location": loc})
        self.location_set = {"hotel": "HOTEL", "police": "POLICE", "museum": "MUSEE", "casino": "CASINO", "bank": "BANQUE"}[loc]
        self.add({"type": "freeSpinTrigger", "totalFs": self.tot_fs, "location": loc, "positions": self.key_positions()})
        self.run_freespin()

    def update_freespin(self) -> None:
        self.fs += 1
        update_freespin_event(self)
        self.win_manager.reset_spin_win()

    def forced_key_count(self) -> int:
        cond = self.get_current_distribution_conditions()
        return get_random_outcome(cond["scatter_triggers"]) if cond["force_freegame"] else 0
