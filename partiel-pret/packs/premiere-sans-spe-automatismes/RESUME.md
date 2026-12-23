# RÉSUMÉ — pack « 1re sans spécialité maths : automatismes et modèles » (23/12/2026)
**Choix** : rang 5 de `catalogue/gamme.md` ; distinct du pack « 1re spé » (pas de discriminant, dérivée, $e^x$, trigo).
**Fait** : `construire_pack.py` → `pack.json` original : 9 fiches, 116 questions (29/30/28/29), 9 ☘ (7,8 %), 9 thèmes (champ `groupe`), 6 tableaux HTML, contextes budget, santé, environnement, sport.
**Fait** : `premiere-sans-spe-automatismes.html` (autonome, hors ligne, sans `--pour`, « ← Accueil » → ../index.html) ; ajouté à `../construire_index.py` après la 1re spé (index : 8 packs, 936 questions) ; `fiche-produit.md` (contenu seul).
**Vérifié (source, lu)** : annexe PDF officielle « Programme de mathématiques intégré à l'enseignement scientifique en 1re générale » (7 p.) et annexe de 2nde (liste d'automatismes à entretenir) ; parution BO du 02/04/2026, application rentrée 2026 (académie de Bordeaux).
**Vérifié (source, lu)** : note de service EAM du 11/09/2026 (MENE2622640N, PDF intégral du BO spécial n° 4) : sujet propre aux élèves sans spé, 2 h, sans calculatrice, partie 1 = questions à réponses courtes sur 6 points, session 2028.
**Dit dans la page** : l'épreuve n'est pas un QCM ; la page est un entraînement (sous-titre, fiche « À retenir »).
**Vérifié (calculs)** : `verifier_calculs.py` (sympy exact, phrases des ☘ recalculées) : 116/116, aucune « à relire » ; mutation 332/332 ; `--fausser ID` détecté.
**Vérifié (moteur)** : `valider --strict` 0 erreur, 0 « à vérifier » ; `verifier_page.mjs … captures hors-ligne` : 104/104.
**Captures regardées (390 px)** : `15-mobile-*` (tableaux, ☘, options longues), résumé, chrono mobile. **Corrigé** : tableau des températures transposé (colonne coupée), « environ » qui trahissait x3-02, distracteur « 2,4 » (proba > 1) remplacé.
**Pas vérifié** : page BO elle-même (403) : n° 14, NOR MENE2602916A et arrêté du 26/02/2026 relevés par recherche ; liste d'automatismes 2025-2026 (BO du 12/06/2025) : référence à vérifier.
**Limite** : pas de figure (courbes décrites en texte) ; tableur, simulation, impôt par morceaux non couverts.
**Pas fait** : relecture par un enseignant, test avec des élèves, Firefox/Safari.
**À décider** : mode « réponse courte » du moteur (collerait mieux à l'épreuve) ; figures SVG quand le moteur les aura.
