# 12 — Histoire animée : « Dans ce monde, le partiel porte sur le chapitre que tu as le moins révisé »
Pilier C · ~65 s · rendu Fredon (style `vif`, voix gratuite) · ~10 min humain + rendu machine
Fichier : `../histoires/03-chapitre-le-moins-revise.json` (format `histoire/1`, `fredon story check` : **valide**, le 21/12/2026).

## L'histoire en une ligne
Inès laisse exprès la moyenne de côté pour tomber dessus… mais la note est multipliée par le temps de révision : zéro.

## Accroche (0-2 s)
Le 1er plan est la règle du monde (bandeau en haut, plan drone). Texte d'accroche du kit : « Elle a trouvé la faille du partiel. Presque. »

## Fabrication (commandes, depuis le dépôt Skill-creation)
```
fredon story check   ~/partiel-pret/contenu/histoires/03-chapitre-le-moins-revise.json
fredon story preview ~/partiel-pret/contenu/histoires/03-chapitre-le-moins-revise.json    # regarder planche.jpg, corriger les « ! cadrage »
fredon story render  ~/partiel-pret/contenu/histoires/03-chapitre-le-moins-revise.json --brouillon
fredon story render  ~/partiel-pret/contenu/histoires/03-chapitre-le-moins-revise.json --style vif
```
(`fredon` = `python skills/usine-a-histoires/scripts/fredon.py`.) Voix gratuite uniquement (`ff_siwis`).
Regarder la vidéo en entier : sous-titres et étiquettes dans la zone utile (y 270-1240), rien sous les boutons.

## Publication
- Texte et hashtags : générés par Fredon dans `publication.md` (titre, accroche, question « Toi, tu aurais laissé quel chapitre ? »).
- Ajouter en 1er commentaire épinglé (pas dans la vidéo) : « Les erreurs, c'est en révisant qu'il faut les faire.
  Si tu veux ton cours en fiche + QCM corrigé : lien en bio. »
- Cocher **contenu généré par IA** (voix de synthèse, images de synthèse). Public : pas pour enfants.
- Pas de « Roblox » dans le texte (personnages en blocs dessinés par Fredon).
