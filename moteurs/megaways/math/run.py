"""Génère les books, optimise le RTP et vérifie le format, avec le Math SDK de Stake Engine.

Copier ce dossier dans math-sdk/games/megaways_template/ puis, depuis la racine du SDK :
    python games/megaways_template/run.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gamestate import GameState  # noqa: E402
from game_config import GameConfig  # noqa: E402
from game_optimization import OptimizationSetup  # noqa: E402
from optimization_program.run_script import OptimizationExecution  # noqa: E402
from utils.game_analytics.run_analysis import create_stat_sheet  # noqa: E402
from utils.rgs_verification import execute_all_tests  # noqa: E402
from src.state.run_sims import create_books  # noqa: E402
from src.write_data.write_configs import generate_configs  # noqa: E402

if __name__ == "__main__":
    num_threads = int(os.environ.get("THREADS", 4))
    rust_threads = int(os.environ.get("RUST_THREADS", 8))
    batching_size = 25000
    compression = True
    profiling = False

    sims = int(float(os.environ.get("SIMS", 1e5)))
    num_sim_args = {"base": sims, "bonus": max(sims // 2, 1000)}

    run_conditions = {
        "run_sims": True,
        "run_optimization": True,
        "run_analysis": True,
        "run_format_checks": True,
    }
    target_modes = list(num_sim_args.keys())

    config = GameConfig()
    gamestate = GameState(config)
    if run_conditions["run_optimization"] or run_conditions["run_analysis"]:
        OptimizationSetup(config)

    if run_conditions["run_sims"]:
        create_books(gamestate, config, num_sim_args, batching_size, num_threads, compression, profiling)

    generate_configs(gamestate)

    if run_conditions["run_optimization"]:
        OptimizationExecution().run_all_modes(config, target_modes, rust_threads)
        generate_configs(gamestate)

    if run_conditions["run_analysis"]:
        create_stat_sheet(gamestate, custom_keys=[{"symbol": "scatter"}])

    if run_conditions["run_format_checks"]:
        execute_all_tests(config)
