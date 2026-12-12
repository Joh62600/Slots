from game_override import GameStateOverride


class GameState(GameStateOverride):
    """Un tour de Rob Cash (sans état entre deux tours)."""

    def run_spin(self, sim: int, simulation_seed=None):
        self.reset_seed(sim)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            self.draw_board()
            self.evaluate_drawer()

            if self.check_fs_condition() and self.check_freespin_entry():
                self.run_freespin_from_base()

            self.evaluate_finalwin()
            self.check_repeat()

        self.imprint_wins()

    def run_freespin(self):
        self.reset_fs_spin()
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board()
            self.add_safes_to_multiplier()
            self.evaluate_drawer()
            if self.check_fs_condition():
                self.update_fs_retrigger_amt()
        self.end_freespin()
