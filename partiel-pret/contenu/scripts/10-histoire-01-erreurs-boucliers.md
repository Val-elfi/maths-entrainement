# 10 — Histoire animée : « Dans ce monde, chaque erreur corrigée devient un bouclier »
Pilier C · ~65 s · rendu Fredon (style `vif`, voix gratuite) · ~10 min humain + rendu machine
Fichier : `../histoires/01-erreurs-boucliers.json` (format `histoire/1`, `fredon story check` : **valide**, revalidée le 23/12/2026).
**Pack qui prolonge** : tous les packs gratuits ont le mode « Revoir mes erreurs » et « À revoir aujourd'hui » (les
questions ratées reviennent les jours suivants) : c'est la règle de l'histoire. La loi normale ratée par Sami :
« Probas-stats pour l'info », fiche 5 « Lois continues, loi normale ». Lien : [LIEN PACKS].

## L'histoire en une ligne
Nora ne se trompe jamais car elle ne s'exerce jamais ; au partiel, zéro bouclier. Sami lui donne ses erreurs corrigées.

## Accroche (0-2 s)
Le 1er plan est la règle du monde (bandeau en haut, plan drone). Texte d'accroche du kit : « Elle ne se trompait jamais. C'était son problème. »

## Fabrication (commandes, depuis le dépôt Skill-creation)
```
fredon story check   ~/partiel-pret/contenu/histoires/01-erreurs-boucliers.json
fredon story preview ~/partiel-pret/contenu/histoires/01-erreurs-boucliers.json    # regarder planche.jpg, corriger les « ! cadrage »
fredon story render  ~/partiel-pret/contenu/histoires/01-erreurs-boucliers.json --brouillon
fredon story render  ~/partiel-pret/contenu/histoires/01-erreurs-boucliers.json --style vif
```
(`fredon` = `python skills/usine-a-histoires/scripts/fredon.py`.) Voix gratuite uniquement (`ff_siwis`).
Regarder la vidéo en entier : sous-titres et étiquettes dans la zone utile (y 270-1240), rien sous les boutons.

## Publication
- Texte et hashtags : générés par Fredon dans `publication.md` (titre, accroche, question « Tu es plutôt Nora ou Sami ? »).
- Ajouter en 1er commentaire épinglé (pas dans la vidéo) : « Les erreurs, c'est en révisant qu'il faut les faire.
  Des packs de révision gratuits, de la 6e à la licence : lien en bio. » (lien en bio = [LIEN PACKS])
- Cocher **contenu généré par IA** (voix de synthèse, images de synthèse). Public : pas pour enfants.
- Pas de « Roblox » dans le texte (personnages en blocs dessinés par Fredon).
