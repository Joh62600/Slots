"""Paramètres de l'optimiseur Stake Engine pour Rob Cash."""

from optimization_program.optimization_config import (
    ConstructScaling,
    ConstructParameters,
    ConstructFenceBias,
    ConstructConditions,
    verify_optimization_input,
)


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
        self.game_config.opt_params = {
            "base": {
                "conditions": {
                    "wincap": ConstructConditions(rtp=0.001, av_win=5000, search_conditions=5000).return_dict(),
                    "0": ConstructConditions(rtp=0, av_win=0, search_conditions=0).return_dict(),
                    "freegame": ConstructConditions(rtp=0.33, hr=300, search_conditions={"symbol": "scatter"}).return_dict(),
                    "basegame": ConstructConditions(hr=3.0, rtp=round(rtp - 0.331, 4)).return_dict(),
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
                    "wincap": ConstructConditions(rtp=0.001, av_win=5000, search_conditions=5000).return_dict(),
                    "freegame": ConstructConditions(rtp=round(rtp - 0.001, 4), hr="x").return_dict(),
                },
                "scaling": ConstructScaling([
                    {"criteria": "freegame", "scale_factor": 0.8, "win_range": (1000, 2000), "probability": 1.0},
                ]).return_dict(),
                "parameters": _params([10, 20, 50], [0.6, 0.2, 0.2]),
                "distribution_bias": ConstructFenceBias(
                    applied_criteria=["freegame"], bias_ranges=[(60.0, 150.0)], bias_weights=[0.2]
                ).return_dict(),
            },
        }
        verify_optimization_input(self.game_config, self.game_config.opt_params)
