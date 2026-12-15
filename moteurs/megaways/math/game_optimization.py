"""Paramètres de l'optimiseur Stake Engine (il repondère les books pour atteindre le RTP visé)."""

from optimization_program.optimization_config import (
    ConstructScaling,
    ConstructParameters,
    ConstructFenceBias,
    ConstructConditions,
    verify_optimization_input,
)
import game_settings as gs

FREEGAME_RTP = 0.32        # part du RTP qui vient des free spins en jeu de base
FREEGAME_HR = 250          # free spins environ 1 tour sur 250
WINCAP_RTP = round(gs.WINCAP / gs.MAXWIN_FREQ, 4)   # part du RTP du gain max en jeu de base


def _params(test_spins, test_weights):
    return ConstructParameters(
        num_show=5000, num_per_fence=10000, min_m2m=4, max_m2m=8, pmb_rtp=1.0,
        sim_trials=5000, test_spins=test_spins, test_weights=test_weights,
        score_type="rtp", max_trial_dist=15,
    ).return_dict()


class OptimizationSetup:
    def __init__(self, game_config):
        self.game_config = game_config
        rtp = game_config.rtp
        cap = gs.WINCAP
        cost = gs.BONUS_BUY_COST
        bonus_cap_rtp = round(cap / (100_000 * cost), 4)   # gain max 1 achat sur 100 000
        self.game_config.opt_params = {
            "base": {
                "conditions": {
                    "wincap": ConstructConditions(rtp=WINCAP_RTP, av_win=cap, search_conditions=cap).return_dict(),
                    "0": ConstructConditions(rtp=0, av_win=0, search_conditions=0).return_dict(),
                    "freegame": ConstructConditions(rtp=FREEGAME_RTP, hr=FREEGAME_HR, search_conditions={"symbol": "scatter"}).return_dict(),
                    "basegame": ConstructConditions(hr=2.5, rtp=round(rtp - FREEGAME_RTP - WINCAP_RTP, 4)).return_dict(),
                },
                "scaling": ConstructScaling([
                    {"criteria": "basegame", "scale_factor": 1.2, "win_range": (1, 2), "probability": 1.0},
                    {"criteria": "freegame", "scale_factor": 0.8, "win_range": (1000, 2000), "probability": 1.0},
                ]).return_dict(),
                "parameters": _params([50, 100, 200], [0.3, 0.4, 0.3]),
                "distribution_bias": ConstructFenceBias(
                    applied_criteria=["basegame"], bias_ranges=[(2.0, 5.0)], bias_weights=[0.5]
                ).return_dict(),
            },
            "bonus": {
                "conditions": {
                    "wincap": ConstructConditions(rtp=bonus_cap_rtp, av_win=cap, search_conditions=cap).return_dict(),
                    "freegame": ConstructConditions(rtp=round(rtp - bonus_cap_rtp, 4), hr="x").return_dict(),
                },
                "scaling": ConstructScaling([
                    {"criteria": "freegame", "scale_factor": 0.9, "win_range": (cost * 10, cost * 20), "probability": 1.0},
                ]).return_dict(),
                "parameters": _params([10, 20, 50], [0.6, 0.2, 0.2]),
                "distribution_bias": ConstructFenceBias(
                    applied_criteria=["freegame"], bias_ranges=[(cost * 0.5, cost * 1.5)], bias_weights=[0.2]
                ).return_dict(),
            },
        }
        verify_optimization_input(self.game_config, self.game_config.opt_params)
