# RÉSUMÉ — pack « Automatismes de Première » (22/12/2026)

**Choix** : rang 3 de `catalogue/gamme.md` (EAM 1re spé, QCM d'automatismes, 6 points), premier pack lycée ; confirmé par `catalogue/programmes.md`.
**Fait** : `construire_pack.py` → `pack.json` original : 9 fiches, 120 questions (4 × 30), 10 trèfles ☘ (8 %), 4 tableaux HTML. Chaque question cite le BO n° 14 du 02/04/2026 + la rubrique (1re spé ou 2nde) ; 42 automatismes de 1re, 46 de 2nde, 32 réflexes sur les notions de 1re.
**Fait** : `premiere-automatismes.html` (autonome, hors ligne, sans prénom, « ← Accueil » vers ../index.html), `fiche-produit.md` (contenu seul, ni prix ni vente), 17 captures + PDF dans `captures/`.
**Vérifié (source)** : annexe PDF officielle 1re spé et 2nde (education.gouv.fr) lue : listes d'automatismes et rubriques reprises mot pour mot dans les références.
**Vérifié (source)** : « BO n° 14 du 2 avril 2026 » = titre de la page officielle MENE2602917A (relevé par recherche web) ; application rentrée 2026 (ac-bordeaux, ac-nancy-metz). Format EAM : dossier de presse « Examens 2026 » lu (2 h, sans calculatrice, QCM d'automatismes sur 6 points).
**Vérifié (calculs)** : `verifier_calculs.py` (sympy, exact) : 120/120 questions recalculées option par option, aucune « à relire » ; mutation 349/349 réponses faussées exprès détectées ; `--fausser ID` le montre sur une question.
**Vérifié (moteur)** : `valider --strict` : 0 erreur, 0 « à vérifier » ; `verifier_page.mjs` hors ligne : 68/68.
**Captures regardées** : QCM, résumé, formules, mobile, partiel blanc, PDF p. 1, tableaux croisés (bureau, mobile), trèfles, racines dans les options. **Corrigé** : « % » et « » » seuls en début de ligne (espaces insécables ajoutées hors formules) ; guillemets doublés en pied de page.
**Pas vérifié** : pages BO elles-mêmes (403 aux robots). Note de service EAM du 11/09/2026 (BO spécial n° 4 du 17/09/2026) relue via l'académie de Toulouse : partie 1 en **questions à réponses courtes, QCM écarté** ; barème et calculatrice 2027 non confirmés. Ni enseignant ni élèves ; Firefox/Safari.
**Limite** : pas de figure (lectures graphiques en texte) ; pas de version « 1re sans spécialité » (autre programme).
**Relecture tierce (22/12/2026)** : 90/120 questions relues (niveaux 1-2 en entier, moitié des 3-4, graine 20261224) : 0 bloquant ; 1 important corrigé (fiche « À retenir : le QCM d'automatismes » → format 2027, chercher sa réponse avant les options ; méta et fiche produit) ; 23 explications complétées ; références BO n° 14 du 02/04/2026 confirmées. Détail : `packs/RELECTURE-ORIGINAUX.md`.
**À décider** : relecture humaine avant diffusion ; lien depuis `../index.html` (non modifié ici) ; pack « 1re sans spé » ensuite (rang 5).
