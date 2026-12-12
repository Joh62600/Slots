from game_override import GameStateOverride
from src.events.events import update_global_mult_event, freespin_end_event, set_total_event
from src.calculations.statistics import get_random_outcome
from drawer import ITEMS
import random
from bonus_rules import Bonus


class GameState(GameStateOverride):
    """Un tour de Rob Cash, sans état entre deux tours."""

    def run_spin(self, sim: int, simulation_seed=None):
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            self.draw_drawer(self.forced_key_count())
            self.evaluate_drawer()
            n_keys = self.count_keys()
            if n_keys >= 3:
                if self.get_current_distribution_conditions()["force_freegame"]:
                    self.trigger_freegame(n_keys)
                else:
                    self.repeat = True  # bonus naturel interdit dans ce critère : on retire
            self.evaluate_finalwin()
            self.check_repeat()
        self.imprint_wins()

    def run_freespin(self):
        """Fouilles gratuites : la règle de chaque lieu est dans bonus_rules.py."""
        self.reset_fs_spin()
        bonus = Bonus(self.location, random)
        for e in bonus.start_events:
            self.add(e)
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_drawer(0, bonus.fixed())
            k = self.count_keys()
            events, pays, shown, total = bonus.resolve(self.items, k)
            for e in events:
                self.add(e)
            self.global_multiplier = shown
            self.evaluate_drawer((total, pays))
            if k >= 3:
                self.tot_fs += self.config.freespin_triggers[self.config.freegame_type][k]
                self.add({"type": "freeSpinRetrigger", "totalFs": self.tot_fs, "positions": self.key_positions()})
        freespin_end_event(self)
