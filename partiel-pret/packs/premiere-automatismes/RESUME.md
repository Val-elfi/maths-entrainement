# RÉSUMÉ — pack « Automatismes de Première » (22/12/2026)

**Choix** : rang 3 de `catalogue/gamme.md` (EAM 1re spé, QCM d'automatismes, 6 points), premier pack lycée ; confirmé par `catalogue/programmes.md`.
**Fait** : `construire_pack.py` → `pack.json` original : 9 fiches, 120 questions (4 × 30), 10 trèfles ☘ (8 %), 4 tableaux HTML. Chaque question cite le BO n° 14 du 02/04/2026 + la rubrique (1re spé ou 2nde) ; 42 automatismes de 1re, 46 de 2nde, 32 réflexes sur les notions de 1re.
**Fait** : `premiere-automatismes.html` (autonome, hors ligne, sans prénom, « ← Accueil » vers ../index.html), `fiche-produit.md` (contenu seul, ni prix ni vente), 17 captures + PDF dans `captures/`.
**Vérifié (source)** : annexe PDF officielle 1re spé et 2nde (education.gouv.fr) lue : listes d'automatismes et rubriques reprises mot pour mot dans les références.
**Vérifié (source)** : « BO n° 14 du 2 avril 2026 » = titre de la page officielle MENE2602917A (relevé par recherche web) ; application rentrée 2026 (ac-bordeaux, ac-nancy-metz). Format EAM : dossier de presse « Examens 2026 » lu (2 h, sans calculatrice, QCM d'automatismes sur 6 points).
**Vérifié (calculs)** : `verifier_calculs.py` (sympy, exact) : 120/120 questions recalculées option par option, aucune « à relire » ; mutation 349/349 réponses faussées exprès détectées ; `--fausser ID` le montre sur une question.
**Vérifié (moteur)** : `valider --strict` : 0 erreur, 0 « à vérifier » ; `verifier_page.mjs` hors ligne : 68/68.
**Captures regardées** : QCM, résumé, formules, mobile, partiel blanc, PDF p. 1, tableaux croisés (bureau, mobile), trèfles, racines dans les options. **Corrigé** : « % » et « » » seuls en début de ligne (espaces insécables ajoutées hors formules) ; guillemets doublés en pied de page.
**Pas vérifié** : pages BO elles-mêmes (403 aux robots) ; note de service BO spécial n° 4 du 17/09/2026 (format EAM 2027, éventuelle liste officielle d'automatismes) : **à vérifier** ; explications (texte) relues par moi seul ; ni enseignant ni élèves ; Firefox/Safari ; distracteurs « erreurs fréquentes » choisis d'expérience, pas d'après une étude.
**Limite** : pas de figure (lectures graphiques en texte) ; pas de version « 1re sans spécialité » (autre programme).
**Moteur** : aucun bug rencontré ; le bug `#r-lire` de `verifier_page.mjs` signalé par le pack brevet est corrigé.
**À décider** : relecture humaine avant diffusion ; lien depuis `../index.html` (non modifié ici) ; pack « 1re sans spé » ensuite (rang 5).
