"""Configuration Math SDK du Megaways. Les réglages du jeu sont dans game_settings.py."""

from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode
import game_settings as gs


class GameConfig(Config):
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = gs.GAME_ID
        self.game_name = gs.GAME_ID
        self.provider_name = gs.PROVIDER
        self.working_name = gs.WORKING_NAME
        self.wincap = float(gs.WINCAP)
        self.win_type = "ways"
        self.rtp = gs.RTP
        self.construct_paths()

        self.num_reels = gs.NUM_REELS
        self.num_rows = [gs.MAX_ROWS] * gs.NUM_REELS   # hauteur maximale : la vraie hauteur change à chaque tour
        self.paytable = dict(gs.PAYTABLE)
        self.include_padding = False
        self.special_symbols = {"wild": [gs.WILD], "scatter": [gs.SCATTER], "multiplier": []}
        self.freespin_triggers = {self.basegame_type: dict(gs.FS_TRIGGER), self.freegame_type: dict(gs.FS_RETRIGGER)}
        self.anticipation_triggers = {self.basegame_type: min(gs.FS_TRIGGER) - 1, self.freegame_type: min(gs.FS_RETRIGGER) - 1}
        self.reels = {}  # les bandes sont lues par round.py (format CSV du SDK, voir reels/)
        self.padding_reels = {}

        maxwin = gs.WINCAP
        wincap_cond = {
            "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FRWCAP": 1}},
            "scatter_triggers": {5: 1, 6: 2},
            "force_wincap": True,
            "force_freegame": True,
        }
        fg_cond = {
            "reel_weights": {self.basegame_type: {"BR0": 1}, self.freegame_type: {"FR0": 1}},
            "scatter_triggers": {4: 20, 5: 4, 6: 1},
            "force_wincap": False,
            "force_freegame": True,
        }
        base_cond = {"reel_weights": {self.basegame_type: {"BR0": 1}}, "force_wincap": False, "force_freegame": False}

        self.bet_modes = [
            BetMode(
                name="base", cost=1.0, rtp=self.rtp, max_win=maxwin,
                auto_close_disabled=False, is_feature=True, is_buybonus=False,
                distributions=[
                    Distribution(criteria="wincap", quota=0.001, win_criteria=maxwin, conditions=wincap_cond),
                    Distribution(criteria="freegame", quota=0.1, conditions=fg_cond),
                    Distribution(criteria="0", quota=0.4, win_criteria=0.0, conditions=dict(base_cond)),
                    Distribution(criteria="basegame", quota=0.5, conditions=dict(base_cond)),
                ],
            ),
            BetMode(
                name="bonus", cost=float(gs.BONUS_BUY_COST), rtp=self.rtp, max_win=maxwin,
                auto_close_disabled=False, is_feature=False, is_buybonus=True,
                distributions=[
                    Distribution(criteria="wincap", quota=0.001, win_criteria=maxwin, conditions=wincap_cond),
                    Distribution(criteria="freegame", quota=0.999, conditions=fg_cond),
                ],
            ),
        ]
