# Rob Cash : paquet Stake Engine

Un jeu **Purple Key**.

Slot originale en forme d'inventaire de loot, qui **paie en ways**. À chaque tour, le tiroir de 8 × 5 cases se remplit d'objets de tailles différentes, de 1 × 1 jusqu'à 5 × 2 et 4 × 3. Le tiroir se lit comme 8 colonnes. Chaque objet appartient à une famille et compte dans chaque case qu'il couvre, donc un gros objet fait beaucoup de ways à lui seul. Une famille gagne dès 3 colonnes de suite en partant de la gauche, et le **wild** remplace toutes les familles. Avec 3 clés violettes ou plus, l'alarme se déclenche et lance un **braquage** : des fouilles gratuites dans un lieu qui dépend du nombre de clés.

### Ways (code : `math/ways.py`)

Gain par way, en × mise, selon le nombre de colonnes. Ways = produit du nombre de cases de la famille (ou wild) dans chaque colonne.

| Famille | Objets | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|
| Trésors | diamant, émeraude, vitrine, tableau, vase, statue, sarcophage, globe, épée, crâne, coffre des scellés, roulette dorée | 0,15 | 0,3 | 0,75 | 1,5 | 3 | 6 |
| Or | lingots, sceptre, masque, couronne, chariot doré, scarabée, bandit manchot, porte de coffre | 0,1 | 0,2 | 0,5 | 1 | 2 | 4 |
| Billets | liasse, sac de billets, coffre de dépôt, sac de butin, valise, chariot de billets, mallette, plateau de jetons | 0,08 | 0,15 | 0,3 | 0,6 | 1,2 | 2,5 |
| Bijoux | bague, montre, collier, boîte à bijoux, parfum, sac à main, champagne, dés dorés | 0,05 | 0,1 | 0,2 | 0,4 | 0,8 | 1,6 |
| Armes | revolver, chargeur, pistolet, gilet, fusils, caisse de munitions, mitrailleuse | 0,04 | 0,08 | 0,15 | 0,3 | 0,6 | 1,2 |
| Matériel | smartphone, laptop, carte graphique, talkie, pied-de-biche, cagoule, menottes | 0,03 | 0,05 | 0,1 | 0,2 | 0,4 | 0,8 |
| Pièces | pièce d'or, jeton, pièce antique, sac de pièces | 0,02 | 0,04 | 0,08 | 0,15 | 0,3 | 0,6 |

