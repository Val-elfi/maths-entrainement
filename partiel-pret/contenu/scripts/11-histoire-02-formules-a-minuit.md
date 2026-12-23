# 11 — Histoire animée : « Dans ce monde, à minuit, tu oublies les formules que tu n'as pas comprises »
Pilier C · ~65 s · rendu Fredon (style `vif`, voix gratuite) · ~10 min humain + rendu machine
Fichier : `../histoires/02-formules-a-minuit.json` (format `histoire/1`, `fredon story check` : **valide**, revalidée le 23/12/2026).
**Pack qui prolonge** : « Probas-stats pour l'info (L2-L3) » (gratuit, 120 questions), fiche 3 : V(X) = E(X²) − E(X)² ;
v3-03 (E(X) = 3 et V(X) = 2 → E(X²) = 11). Lien : [LIEN PACKS].

## L'histoire en une ligne
Malik perd 203 formules apprises par cœur à minuit ; Jade lui apprend à les reconstruire ; la 1re question demande de démontrer V(X) = E[X²] − E[X]².

## Accroche (0-2 s)
Le 1er plan est la règle du monde (bandeau en haut, plan drone). Texte d'accroche du kit : « 212 formules par cœur. À minuit, il lui en restait 9. »

## Fabrication (commandes, depuis le dépôt Skill-creation)
```
fredon story check   ~/partiel-pret/contenu/histoires/02-formules-a-minuit.json
fredon story preview ~/partiel-pret/contenu/histoires/02-formules-a-minuit.json    # regarder planche.jpg, corriger les « ! cadrage »
fredon story render  ~/partiel-pret/contenu/histoires/02-formules-a-minuit.json --brouillon
fredon story render  ~/partiel-pret/contenu/histoires/02-formules-a-minuit.json --style vif
```
(`fredon` = `python skills/usine-a-histoires/scripts/fredon.py`.) Voix gratuite uniquement (`ff_siwis`).
Regarder la vidéo en entier : sous-titres et étiquettes dans la zone utile (y 270-1240), rien sous les boutons.

## Publication
- Texte et hashtags : générés par Fredon dans `publication.md` (titre, accroche, question « Tu apprends par cœur ou tu reconstruis ? »).
- Ajouter en 1er commentaire épinglé (pas dans la vidéo) : « Les erreurs, c'est en révisant qu'il faut les faire.
  Des packs de révision gratuits, de la 6e à la licence : lien en bio. » (lien en bio = [LIEN PACKS])
- Cocher **contenu généré par IA** (voix de synthèse, images de synthèse). Public : pas pour enfants.
- Pas de « Roblox » dans le texte (personnages en blocs dessinés par Fredon).
