import os
import json
from src.config.config import Config
from src.config.distributions import Distribution
from src.config.betmode import BetMode
from drawer import ITEMS, COLS, ROWS


class GameConfig(Config):
    """Rob Cash (Purple Key) : tiroir d'inventaire 8 x 5 rempli d'objets de 1x1 à 5x2 / 4x3.
    Chaque objet de valeur paie sa propre valeur ; 3 clés violettes (K) lancent un braquage :
    bonus naturel : 3 clés = hôtel, 4 = commissariat, 5 = musée, 6 = casino, 7+ = banque ; achat bonus : lieu tiré au hasard (23,75 % chacun, banque 5 %) (jeu d'objets propre à chaque lieu)."""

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
        self.wincap = 50000.0
        self.win_type = "inventory"
        self.rtp = 0.964
        self.construct_paths()

        self.num_reels = COLS
        self.num_rows = [ROWS] * COLS
        # Valeurs des objets (en x mise) ; la "taille" (1) n'a pas de sens ici, elle sert juste au format du SDK.
        self.paytable = {(1, k): v[2] for k, v in ITEMS.items() if v[2] > 0}
        self.item_shapes = {k: [v[0], v[1]] for k, v in ITEMS.items()}
        self.include_padding = False
        self.special_symbols = {"scatter": ["K"], "junk": ["J1", "J2", "J3", "J4", "J5", "J6"]}

        self.freespin_triggers = {
            self.basegame_type: {3: 8, 4: 10, 5: 12, **{k: 15 for k in range(6, 41)}},
            self.freegame_type: {k: 4 for k in range(3, 41)},
        }
        self.anticipation_triggers = {self.basegame_type: 2, self.freegame_type: 2}
        self.padding_reels = {}

        with open(os.path.join(os.path.dirname(__file__), "item_weights.json"), encoding="utf-8") as f:
            self.item_weights = json.load(f)

        maxwin = 50000
        # Prix des achats directs, en x mise
        self.direct_buys = {"hotel": 150, "casino": 200, "museum": 300, "police": 350}  # la banque ne s'achète pas : 5 % de chance dans le braquage surprise
        wincap_cond = {
            "item_set": {self.basegame_type: "BASE", self.freegame_type: "WCAP"},
            "reel_weights": {self.basegame_type: {}, self.freegame_type: {}},
            "scatter_triggers": {7: 1, 8: 1},
            "force_wincap": True,
            "force_freegame": True,
        }
        fg_cond = {
            "item_set": {self.basegame_type: "BASE", self.freegame_type: "LOC"},
            "reel_weights": {self.basegame_type: {}, self.freegame_type: {}},
            "scatter_triggers": {3: 20, 4: 6, 5: 3, 6: 1.5, 7: 1},
            "force_wincap": False,
            "force_freegame": True,
        }
        base_cond = {"item_set": {self.basegame_type: "BASE"}, "reel_weights": {self.basegame_type: {}}, "force_wincap": False, "force_freegame": False}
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
            # Ante : 3x la mise, braquage 5 fois plus fréquent (mode à garder activé, pas un achat).
            BetMode(
                name="ante", cost=3.0, rtp=self.rtp, max_win=maxwin,
                auto_close_disabled=False, is_feature=True, is_buybonus=False,
                distributions=[
                    Distribution(criteria="wincap", quota=0.001, win_criteria=maxwin, conditions=wincap_cond),
                    Distribution(criteria="freegame", quota=0.1, conditions=fg_cond),
                    Distribution(criteria="0", quota=0.4, win_criteria=0.0, conditions=dict(base_cond)),
                    Distribution(criteria="basegame", quota=0.5, conditions=dict(base_cond)),
                ],
            ),
            BetMode(
                name="bonus", cost=100.0, rtp=self.rtp, max_win=maxwin,
                auto_close_disabled=False, is_feature=False, is_buybonus=True,
                distributions=[
                    Distribution(criteria="wincap", quota=0.001, win_criteria=maxwin, conditions=wincap_cond),
                    *[
                        Distribution(criteria=loc, quota=0.1998, conditions={**fg_cond, "location": loc, "scatter_triggers": {3: 20, 4: 6, 5: 3, 6: 1}})
                        for loc in ("hotel", "police", "museum", "casino", "bank")
                    ],
                ],
            ),
            # Achats directs : on choisit son braquage, chacun à son prix (même RTP, même gain max).
            *[
                BetMode(
                    name=loc, cost=float(cost), rtp=self.rtp, max_win=maxwin,
                    auto_close_disabled=False, is_feature=False, is_buybonus=True,
                    distributions=[
                        Distribution(criteria="wincap", quota=0.001, win_criteria=maxwin,
                                     conditions={**wincap_cond, "location": loc, "scatter_triggers": {6: 1},
                                                 "item_set": {self.basegame_type: "BASE", self.freegame_type: "WCAP_LOC"}}),
                        Distribution(criteria="freegame", quota=0.999,
                                     conditions={**fg_cond, "location": loc, "scatter_triggers": {3: 20, 4: 6, 5: 3, 6: 1}}),
                    ],
                )
                for loc, cost in self.direct_buys.items()
            ],
        ]
