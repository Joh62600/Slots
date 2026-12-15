"""Passe le résultat de round.py au SDK : events du book, gains, statistiques."""

from game_calculations import GameCalculations


class GameExecutables(GameCalculations):

    def apply_result(self, result: dict):
        for event in result["events"]:
            self.book.add_event(event, copy=False)
        wm = self.win_manager
        for gametype, key in ((self.config.basegame_type, "base"), (self.config.freegame_type, "free")):
            wm.reset_spin_win()
            wm.update_spinwin(result[key])
            wm.update_gametype_wins(gametype)
        wm.reset_spin_win()
        self.wincap_triggered = result["wincap"]
        for rec in result["records"]:
            self.record(rec)
        if result["triggered"]:
            self.triggered_freegame = True
            self.record({"kind": result["scatters"], "symbol": "scatter", "gametype": self.config.basegame_type})
