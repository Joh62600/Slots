# Catalogue Rob Cash : (id, largeur, hauteur, valeur en x mise)
ITEMS = {
    # --- Bric-à-brac (ne paie pas) ---
    "J1": (1, 1, 0.0),   # bouton
    "J2": (1, 1, 0.0),   # trombone
    "J3": (1, 1, 0.0),   # dé à coudre
    "J4": (1, 1, 0.0),   # papier froissé
    "J5": (2, 1, 0.0),   # lunettes
    "J6": (1, 2, 0.0),   # vieux livre
    "J7": (1, 1, 0.0),   # écrin vide
    "J8": (1, 1, 0.0),   # cible en carton (commissariat)
    "H0": (1, 1, 0.0),   # sonnette de réception (hôtel)
    "U0": (1, 1, 0.0),   # cordon de sécurité (musée)
    "J9": (1, 2, 0.0),   # classeur (banque)
    "X0": (1, 1, 0.0),   # canette écrasée
    "Z0": (1, 1, 0.0),   # gobelet de café (commissariat)
    "K":  (1, 1, 0.0),   # clé violette (bonus)
    # --- Matériel de braqueur et high-tech ---
    "X2": (1, 1, 0.3),   # cagoule
    "X3": (1, 1, 0.8),   # smartphone
    "X1": (3, 1, 2.0),   # pied-de-biche
    "X4": (2, 1, 2.5),   # ordinateur portable
    "X5": (2, 1, 4.0),   # carte graphique
    "X6": (3, 2, 25.0),  # sac de butin
    # --- La planque (jeu de base) ---
    "C":  (1, 1, 0.2),   # pièce d'or
    "R":  (1, 1, 0.5),   # bague saphir
    "W":  (1, 1, 1.0),   # montre à gousset
    "D":  (1, 1, 5.0),   # diamant
    "B":  (2, 1, 1.0),   # liasse de billets
    "P":  (1, 2, 1.5),   # flacon de parfum
    "V":  (2, 1, 2.0),   # revolver
    "N":  (3, 1, 3.0),   # collier de perles
    "J":  (2, 2, 6.0),   # boîte à bijoux
    "S":  (4, 1, 15.0),  # sceptre d'or
    "G":  (3, 2, 40.0),  # pile de lingots
    "T":  (4, 2, 150.0), # tableau de maître
    "M":  (4, 3, 400.0), # mallette de billets
    # --- Hôtel (coffres des suites) ---
    "E":  (2, 2, 12.0),  # émeraude géante
    "H1": (3, 2, 30.0),  # valise de luxe
    "H2": (4, 3, 300.0), # chariot à bagages doré
    "H3": (1, 2, 2.0),   # bouteille de champagne
    "H4": (2, 2, 10.0),  # sac à main de luxe
    # --- Musée ---
    "U1": (1, 2, 3.0),   # vase antique
    "U2": (2, 2, 15.0),  # masque d'or
    "U3": (2, 3, 60.0),  # statue de pharaon
    "Q":  (3, 2, 50.0),  # couronne royale
    "Y":  (4, 3, 300.0), # vitrine de diamants
    "U4": (5, 2, 400.0), # sarcophage doré
    "U5": (2, 2, 10.0),  # globe ancien
    "U6": (4, 1, 20.0),  # épée de chevalier
    "U7": (3, 2, 35.0),  # crâne de dinosaure
    # --- Symboles spéciaux des bonus (gérés par bonus_rules.py) ---
    "WL": (1, 1, 0.0),   # wild (remplace toutes les familles)
    "WL2": (1, 1, 0.0),  # wild x2 (hôtel)
    "WL3": (1, 1, 0.0),  # wild x3
    "WL5": (1, 1, 0.0),  # wild x5
    "WL10": (1, 1, 0.0), # wild x10
    "VS": (1, 1, 0.0),   # affiche VS (casino)
    "MY": (1, 1, 0.0),   # caisse mystère (commissariat)
    "SF": (1, 1, 0.0),   # coffre à pirater (banque)
    "HK": (1, 1, 0.0),   # clé USB pirate (banque)
    "U8": (1, 1, 2.0),   # scarabée d'or (musée)
    "U9": (1, 1, 1.0),   # pièce antique (musée)
    # --- Casino ---
    "CS0": (1, 1, 0.0),  # carte à jouer
    "CS1": (1, 1, 0.4),  # jeton
    "CS2": (2, 1, 3.0),  # dés dorés
    "CS3": (3, 1, 8.0),  # plateau de jetons
    "CS4": (2, 3, 50.0), # bandit manchot
    "CS5": (4, 3, 350.0),# roulette dorée
    # --- Commissariat (salle des scellés) ---
    "Z1": (1, 1, 0.5),   # menottes
    "Z2": (1, 2, 1.0),   # talkie-walkie
    "Z4": (3, 3, 120.0), # coffre des scellés
    "A1": (1, 1, 0.3),   # chargeur
    "A2": (2, 1, 1.5),   # pistolet
    "A3": (2, 2, 4.0),   # gilet pare-balles
    "A4": (4, 1, 10.0),  # fusil à pompe
    "A5": (5, 1, 25.0),  # fusil de précision
    "A6": (3, 2, 20.0),  # caisse de munitions
    "A7": (5, 2, 200.0), # mitrailleuse plaquée or
    # --- Banque ---
    "B6": (2, 1, 5.0),   # coffre de dépôt
    "B7": (1, 2, 3.0),   # sac de pièces
    "B2": (2, 2, 8.0),   # sac de billets
    "B3": (3, 3, 100.0), # chariot de billets
    "B4": (4, 3, 500.0), # porte de coffre de banque
}
COLS, ROWS = 8, 5

