# Moteur Megaways (modèle Stake Engine)

![Free spins](apercu-free-spins.png)

Un moteur de slot à **ways variables** prêt à l'emploi : les maths tournent avec le Math SDK officiel de Stake Engine, et le front est un habillage qu'on remplace sans toucher à la logique. Pour faire un jeu, on change les réglages dans `math/game_settings.py`, on dépose ses images dans `frontend/theme/` et on régénère.

> **Attention au nom.** « Megaways » est une marque déposée de Big Time Gaming, sous licence. Pour un jeu publié sans licence, présenter la mécanique autrement (par exemple « ways variables » ou « jusqu'à 117 649 façons de gagner ») et ne pas mettre « Megaways » dans le titre ou les règles. Le moteur reste le même.

## La mécanique

| Élément | Par défaut | Réglage dans `game_settings.py` |
|---|---|---|
| Grille | 6 rouleaux. Les rouleaux 1 et 6 affichent de 2 à 7 symboles, les rouleaux 2 à 5 de 2 à 6, plus une case sur le rouleau du haut | `NUM_REELS`, `HEIGHTS`, `TOP_REELS` |
| Rouleau du haut | rouleau horizontal au-dessus des rouleaux 2 à 5. Seul endroit où tombe le wild | `TOP_REELS = []` pour l'enlever |
| Ways | jusqu'à 7 × 7 × 7 × 7 × 7 × 7 = 117 649. Un gain = le même symbole (ou wild) sur des rouleaux voisins à partir de la gauche, dès 3 rouleaux | `MIN_KIND` |
| Gains | 4 symboles forts (H1 à H4), 5 faibles (L1 à L5), en × mise par way | `PAYS` |
| Cascades | les symboles gagnants explosent, les autres tombent et de nouveaux arrivent par le haut. Sur le rouleau du haut, les symboles glissent vers la gauche | (toujours actif) |
| Free spins | 4, 5 ou 6 scatters = 12, 16 ou 20 free spins. 3 scatters ou plus pendant le bonus = +5 à +20 | `FS_TRIGGER`, `FS_RETRIGGER` |
| Multiplicateur | en free spins, +1 à chaque cascade gagnante, jamais remis à 1 (illimité) | `MULTIPLIER` (on peut aussi l'activer en jeu de base) |
| Achat bonus | 100 × la mise | `BONUS_BUY_COST` |
| Gain max | 10 000 × la mise | `WINCAP`, `MAXWIN_FREQ` |

### Résultats du Math SDK (100 000 tours par mode, optimiseur Rust)

| Mode | Coût | RTP | Hit rate | Gain max |
|---|---|---|---|---|
| `base` | 1× | 96,40 % | 1 sur 2,48 | 10 000×, 1 tour sur 1 000 000 |
| `bonus` (achat des free spins) | 100× | 96,40 % | 1 sur 1 | 10 000× |

Free spins environ 1 tour sur 250 en jeu de base, avec 32 % du RTP qui vient du bonus. Le contrôle de format du SDK (`run_format_checks`) passe 6 tests sur 6. Tous les paiements sont des multiples de 0,1 × la mise, comme l'exige Stake Engine.

## Contenu

```
megaways/
├── math/                     le jeu pour le Math SDK (à copier dans math-sdk/games/)
│   ├── game_settings.py      ← TOUS les réglages du jeu
│   ├── megaways.py           moteur pur : tirage, ways, cascades (sans SDK)
│   ├── round.py              une partie complète (base + free spins) et ses événements
│   ├── game_config.py, gamestate.py, game_executables.py, ...   branchement sur le SDK
│   ├── game_optimization.py  objectifs de l'optimiseur (RTP, fréquence du bonus, gain max)
│   ├── run.py                simulation + optimisation + statistiques + contrôles
│   ├── reels/                bandes de rouleaux (CSV), générées par tools/make_reels.py
│   ├── tools/                make_reels.py, quick_sim.py, export_front.py
│   └── tests/                tests du moteur (pytest)
└── frontend/                 le jeu dans le navigateur
    ├── index.html, css/, js/ interface, lecteur de books, rendu des rouleaux
    ├── theme/                ← LES GRAPHISMES (images, couleurs, textes, sons)
    ├── game-data.json        gains et règles, exportés depuis les maths
    └── demo/                 books d'exemple pour jouer sans serveur
```

## Faire un nouveau jeu avec ce moteur

### 1. Les graphismes

Tout est dans `frontend/theme/` :

1. Remplacer les images de `theme/symbols/` (H1 à H4, L1 à L5, W, S). Garder les mêmes noms, ou changer les chemins dans `theme.json`. PNG, WebP, SVG ou JPG, carrés de préférence (par exemple 256 × 256, fond transparent).
2. Dans `theme.json` : le titre, le logo, les fonds (`background.basegame` et `background.freegame`), les couleurs, la police, les textes des boutons et, si on veut, les sons (`sounds`, laisser vide = pas de son).
3. Pour aller plus loin dans le style (cadre, boutons, animations), modifier `frontend/css/style.css`. Le reste du front n'a pas besoin d'être touché.

### 2. Les maths

1. Changer `math/game_settings.py` : `GAME_ID`, gains, hauteurs, free spins, prix, gain max.
2. Si on a changé les poids des bandes : `python moteurs/megaways/math/tools/make_reels.py`.
3. Vérifier vite fait, sans le SDK : `python moteurs/megaways/math/tools/quick_sim.py --spins 100000` puis `--bonus 3000`. Le RTP brut n'a pas besoin d'être juste (l'optimiseur s'en charge), mais il doit rester dans les 70 à 120 %.
4. Tests : `python -m pytest moteurs/megaways/math/tests`.

### 3. Générer les fichiers pour Stake Engine

```bash
git clone https://github.com/StakeEngine/math-sdk
cp -r moteurs/megaways/math math-sdk/games/megaways_template      # ou le nom de ton GAME_ID
cd math-sdk && pip install -r requirements.txt            # Rust/cargo nécessaire pour l'optimiseur
SIMS=100000 python games/megaways_template/run.py         # environ 2 min avec 4 threads
```

Les fichiers à envoyer sur Stake Engine sont dans `games/megaways_template/library/publish_files/` (`index.json`, `books_*.jsonl.zst`, `lookUpTable_*_0.csv`). Pour un vrai jeu, monter `SIMS` (1 million par mode, par exemple).

Puis mettre à jour le front avec les nouveaux gains et des books de démo :

```bash
python moteurs/megaways/math/tools/export_front.py --library math-sdk/games/megaways_template/library
```

### 4. Lancer le front

```bash
cd moteurs/megaways/frontend && python -m http.server 8000
# ouvrir http://localhost:8000   (mode démo : books d'exemple, solde fictif)
```

Sur Stake Engine, le dossier `frontend/` s'envoie tel quel. Le jeu lit `sessionID` et `rgs_url` dans l'adresse, s'authentifie, joue (`/wallet/play`), affiche le book puis termine la partie (`/wallet/end-round`). Une partie interrompue est rejouée au chargement suivant.

## Les événements du book

Le front ne calcule rien : il lit les événements, dans l'ordre. Positions : `[rouleau, ligne]`, ligne 0 en haut, ligne `-1` pour la case du rouleau du haut. Montants : en centièmes de la mise (`150` = 1,5 × la mise).

| Événement | Contenu |
|---|---|
| `reveal` | `gameType`, `board` (symboles par rouleau), `top`, `heights`, `ways`, `anticipation` |
| `winInfo` | `totalWin`, `multiplier`, `wins` : `symbol`, `kind`, `ways`, `win`, `positions` |
| `updateTumbleWin` | `amount` : gain cumulé du tour |
| `tumbleBoard` | `explode` (positions retirées), `newSymbols` (nouveaux symboles par rouleau, du haut vers le bas), `newTop` (entrent par la droite), `ways` |
| `updateGlobalMult` | `globalMult` |
| `freeSpinTrigger` / `freeSpinRetrigger` | `totalFs`, `positions` des scatters |
| `updateFreeSpin` | `amount` (numéro du free spin), `total` |
| `freeSpinEnd` | `amount` : gain total des free spins |
| `setWin`, `setTotalWin`, `wincap`, `finalWin` | événements standard du SDK |
