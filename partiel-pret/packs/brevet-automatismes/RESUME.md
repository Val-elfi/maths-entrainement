# RÉSUMÉ — pack « Brevet 2027 — Automatismes » (22/12/2026)

**Fait** : `pack.json` original (9 fiches méthode, 120 questions = 4 niveaux × 30, 8 trèfles), écrit dans `construire_pack.py` (source lisible, options mélangées de façon reproductible). Niveau 3e, `type_source` « programme », chaque question cite BO 2020 cycle 4 + thème + automatismes DNB oct. 2025.
**Fait** : `brevet-automatismes.html` (autonome, hors ligne, sans prénom, lien « ← Accueil » vers ../index.html), `fiche-produit.md` (contenu seulement : ni prix ni texte de vente, nouvelle consigne), captures dans `captures/` (8).
**Vérifié** : `verifier_calculs.py` : 111/120 questions recalculées en fractions exactes, chaque option lue telle qu'affichée ; l'ensemble des options justes = les bonnes réponses déclarées (donc aucune question à deux bonnes réponses). Résultat OK.
**Vérifié** : le vérificateur lui-même : 111/111 réponses volontairement faussées détectées ; refait le 22/12 sur tous les distracteurs : 313/313.
**Vérifié** : `valider --strict` : 0 erreur, 0 point « à vérifier ».
**Vérifié** : Chromium réseau coupé : 22/22 (réponses, score, mode erreurs, sauvegarde, clavier, 129 formules KaTeX sans erreur, mobile, aucune requête, aucune erreur console) + trèfle et calcul π testés à part. Captures 1, 3, 4, 5, 6, 7 regardées.
**Corrigé après captures** : gras Markdown contenant une formule non rendu (4 lignes réécrites) ; fractions trop petites dans les options (passées en \dfrac).
**Pas vérifié** : 9 questions de vocabulaire (justification écrite, liste affichée par le script) ; relecture par un enseignant ; test avec des élèves ; Firefox/Safari.
**Pas vérifié** : formulations des distracteurs comme « erreurs fréquentes » : choisies d'après l'expérience, pas d'après une étude.
**Limite** : pas de figure (lecture graphique en texte : points, tableau de valeurs) ; pas de mode chrono 20 min ni PDF.
**Relecture tierce (22/12/2026)** : 90/120 questions relues (niveaux 1-2 en entier, moitié des 3-4, graine 20261224), élève + enseignant : 0 bloquant ; 2 importants corrigés (f1-02 : distracteur « courbe passant par l'origine » vrai ; format DNB 2027 : 1re partie « automatismes et applications directes », réponses courtes, **pas de QCM**, plus de liste — sous-titre, fiche « À retenir », sources et méta corrigés) ; 40 explications complétées ; n1-02 (3 pièges expliqués) corrigé ensuite (§ 7.3). Format DNB 2027 confirmé sur le BO spécial n° 4 lu (§ 7.4). Détail : `packs/RELECTURE-ORIGINAUX.md`.
**À décider** : lire la note DNB 2027 du BO spécial n° 4 du 17/09/2026 dans un navigateur (403 aux robots, confirmée par 3 académies) ; mode « réponse courte » au moteur ; relecture par un enseignant en exercice ; figures SVG.
