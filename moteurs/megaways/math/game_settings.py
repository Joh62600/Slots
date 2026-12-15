"""TOUS les réglages du Megaways, au même endroit.

Pour faire un nouveau jeu à partir de ce modèle, on change ce fichier (et les graphismes côté front).
Ce fichier n'importe pas le SDK : il sert au jeu SDK, au simulateur rapide et aux tests.
Après avoir changé les poids des bandes, relancer `python tools/make_reels.py`.
"""

import os

GAME_ID = "megaways_template"
WORKING_NAME = "Megaways Template"
PROVIDER = "Purple Key"

# --------------------------------------------------------------------------- #
#  Grille
# --------------------------------------------------------------------------- #
NUM_REELS = 6
# Rouleau horizontal du haut : une case au-dessus de chacun de ces rouleaux (0 = 1er rouleau).
# Mettre [] pour un Megaways sans rouleau du haut.
TOP_REELS = [1, 2, 3, 4]

# Hauteur de chaque rouleau, tirée à chaque tour : {hauteur: poids}.
_EDGE = {2: 1, 3: 3, 4: 4, 5: 4, 6: 3, 7: 2}      # rouleaux 1 et 6 : 2 à 7 cases
_MID = {2: 1, 3: 3, 4: 4, 5: 4, 6: 3}             # rouleaux 2 à 5 : 2 à 6 cases + la case du haut
HEIGHTS = {
    "basegame": [_EDGE, _MID, _MID, _MID, _MID, _EDGE],
    "freegame": [_EDGE, _MID, _MID, _MID, _MID, _EDGE],
}
MAX_ROWS = 7  # plus grande hauteur possible, case du haut comprise (sert au SDK et au front)

# --------------------------------------------------------------------------- #
#  Symboles et gains (en x mise totale, PAR WAY)
# --------------------------------------------------------------------------- #
WILD = "W"        # remplace tous les symboles payants, n'apparaît que sur le rouleau du haut
SCATTER = "S"     # déclenche les free spins, ne paie pas
MIN_KIND = 3      # nombre minimum de rouleaux consécutifs pour gagner

# Stake Engine n'accepte que des paiements en multiples de 0,1 x mise : le gain de chaque cascade
# est arrondi au 0,1 le plus proche (au moins 0,1), voir round.py.
PAYS = {
    #      3     4     5     6 rouleaux
    "H1": [0.10, 0.20, 0.50, 1.00],
    "H2": [0.08, 0.15, 0.30, 0.60],
    "H3": [0.06, 0.12, 0.20, 0.40],
    "H4": [0.04, 0.10, 0.15, 0.30],
    "L1": [0.04, 0.06, 0.10, 0.20],
    "L2": [0.02, 0.04, 0.08, 0.15],
    "L3": [0.02, 0.04, 0.06, 0.12],
    "L4": [0.02, 0.03, 0.04, 0.10],
    "L5": [0.02, 0.03, 0.04, 0.08],
}
PAYTABLE = {(k + MIN_KIND, s): v for s, vals in PAYS.items() for k, v in enumerate(vals)}
LOW_SYMBOLS = ["L1", "L2", "L3", "L4", "L5"]

# --------------------------------------------------------------------------- #
#  Free spins et multiplicateur
# --------------------------------------------------------------------------- #
FS_TRIGGER = {4: 12, 5: 16, 6: 20}           # scatters en jeu de base -> free spins
FS_RETRIGGER = {3: 5, 4: 10, 5: 15, 6: 20}   # scatters pendant les free spins -> free spins en plus

# Multiplicateur de gain : +INCREMENT après chaque cascade gagnante.
# PERSIST = True : il ne revient pas à 1 entre deux tours (multiplicateur illimité des free spins).
MULTIPLIER = {
    "basegame": {"start": 1, "increment": 0, "persist": False},
    "freegame": {"start": 1, "increment": 1, "persist": True},
}

# --------------------------------------------------------------------------- #
#  Mises et gain max
# --------------------------------------------------------------------------- #
RTP = 0.964
WINCAP = 10000
BONUS_BUY_COST = 100      # prix de l'achat des free spins, en x mise
MAXWIN_FREQ = 1_000_000   # le gain max doit être atteint environ 1 fois sur ce nombre de tours (base)

# --------------------------------------------------------------------------- #
#  Bandes de rouleaux (générées par tools/make_reels.py)
# --------------------------------------------------------------------------- #
STRIP_LENGTH = 120
# Poids de chaque symbole sur les rouleaux principaux. Le scatter est placé à part (SCATTERS_PER_STRIP).
STRIP_WEIGHTS = {
    "BR0":    {"H1": 3, "H2": 4, "H3": 5, "H4": 6, "L1": 8, "L2": 9, "L3": 10, "L4": 11, "L5": 12},
    "FR0":    {"H1": 4, "H2": 5, "H3": 6, "H4": 6, "L1": 8, "L2": 8, "L3": 9, "L4": 10, "L5": 10},
    "FRWCAP": {"H1": 10, "H2": 9, "H3": 8, "H4": 6, "L1": 5, "L2": 4, "L3": 3, "L4": 3, "L5": 3},
}
SCATTERS_PER_STRIP = {"BR0": 2, "FR0": 1, "FRWCAP": 0}
# Rouleau du haut : mêmes symboles + wilds.
TOP_WEIGHTS = {
    "BR0":    {"W": 6, "H1": 3, "H2": 4, "H3": 5, "H4": 6, "L1": 8, "L2": 9, "L3": 10, "L4": 11, "L5": 12},
    "FR0":    {"W": 6, "H1": 4, "H2": 5, "H3": 6, "H4": 6, "L1": 8, "L2": 8, "L3": 9, "L4": 10, "L5": 10},
    "FRWCAP": {"W": 25, "H1": 10, "H2": 9, "H3": 8, "H4": 6, "L1": 5, "L2": 4, "L3": 3, "L4": 3, "L5": 3},
}

REELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reels")


def load_strips(name: str):
    """Retourne (bandes des rouleaux principaux, bande du rouleau du haut ou None)."""
    from megaways import read_strips
    strips = read_strips(os.path.join(REELS_DIR, f"{name}.csv"))
    top = None
    if TOP_REELS:
        top = read_strips(os.path.join(REELS_DIR, f"TOP_{name}.csv"))[0]
    return strips, top
