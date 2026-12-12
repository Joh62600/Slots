from game_executables import GameExecutables


class GameStateOverride(GameExecutables):
    def reset_fs_spin(self):
        super().reset_fs_spin()
        self.global_multiplier = 1

    def assign_special_sym_function(self):
        self.special_symbol_functions = {}
