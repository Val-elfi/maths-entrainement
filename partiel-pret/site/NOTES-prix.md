# Prix de lancement — justification

Prix proposés (modifiables dans `config.js`, un seul endroit) :

| Offre | Prix | Prix par cours |
|---|---|---|
| 1 cours | 15 € | 15 € |
| 3 cours | 39 € | 13 € |
| Semestre — 6 cours | 69 € | 11,50 € |

Packs par niveau (contenu original, pas encore écrits : affichés « en préparation ») :

| Pack | Prix proposé |
|---|---|
| Brevet — maths 3e | 7 € |
| Spécialité maths — 1re | 9 € |
| Spécialité maths — Terminale | 9 € |
| Maths L1 — analyse et algèbre | 9 € |

Ce sont des prix **provisoires**, affichés « prix de lancement ». Rien n'est testé sur de vrais clients.

## Repères publics (recherches du 21/12/2026)

| Repère | Prix trouvé | Fiabilité | Source |
|---|---|---|---|
| Cours particulier de maths (Superprof) | prix moyen ≈ 21 €/h ; ≈ 22 €/h « selon le niveau » | Moyenne affichée par Superprof, tous niveaux confondus. Pas de chiffre propre au supérieur. | [superprof.fr/maths](https://www.superprof.fr/maths/), [blog Superprof](https://www.superprof.fr/blog/cout-cours-particuliers/) |
| Cours particulier, profil supérieur | jusqu'à 80 €/h pour un profil ingénieur (une annonce) | Un seul profil, pas une moyenne | résultats de recherche Superprof |
| Studocu Premium | ≈ 10 €/mois en équivalent, facturé au trimestre ou à l'année ; 14,99 € et 34,99 € vus sur l'App Store NL/DE | **À vérifier** : la page officielle n'affiche pas le prix sans compte ; sources tierces contradictoires | [kinescope.com/edtech-map/studocu](https://kinescope.com/edtech-map/studocu), [studocu.com/fr/premium](https://www.studocu.com/fr/premium) |
| Quizlet Plus | 9,99 € et 44,99 € sur l'App Store FR (probablement mois et an) | **À vérifier** : période non précisée | [App Store FR](https://apps.apple.com/FR/app/id546473125) |
| Annales / fiches de partiels universitaires | aucun prix public trouvé | — | recherche sans résultat exploitable |
| Livre parascolaire bac (Prépabac maths spécialité Tle, Hatier) | 9,99 € et 12,90 € (éditions 2025) | Prix éditeur vus en résultat de recherche, édition 2026-2027 **à vérifier** | [editions-hatier.fr](https://www.editions-hatier.fr/node/41799) |
| Frais Stripe (cartes standard EEE) | 1,5 % + 0,25 € par paiement | Page officielle Stripe France, à revérifier avant ouverture | [stripe.com/fr/pricing](https://stripe.com/fr/pricing) |

## Raisonnement

1. **Plafond psychologique** : une heure de cours particulier de maths coûte environ 21 € (moyenne Superprof). 1 cours à 15 € reste sous ce prix, pour un outil réutilisable jusqu'au partiel.
2. **Plancher** : un abonnement générique (Studocu, Quizlet) coûte environ 10 € par mois, mais il ne part pas du cours de l'étudiant. Une page faite sur **son** cours vaut plus qu'un mois d'abonnement générique.
3. **Temps de travail** : la relecture humaine d'un QCM de 100 questions prend du temps (estimation : 30 à 60 min, **à mesurer** sur les premières commandes). À 15 €, il reste environ 14,52 € après Stripe (15 × 1,5 % + 0,25 = 0,48 €), puis les cotisations de micro-entrepreneur (environ 21 % pour les prestations de services selon une fiche privée, taux **à vérifier** sur l'Urssaf), soit environ 11,40 € net. Sous 12-13 €, ça ne paie plus le temps de relecture.
4. **Packs** : la remise (13 € puis 11,50 € par cours) pousse à acheter plusieurs matières au même moment (un semestre = souvent 5 à 8 matières). Le coût marginal baisse un peu quand les cours se ressemblent.
5. **Pourquoi pas plus cher ?** Pas de notoriété, pas d'avis clients au lancement. Le prix bas sert à obtenir les 10-20 premières commandes et des retours. On remonte ensuite (ex. 19 € / 49 € / 89 €) si la demande suit.

6. **Packs par niveau** : un livre parascolaire de bac coûte environ 10 à 13 € (Prépabac, Hatier). Un pack numérique uniquement « fiches + QCM corrigé », sans la notoriété d'un éditeur, doit être un peu en dessous : 9 € (7 € pour le brevet, public plus jeune, budget parent). Avec Stripe, 9 € rapportent 8,62 € avant cotisations (9 × 1,5 % + 0,25 = 0,385 €). Le pack est écrit une fois et vendu ensuite sans travail par vente : c'est la partie « revenu passif » du projet.

## À décider par toi
- Garder ou non 15 / 39 / 69 €.
- La limite « 80 pages par cours » et la validité « 6 mois » des packs.
- La promesse « remboursé si pas livré en 24 h » : c'est un engagement, ne l'affiche que si tu peux le tenir pendant les partiels.
