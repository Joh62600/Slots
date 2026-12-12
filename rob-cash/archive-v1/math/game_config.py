import os
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode


class GameConfig(Config):
    """Rob Cash : tiroir 6 x 4, objets payés où qu'ils tombent, coffres = fouilles gratuites."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "rob_cash"
        self.game_name = "rob_cash"
        self.provider_name = "Purple Key"
        self.working_name = "Rob Cash"
        self.wincap = 5000.0
        self.win_type = "scatter"
        self.rtp = 0.964
        self.construct_paths()

        self.num_reels = 6
        self.num_rows = [4] * self.num_reels
        # H1 diamant, H2 lingot, H3 bague, L1 montre, L2 liasse de billets
        pay_group = {
            ((3, 3), "H1"): 1.5, ((4, 4), "H1"): 5.0, ((5, 6), "H1"): 20.0, ((7, 24), "H1"): 150.0,
            ((4, 4), "H2"): 1.0, ((5, 6), "H2"): 3.0, ((7, 8), "H2"): 20.0, ((9, 24), "H2"): 100.0,
            ((5, 5), "H3"): 1.0, ((6, 7), "H3"): 2.0, ((8, 9), "H3"): 10.0, ((10, 24), "H3"): 50.0,
            ((5, 6), "L1"): 0.5, ((7, 8), "L1"): 2.0, ((9, 10), "L1"): 10.0, ((11, 24), "L1"): 40.0,
            ((7, 8), "L2"): 0.5, ((9, 10), "L2"): 2.0, ((11, 12), "L2"): 8.0, ((13, 24), "L2"): 30.0,
        }
        self.paytable = self.convert_range_table(pay_group)

        self.include_padding = True
        # S = clé violette Purple Key (déclencheur du bonus), X = bric-à-brac (ne paie pas)
        self.special_symbols = {"wild": [], "scatter": ["S"], "multiplier": [], "blank": ["X"]}

        base_fs = {3: 8, 4: 10, 5: 12}
        base_fs.update({k: 15 for k in range(6, 25)})
        retrigger = {k: 4 for k in range(3, 25)}
        self.freespin_triggers = {self.basegame_type: base_fs, self.freegame_type: retrigger}
        self.anticipation_triggers = {self.basegame_type: 2, self.freegame_type: 2}

        reels = {"BR0": "BR0.csv", "FR0": "FR0.csv", "WCAP": "WCAP.csv"}
        self.reels = {}
        for r, f in reels.items():
            self.reels[r] = self.read_reels_csv(os.path.join(self.reels_path, f))
        self.padding_reels[self.basegame_type] = self.reels["BR0"]
        self.padding_reels[self.freegame_type] = self.reels["FR0"]

        maxwin = 5000
        wincap_cond = {
            "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1, "WCAP": 5}},
            "scatter_triggers": {5: 1, 6: 1},
            "force_wincap": True,
            "force_freegame": True,
        }
        fg_cond = {
            "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}},
            "scatter_triggers": {3: 20, 4: 5, 5: 1},
            "force_wincap": False,
            "force_freegame": True,
        }
        self.bet_modes = [
            BetMode(
                name="base", cost=1.0, rtp=self.rtp, max_win=maxwin,
                auto_close_disabled=False, is_feature=True, is_buybonus=False,
                distributions=[
                    Distribution(criteria="wincap", quota=0.001, win_criteria=maxwin, conditions=wincap_cond),
                    Distribution(criteria="freegame", quota=0.1, conditions=fg_cond),
                    Distribution(criteria="0", quota=0.4, win_criteria=0.0, conditions={
                        "reel_weights": {self.basegame_type: {"BR0": 1}},
                        "force_wincap": False, "force_freegame": False}),
                    Distribution(criteria="basegame", quota=0.5, conditions={
                        "reel_weights": {self.basegame_type: {"BR0": 1}},
                        "force_wincap": False, "force_freegame": False}),
                ],
            ),
            BetMode(
                name="bonus", cost=100.0, rtp=self.rtp, max_win=maxwin,
                auto_close_disabled=False, is_feature=False, is_buybonus=True,
                distributions=[
                    Distribution(criteria="wincap", quota=0.001, win_criteria=maxwin, conditions=wincap_cond),
                    Distribution(criteria="freegame", quota=0.999, conditions=fg_cond),
                ],
            ),
        ]
