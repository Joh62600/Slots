"""Rob Cash : actions de jeu."""

from game_calculations import GameCalculations
from src.calculations.scatter import Scatter
from src.events.events import (
    set_win_event,
    set_total_event,
    win_info_event,
    update_global_mult_event,
    update_freespin_event,
)


class GameExecutables(GameCalculations):

    def evaluate_drawer(self):
        """Compte les objets du tiroir, paie ceux qui atteignent un palier (multiplicateur global appliqué)."""
        self.win_data = Scatter.get_scatterpay_wins(self.config, self.board, global_multiplier=self.global_multiplier)
        Scatter.record_scatter_wins(self)
        self.win_manager.update_spinwin(self.win_data["totalWin"])
        if self.win_data["totalWin"] > 0:
            win_info_event(self)
            self.evaluate_wincap()
        if self.win_manager.spin_win > 0:
            set_win_event(self)
        set_total_event(self)
        self.win_manager.update_gametype_wins(self.gametype)

    def add_safes_to_multiplier(self):
        """Bonus : chaque coffre visible ajoute +1 au multiplicateur, qui reste acquis jusqu'à la fin."""
        n = self.count_special_symbols("scatter")
        if n > 0:
            self.global_multiplier += n
            update_global_mult_event(self)

    def update_freespin(self) -> None:
        self.fs += 1
        update_freespin_event(self)
        self.win_manager.reset_spin_win()
        self.win_data = {}
