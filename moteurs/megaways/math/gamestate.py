"""Partie Megaways pour le Math SDK : la logique est dans round.py, ce fichier la branche sur le SDK."""

import random
from game_override import GameStateOverride
from src.calculations.statistics import get_random_outcome
from round import Round


class GameState(GameStateOverride):

    def run_spin(self, sim: int, simulation_seed=None):
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            cond = self.get_current_distribution_conditions()
            names = {gt: get_random_outcome(w) for gt, w in cond["reel_weights"].items()}
            names.setdefault(self.config.freegame_type, "FR0")
            force = get_random_outcome(cond["scatter_triggers"]) if cond["force_freegame"] else 0

            result = Round(random, names).play(force_scatters=force, allow_natural_trigger=False)
            if not result["valid"]:
                self.repeat = True
                continue
            self.apply_result(result)
            self.evaluate_finalwin()
            self.check_repeat()
        self.imprint_wins()

    def run_freespin(self):
        """Les free spins sont joués dans round.py (méthode exigée par le SDK)."""
