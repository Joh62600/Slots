"""Paiement en ways de Rob Cash.

Le tiroir 8 x 5 se lit comme 8 colonnes. Chaque objet appartient à une famille ; un objet de plusieurs
cases compte dans chaque case qu'il couvre. Une famille paie quand elle est présente (ou remplacée par un
wild) dans au moins 3 colonnes de suite en partant de la gauche. Nombre de ways = produit, colonne par
colonne, du nombre de cases de la famille ou wild. Un wild multiplicateur compte pour sa valeur au lieu de 1
Les wilds multiplicateurs (x2, x3, x5, x10) d'un gain s'additionnent et multiplient ce gain.
"""
from drawer import ITEMS, COLS, ROWS

FAMILY = {
    # pièces
    "C": "coin", "CS1": "coin", "U9": "coin", "B7": "coin",
    # matériel (tech et outils)
    "X3": "tech", "X4": "tech", "X5": "tech", "Z2": "tech", "X1": "tech", "X2": "tech", "Z1": "tech",
    # armes
    "V": "gun", "A1": "gun", "A2": "gun", "A3": "gun", "A4": "gun", "A5": "gun", "A6": "gun", "A7": "gun",
    # bijoux
    "R": "jewel", "W": "jewel", "N": "jewel", "J": "jewel", "P": "jewel", "H4": "jewel", "H3": "jewel", "CS2": "jewel",
    # billets
    "B": "cash", "B2": "cash", "B6": "cash", "X6": "cash", "H1": "cash", "B3": "cash", "M": "cash", "CS3": "cash",
    # or
    "G": "gold", "S": "gold", "U2": "gold", "Q": "gold", "H2": "gold", "U8": "gold", "CS4": "gold", "B4": "gold",
    # diamants et trésors
    "D": "gem", "E": "gem", "Y": "gem", "T": "gem", "U1": "gem", "U3": "gem", "U4": "gem", "U5": "gem",
    "U6": "gem", "U7": "gem", "Z4": "gem", "CS5": "gem",
}
FAMILIES = ["coin", "tech", "gun", "jewel", "cash", "gold", "gem"]
# gain par way (x mise) pour 3, 4, 5, 6, 7, 8 colonnes
PAY = {
    "coin":  [0.02, 0.04, 0.08, 0.15, 0.3, 0.6],
    "tech":  [0.03, 0.05, 0.1, 0.2, 0.4, 0.8],
    "gun":   [0.04, 0.08, 0.15, 0.3, 0.6, 1.2],
    "jewel": [0.05, 0.1, 0.2, 0.4, 0.8, 1.6],
    "cash":  [0.08, 0.15, 0.3, 0.6, 1.2, 2.5],
    "gold":  [0.1, 0.2, 0.5, 1.0, 2.0, 4.0],
    "gem":   [0.15, 0.3, 0.75, 1.5, 3.0, 6.0],
}
WILD_MULT = {"WL": 1, "WL2": 2, "WL3": 3, "WL5": 5, "WL10": 10}


def cell_grid(items, override=None):
    """Grille [y][x] -> (id, index de l'objet). `override` : {(x,y): id} pour les cases transformées."""
    g = [[None] * COLS for _ in range(ROWS)]
    for n, it in enumerate(items):
        w, h, _ = ITEMS[it["id"]]
        for i in range(w):
            for j in range(h):
                g[it["y"] + j][it["x"] + i] = (it["id"], n)
    for (x, y), k in (override or {}).items():
        g[y][x] = (k, g[y][x][1] if g[y][x] else -1)
    return g


def evaluate(items, mult=1, override=None):
    """Renvoie (total en x mise, liste de gains). Chaque gain :
    {"symbol": famille, "kind": colonnes, "ways": ways, "win": x mise, "positions": [[x,y],...]}"""
    g = cell_grid(items, override)
    wins, total = [], 0.0
    for fam in FAMILIES:
        ways, cols, pos, wm = 1, 0, [], 0
        seen = set()
        has_fam = False
        for x in range(COLS):
            s, cp = 0, []
            for y in range(ROWS):
                c = g[y][x]
                if c is None:
                    continue
                k = c[0]
                if k in WILD_MULT or k.startswith("WX"):
                    m = WILD_MULT[k] if k in WILD_MULT else int(k[2:])
                    s += 1
                    if m > 1 and (x, m) not in seen:  # une colonne wild (VS) ne compte qu'une fois
                        wm += m
                        if k.startswith("WX"):
                            seen.add((x, m))
                    cp.append([x, y])
                elif FAMILY.get(k) == fam:
                    s += 1
                    has_fam = True
                    cp.append([x, y])
            if s == 0:
                break
            ways *= s
            cols += 1
            pos += cp
            colwm = wm
        if cols >= 3 and has_fam:
            wmul = max(1, colwm)
            win = round(PAY[fam][cols - 3] * ways * wmul * mult, 2)
            total += win
            wins.append({"symbol": fam, "kind": cols, "ways": ways, "wild": wmul, "win": win, "positions": pos})
    return round(total, 2), wins


def book_pay(item, cols, mult=1):
    """Symbole livre étendu : il couvre ses colonnes entières et paie n'importe où (colonnes non voisines
    comprises) dès 3 colonnes : gain = gain par way de sa famille x 5 cases par colonne."""
    n = len(cols)
    if n < 3:
        return None
    fam = FAMILY[item]
    ways = ROWS ** n
    win = round(PAY[fam][n - 3] * ways * mult, 2)
    return {"symbol": "book", "item": item, "kind": n, "ways": ways, "wild": 1, "win": win,
            "positions": [[x, y] for x in sorted(cols) for y in range(ROWS)]}