def fill(rng, weights, forced_keys=0, fixed=None):
    """Remplit le tiroir ligne par ligne : à chaque case vide, tire un objet qui tient.
    `fixed` : objets déjà posés (scellés collants du commissariat), gardés à leur place."""
    grid = [[None] * COLS for _ in range(ROWS)]
    items = []
    key_cells = []
    for it in fixed or []:
        w, h, _ = ITEMS[it["id"]]
        for i in range(w):
            for j in range(h):
                grid[it["y"] + j][it["x"] + i] = len(items)
        items.append(dict(it))
    if forced_keys:
        free = [c for c in range(COLS * ROWS) if grid[c // COLS][c % COLS] is None]
        cells = rng.sample(free, forced_keys)
        for c in cells:
            x, y = c % COLS, c // COLS
            grid[y][x] = len(items)
            items.append({"id": "K", "x": x, "y": y, "w": 1, "h": 1})
    for y in range(ROWS):
        for x in range(COLS):
            if grid[y][x] is not None:
                continue
            cand = []
            for k, wt in weights.items():
                if forced_keys and k == "K":
                    continue
                w, h, _ = ITEMS[k]
                if x + w > COLS or y + h > ROWS:
                    continue
                if (k.startswith("WL") or k == "VS") and (x == 0 or x == COLS - 1):
                    continue  # wilds et affiches VS seulement sur les colonnes du milieu
                if all(grid[y + j][x + i] is None for i in range(w) for j in range(h)):
                    cand.append((k, wt))
            tot = sum(wt for _, wt in cand)
            r = rng.random() * tot
            for k, wt in cand:
                r -= wt
                if r < 0:
                    break
            w, h, _ = ITEMS[k]
            for i in range(w):
                for j in range(h):
                    grid[y + j][x + i] = len(items)
            items.append({"id": k, "x": x, "y": y, "w": w, "h": h})
    return items

def value(items):
    return sum(ITEMS[it["id"]][2] for it in items)

def keys(items):
    return sum(1 for it in items if it["id"] == "K")
