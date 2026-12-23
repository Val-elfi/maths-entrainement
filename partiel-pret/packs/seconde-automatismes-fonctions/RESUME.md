# RÉSUMÉ — pack « Seconde — automatismes et fonctions » (23/12/2026)
**Choix** : rang 9 de `catalogue/gamme.md` ; public de 15 ans (tutoiement, phrases courtes, forfaits, soldes, sport, trajets ; aucun lien, aucune collecte, aucune consigne par couleur).
**Programme (vérifié le 23/12)** : programme de 2nde GT, arrêté du 26/02/2026 (JO 27/03/2026, NOR MENE2602914A), BO n° 14 du 02/04/2026, appliqué en 2nde à la rentrée 2026 (pages des académies de Bordeaux et Toulouse ; NOR et BO : titre de la page officielle via recherche). Annexe PDF officielle (education.gouv.fr) lue en entier. Page BO : 403 aux robots.
**Fait** : `construire_pack.py` → `pack.json` 100 % original : 9 fiches, 112 questions (4 × 28), 9 trèfles ☘ (8 %). Thèmes : calcul 12, littéral 12, équations/intervalles/valeur absolue 12, pourcentages 12, fonctions 12, fonctions de référence 12, vecteurs/droites 12, stats 8, probas 8, Python 8, logique 4.
**Fait** : chaque piège expliqué (une phrase par distracteur) ; conventions écrites dans les énoncés ; positions de la bonne réponse équilibrées (26/26/26/25) ; programmes Python affichés ligne par ligne.
**Fait** : page autonome `seconde-automatismes-fonctions.html` (« ← Accueil » vers ../index.html, sans prénom), `fiche-produit.md` (contenu seul), pack ajouté à `PAGES` entre Brevet et Première, `index.html` régénéré (7 packs, 800 questions).
**Vérifié (calculs)** : `verifier_calculs.py` : 112/112 questions recalculées option par option (sympy exact ; Python des énoncés exécuté ; logique par table de vérité ou grille), aucune « à relire » ; mutation 337/337 ; `--fausser a2-01` le montre.
**Vérifié (moteur)** : `valider --strict` : 0 erreur, 0 « à vérifier » ; `verifier_page.mjs … captures hors-ligne` : 102/102 (génération finale du 23/12).
**Captures regardées** : QCM bureau et mobile, chrono mobile, PDF p. 1, code Python, tableaux de variations, tableaux croisés, fiches 6 et 9 sur mobile.
**Corrigé après captures** : tableaux croisés trop larges sur téléphone (en-têtes raccourcis), tableau des classes mis à la verticale, fiche 6 passée d'un tableau à une liste, deux bonnes réponses trop longues (signalées par `valider`).
**Pas vérifié** : arrêté lui-même (403) ; ni professeur de 2nde ni élèves ; Firefox/Safari ; axe-core absent.
**Limite** : pas de figure (courbes décrites en texte) ; géométrie classique (Pythagore, aires) et histogrammes hors pack ; écart type interprété, pas calculé.
**Règles respectées** : aucun cours privé ni dossier privé lu ; aucun manuel ni exemple officiel repris ; ni prix ni texte de vente.
**À décider** : relecture tierce comme les autres packs ; figures SVG de courbes ; mode « réponse courte » côté moteur.
