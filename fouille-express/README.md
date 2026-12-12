# Fouille Express (dépôt Slots)

Prototype de machine à sous originale sur le thème du braquage : on fouille un tiroir (grille 6 × 4) et chaque case révèle un objet. Selon les objets trouvés, on gagne ou non.

![Aperçu du jeu](apercu-jeu.png)

## Lancer le prototype

- **Jeu** : ouvrir `fouille-express.html` dans un navigateur (aucune installation).
- **Simulation des maths** : `node sim2.js` (Node.js requis). Affiche le retour moyen, le taux de gain et la fréquence du bonus, en jeu de base et en achat de bonus.

## Fichiers

| Fichier | Rôle |
|---|---|
| `fouille-express.html` | Prototype jouable (front) |
| `engine.js` | Moteur de tirage sans état : un tour complet renvoie une suite d'événements, comme un « book » Stake Engine |
| `sim2.js` | Simulation Monte-Carlo du RTP |
| `apercu-jeu.png`, `apercu-bonus.png` | Captures d'écran |

## Maths v0

- Grille 6 × 4, gains « pay anywhere » selon le nombre d'objets identiques (billets, montre, bague, lingot, diamant).
- Le coffre est le scatter : 3 / 4 / 5+ coffres donnent 8 / 10 / 12 fouilles gratuites, avec +1 au multiplicateur par coffre trouvé pendant le bonus.
- Gain max 5 000 × la mise. Achat du bonus à 17,5 × la mise.
- RTP simulé ≈ 96,4 % en jeu de base comme en achat.

## Prérequis Stake Engine (à respecter)

- RTP entre 90 et 98 % pour chaque mode, écart de 0,5 % maximum entre les modes.
- Gain max réellement atteignable (probabilité de l'ordre de 1 sur 10 millions au moins).
- Taux de gain du jeu de base d'au moins 1 tour sur 20.
- Tours sans état : pas de jackpot progressif ni de « gamble ».
- Maths à produire avec le Math SDK (books en `.jsonl` + tables de correspondance en `.csv`), front avec le Web SDK.

Ces règles viennent en partie de sources tierces : à revérifier dans la documentation officielle Stake Engine avant soumission.
