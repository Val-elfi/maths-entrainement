# Partiel Prêt (nom de travail)

Un cours en PDF devient une page de révision autonome : fiche résumé + QCM corrigé (environ 100 questions,
4 niveaux, explications liées aux pages du cours, mode « revoir mes erreurs »).

Projet en construction (branche `partiel-pret`). Rien n'est en vente : on construit le produit d'abord.
Point d'entrée : `packs/index.html` (les packs et la démo).

| Dossier | Contenu |
|---|---|
| `moteur/` | générateur Python : PDF → texte → pack JSON → page HTML, avec contrôles qui bloquent un QCM faux |
| `packs/` | 4 packs originaux (brevet, 1re, Tle spé, probas-stats L2-L3) ; **`packs/index.html` = page d'accueil publique** (sans prix, sans script, sans collecte), refaite par `python packs/construire_index.py` |
| `site/` | ancienne page de vente statique, mentions légales, CGV, confidentialité — **en pause : pas de vente pour l'instant** (voir `site/MISE-EN-LIGNE.md`) ; `site/demo.html` = la démo |
| `contenu/` | stratégie de vidéos courtes, scripts, histoires animées, calendrier |
| `business/` | coûts, modèle, plan de lancement, indicateurs |
| `recherche/` | marché, concurrence, cadre légal (sources datées) |

Les pages de révision des clients et les cours des enseignants ne sont jamais publiés ici.