Le gain de chaque fouille est arrondi au 0,1 × mise le plus proche (au moins 0,1 × dès qu'il y a un gain), parce que Stake Engine exige des paiements en multiples de 0,1 ×. La colonne « valeur » des objets plus bas date de l'ancienne version (chaque objet payait sa valeur) et ne sert plus.

### Les lieux de braquage (fouilles gratuites)

| Clés | Lieu | Décor | Objets propres au lieu (× mise) |
|---|---|---|---|
| 3 | Grand Hôtel Belle Rive | velours bordeaux, éventails art déco, laque ivoire | chariot à bagages doré 4 × 3 (300), valise de luxe 3 × 2 (30), émeraude géante 2 × 2 (12), sac à main de luxe 2 × 2 (10), champagne 1 × 2 (2), ordinateur portable, smartphone, plus les bijoux de la planque |
| 4 | Commissariat du 13e | nuit bleue, gyrophares, casiers d'acier, ruban de scellés | coffre des scellés 3 × 3 (120), armes saisies : mitrailleuse plaquée or 5 × 2 (200), fusil de précision 5 × 1 (25), caisse de munitions 3 × 2 (20), fusil à pompe 4 × 1 (10), gilet 2 × 2 (4), pistolet 2 × 1 (1,5), pied-de-biche 3 × 1 (2), talkie-walkie 1 × 2 (1), menottes 1 × 1 (0,5), cagoule 1 × 1 (0,3), chargeur 1 × 1 (0,3) |
| 5 | Musée des Trésors | colonnes de marbre, projecteurs, vitrines | sarcophage doré 5 × 2 (400), vitrine de diamants 4 × 3 (300), tableau de maître 4 × 2 (150), statue de pharaon 2 × 3 (60), couronne royale 3 × 2 (50), crâne de dinosaure 3 × 2 (35), épée de chevalier 4 × 1 (20), globe ancien 2 × 2 (10), masque d'or 2 × 2 (15), sceptre 4 × 1 (15), vase antique 1 × 2 (3) |
| 6 | Casino Palais Royal | tapis vert, néons roses, symboles de cartes | roulette dorée 4 × 3 (350), bandit manchot 2 × 3 (50), sac de butin 3 × 2 (25), plateau de jetons 3 × 1 (8), dés dorés 2 × 1 (3), jeton 1 × 1 (0,4) |
| 7+ | Banque Centrale du Port | acier brossé, anneaux de chambre forte | porte de coffre 4 × 3 (500), mallette de billets 4 × 3 (400), chariot de billets 3 × 3 (100), lingots 3 × 2 (40), sac de butin 3 × 2 (25), sac de billets 2 × 2 (8), coffre de dépôt 2 × 1 (5), carte graphique 2 × 1 (4), sac de pièces 1 × 2 (3) |

3, 4, 5 ou 6+ clés donnent 8, 10, 12 ou 15 fouilles ; +4 fouilles si 3 clés ou plus réapparaissent. Le décor complet de la slot (fond, tiroir, couvercles, bandeau) change selon le lieu.

**Une mécanique par lieu :**

| Lieu | Règle du bonus |
|---|---|
| Hôtel | **Wilds collants** : des wilds ×2 ou ×3 tombent sur les colonnes 2 à 7 et restent collés jusqu'à la fin. Quand un gain passe par plusieurs, leurs multiplicateurs s'additionnent. |
| Commissariat | **Bounty mystère** : toutes les caisses mystère de la fouille révèlent le même symbole (pièce, smartphone, chargeur, bague, coffre de dépôt, diamant ou wild). Chaque caisse ajoute +1 à la prime (multiplicateur gardé), qui multiplie tous les gains. |
| Musée | **Symbole livre** : un objet est tiré au départ (pièce antique 40 %, scarabée d'or 35 %, diamant 25 %). Après les gains normaux, s'il est sur 3 colonnes ou plus, il recouvre ces colonnes entières et paie n'importe où (gain par way de sa famille × 5^colonnes). Chaque clé ajoute +1 au multiplicateur (gardé). |
| Casino | **Affiche VS** : chaque affiche (colonnes 2 à 7) lance un duel Braqueur contre Inspecteur (×2 à ×100), puis toute sa colonne devient wild avec le multiplicateur du gagnant. |
| Banque | **Piratage de coffres** : chaque coffre reste en place avec 3 verrous et un prix caché (5× à 1000×). Chaque clé USB pirate retire un verrou à tous les coffres ; un coffre ouvert paie prix × multiplicateur. Chaque clé violette ajoute +1 au multiplicateur. |

Les règles sont dans `math/bonus_rules.py` (même code pour le SDK et les simulations). Gain moyen par lieu dans l'achat surprise : hôtel 70×, commissariat 85×, musée 100×, casino 110×, banque 194×.

**Bonus achetables (« Forcer le coffre ») :** 5 modes Stake, tous à 96,40 % de RTP avec un gain max de 50 000× atteignable. La banque ne s'achète pas.

| Mode Stake | Prix | Ce qu'on achète | Gain max |
|---|---|---|---|
| `bonus` | 100× | Braquage surprise : hôtel, commissariat, musée, casino à 23,75 % chacun, banque 5 % (vérifié dans la table). | 1 sur 100 000 |
| `hotel` | 150× | Grand Hôtel Belle Rive | 1 sur 66 667 |
| `police` | 350× | Commissariat du 13e | 1 sur 28 571 |
| `casino` | 200× | Casino Palais Royal | 1 sur 50 000 |
| `museum` | 300× | Musée des Trésors | 1 sur 33 333 |

Le lieu est toujours fixé dans le book. Pour atteindre 50 000× dans chaque lieu, les tours forcés au gain max utilisent une variante riche du jeu d'objets du lieu (`WCAP_HOTEL`, `WCAP_POLICE`, etc.).

### Objets de la planque (jeu de base, présents aussi en bonus)

| Objet | Taille | Valeur (× mise) |
|---|---|---|
| Mallette de billets | 4 × 3 | 400 |
| Tableau de maître | 4 × 2 | 150 |
| Pile de lingots | 3 × 2 | 40 |
| Sac de butin | 3 × 2 | 25 |
| Sceptre d'or | 4 × 1 | 15 |
| Boîte à bijoux | 2 × 2 | 6 |
| Diamant | 1 × 1 | 5 |
| Carte graphique | 2 × 1 | 4 |
| Collier de perles | 3 × 1 | 3 |
| Ordinateur portable | 2 × 1 | 2,5 |
| Pied-de-biche | 3 × 1 | 2 |
| Revolver | 2 × 1 | 2 |
| Flacon de parfum | 1 × 2 | 1,5 |
| Liasse de billets | 2 × 1 | 1 |
| Montre à gousset | 1 × 1 | 1 |
| Smartphone | 1 × 1 | 0,8 |
| Bague saphir | 1 × 1 | 0,5 |
| Cagoule | 1 × 1 | 0,3 |
| Pièce d'or | 1 × 1 | 0,2 |
| Bric-à-brac : bouton, trombone, dé, papier, canette, gobelet de café, sonnette, cordon de musée, écrin vide, cible, lunettes (2 × 1), livre et classeur (1 × 2) | — | 0 |
| Clé violette (bonus) | 1 × 1 | déclenche le braquage |

Le tiroir se remplit case par case, ligne par ligne. Sur chaque case vide, on tire au poids un objet qui tient dans la place restante. Le code est dans `math/drawer.py` et les poids dans `math/item_weights.json`, avec les jeux `BASE`, `HOTEL`, `POLICE`, `MUSEE`, `CASINO`, `BANQUE` et `WCAP`.

## Mises

Mode **Ante ×3** (`ante`, coût 3×, mode à garder activé, pas un achat) : le braquage se déclenche environ 5 fois plus souvent. Les gains sont calculés sur la mise de base. L'achat du coffre est coupé quand l'ante est activé.

Le front accepte les paliers que le RGS envoie (`betLevels` à l'authentification). En démo, les mises vont de 0,01 € à 100 €. Les gains inférieurs au centime s'affichent avec plus de décimales.

## Contenu

| Dossier | Rôle |
|---|---|
| `math/` | Le jeu écrit pour le Math SDK officiel (`StakeEngine/math-sdk`). Il se copie dans `games/rob_cash/`. Le provider est `provider_name = "Purple Key"`, repris dans `configs/config_fe_rob_cash.json`. |
| `publish_files/` | Les fichiers à envoyer tels quels sur Stake Engine : `index.json`, `books_*.jsonl.zst` et `lookUpTable_*_0.csv`. |
| `frontend/index.html` | Le front, en une seule page HTML autonome qui se branche sur le RGS. |

## Maths (générées avec le Math SDK et son optimiseur Rust)

| Mode | Coût | RTP | Hit rate | Gain max | Fréquence du gain max |
|---|---|---|---|---|---|
| `base` | 1× | 96,40 % | 1 sur 2,97 | 50 000× | 1 sur 10 000 000 |
| `ante` | 3× | 96,40 % | — | 50 000× | braquage ~1 fouille sur 60 (contre 1 sur 300 en `base`) |
| `bonus` (achat surprise) | 100× | 96,40 % | 1 sur 1 | 50 000× | 1 sur 100 000 |
| `hotel` / `police` / `casino` / `museum` | 150× / 350× / 200× / 300× | 96,40 % chacun | 1 sur 1 | 50 000× | voir tableau des achats |

- L'écart de RTP entre les deux modes est de 0 %, alors que la règle Stake tolère 0,5 %.
- Le contrôle de format de l'SDK (`run_format_checks`) passe 6 tests sur 6.
- Les tours sont sans état : pas de jackpot, pas de doublage, et chaque résultat est un book pré-calculé.
- Le bonus se déclenche environ 1 fois sur 300 en jeu normal ; le lieu dépend du nombre de clés (hôtel la plupart du temps, banque à 7 clés ou plus).
- Aperçus : `apercu-hotel.png`, `apercu-commissariat.png`, `apercu-musee.png`, `apercu-casino.png`, `apercu-banque.png`, `apercu-tirage-achat.png`.
- La version précédente (6 × 4, gains au nombre de symboles) est conservée dans `archive-v1/`.

Pour régénérer : `PYTHONPATH=<math-sdk> python games/rob_cash/run.py`. Cela suppose que `run_sims`, `run_optimization` et `run_format_checks` valent `True`.

## Front : ce qui est géré

- **Paramètres d'URL Stake :** `sessionID`, `rgs_url`, `lang`, `device`, `social`, `currency`, et pour le replay `replay`, `game`, `version`, `mode`, `event` et `amount`.
- **Appels RGS :** `/wallet/authenticate`, `/wallet/play` (modes `BASE` et `BONUS`), `/wallet/end-round`, `/bet/event` pendant le bonus et `/bet/replay/...`.
- **Montants :** ils sont en entiers à 6 décimales. Le front affiche les devises Stake (USD, EUR, XGC, XSC…) et utilise les niveaux de mise renvoyés par `authenticate`.
- **Reprise :** une partie restée active à la connexion est rejouée puis clôturée.
- **Mode social (Stake.us) :** les mots « mise », « achat » et « gain » sont remplacés dans l'interface.
- **Juridiction :** le front respecte `disabledTurbo`, `disabledAutoplay`, `disabledBuyFeature`, `disabledSpacebar`, `disabledSlamstop`, `displaySessionTimer`, `displayNetPosition` et `minimumRoundDuration`.
- **Langues et règles :** l'interface existe en français et en anglais, avec les codes d'erreur traduits. La table des gains et les règles indiquent le RTP de chaque mode et le gain max.
- **Marque Purple Key :** un écran « Purple Key présente » s'affiche au chargement, avec un crédit en pied de page et dans les règles.
- **Mode démo :** sans `sessionID`, la page joue un échantillon de vrais books (2 000 en base, 100 en bonus, tirés selon les poids réels) avec de l'argent fictif.

## Reste à faire (de ton côté)

1. Créer le compte studio Stake Engine et le jeu, puis envoyer `publish_files/` et `frontend/`.
2. Tester sur le RGS de staging : authentification, partie, bonus, reprise après coupure et replay.
3. Vérifier les règles d'approbation en vigueur dans l'espace studio. Je n'ai pu lire que la doc publique du SDK et des résumés : exigences visuelles, langues obligatoires, mentions légales, son, limites de mise, exclusivité.
4. Renseigner « Purple Key » comme nom de studio dans l'espace Stake Engine. Le `provider_number` reste à la valeur par défaut (1) en attendant celui que Stake attribuera.
5. Vérifier que le nom « Rob Cash » ne pose pas de souci de marque face à « Rob Run ».
6. Le front n'utilise pas le Web SDK officiel (Svelte + Pixi). Il reproduit ses appels RGS. Si Stake exige le Web SDK, il faudra porter l'interface dessus.
7. Faire produire les visuels et le son définitifs. La v6 (« BD de casse », cartoon à l'encre, avec le Braqueur et l'Inspecteur animés et un son entièrement synthétisé : effets par famille, musique de fond base et braquage) suit la v5 (« lampe UV »), qui donne une direction artistique complète en vectoriel : interface, décors des 5 lieux, couleur de rareté par famille, clé violette et wild redessinés, polices embarquées (aucune requête externe). La plupart des objets restent des SVG de prototype restylés ; les fronts précédents sont gardés dans `archive-v1/` (`frontend-v4-cartoon.html`, `frontend-v5-uv.html`). Le son est généré en Web Audio, sans fichier : à remplacer par des sons produits pour la version finale si Stake l'exige.
8. Les armes sont des objets de décor à voler (aucune violence montrée). Vérifier avec Stake si leur politique de contenu demande d'adoucir ce thème.

## Personnages : mettre tes propres images

Le front affiche par défaut le Braqueur et l'Inspecteur en dessin vectoriel animé. Pour les remplacer par des illustrations (PNG ou WebP à fond transparent, idéalement 160 × 220 ou un multiple, par exemple 640 × 880), remplis le bloc `<script id="charArt">` en haut de `frontend/index.html` :

```json
{"rob":{"idle":"art/braqueur-idle.png","win":"art/braqueur-joie.png","alarm":"art/braqueur-panique.png"},
 "insp":{"idle":"art/inspecteur.png","win":"art/inspecteur-fier.png","lose":"art/inspecteur-ko.png"}}
```

- États du Braqueur : `idle`, `search`, `win`, `dance`, `key`, `meh`, `alarm`, `throw`, `hack`, `run`.
- États de l'Inspecteur : `idle` (ou `peer`), `enter`, `stamp`, `win`, `lose`, `leave`, `run`.
- Un état sans image reprend `idle`. Les mouvements (saut, danse, tremblement, course) restent appliqués aux images.
- Les GIF, WebP et PNG animés marchent aussi, pour des personnages animés image par image.
- Les chemins sont relatifs à `index.html` : place les images dans `frontend/art/`.


### Décors illustrés (v8)

Le bloc `<script id="sceneArt">` en haut de `frontend/index.html` donne l'image de fond par lieu : clés `base`, `hotel`, `police`, `museum`, `casino`, `bank` (data URI ou chemin relatif, JPG/WebP 16:9, 1920 × 1080 conseillé). Un lieu sans image garde son fond dégradé CSS. Un voile sombre est posé par-dessus pour garder la grille lisible. Sources HD dans `art-source/`.

> **Note dépôt GitHub** : les `books_*.jsonl.zst` de `publish_files/` ne sont pas versionnés (trop lourds). Régénère-les avec `math/run.py` avant un envoi sur Stake Engine.
