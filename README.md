# Slots

Machines à sous originales sur le thème du braquage, pensées pour Stake Engine.

| Dossier | Contenu |
|---|---|
| [`rob-cash/`](rob-cash/) | **Rob Cash**, la version actuelle : tiroir 8 × 5 qui paie en ways, braquages dans 5 lieux avec une mécanique chacun, mode Ante, maths Math SDK et front graphique. Voir son [README](rob-cash/README.md). |
| [`fouille-express/`](fouille-express/) | Premier prototype (archive). |
| [`moteurs/`](moteurs/) | **Moteurs réutilisables** : des modèles de slot complets (maths + front) où il suffit de changer les réglages et les graphismes. Premier modèle : [Megaways](moteurs/megaways/). |

**Books non inclus** : les fichiers `rob-cash/publish_files/books_*.jsonl.zst` (≈ 400 Mo au total) ne sont pas dans le dépôt, à cause de la limite de taille de GitHub. Les tables `lookUpTable_*.csv` et `index.json` y sont. Pour obtenir les books, relancer les simulations avec `rob-cash/math/run.py` (voir le README de Rob Cash).
