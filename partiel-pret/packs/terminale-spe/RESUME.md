# RÉSUMÉ — pack « Bac spé maths Tle : 120 questions avant le bac blanc » (22/12/2026)

**Choix** : rang 4 de `catalogue/gamme.md` ; périmètre = programme de spécialité maths de Tle générale, BO spécial n° 8 du 25/07/2019, en vigueur pour le bac 2027 (`catalogue/programmes.md` [S5] [S6]).
**Fait** : `construire_pack.py` → `pack.json` original : 10 fiches, 120 questions (4 × 30), 12 trèfles ☘ (10 %), 15 rubriques du programme (géométrie 15, probas 23, analyse 73, dénombrement 9). Chaque question cite « BO + rubrique officielle ».
**Fait** : `terminale-spe.html` (autonome, hors ligne, sans prénom, « ← Accueil » vers ../index.html, seul lien de la page), `fiche-produit.md` (contenu seul), 24 captures + PDF de 40 pages dans `captures/`.
**Règle respectée** : aucun cours d’enseignant lu ; aucun manuel, sujet de bac ni cours copié ; aucun lien social, aucune collecte.
**Vérifié (source)** : annexe PDF officielle (eduscol, [S6]) lue : intitulés de rubriques, contenus et capacités attendues ; questions limitées aux contenus (pas les approfondissements).
**Vérifié (source, indirect)** : « BO spécial n° 8 du 25/07/2019, arrêté du 19/07/2019, NOR MENE1921246A » = titre de la page officielle education.gouv.fr relevé par recherche web ; la page BO et Légifrance répondent 403 ; date recoupée par une réponse ministérielle (AN, QE 17031) pour le même lot d'arrêtés.
**Vérifié (calculs)** : `verifier_calculs.py` : 120/120 questions recalculées option par option (sympy, sympy.stats, fractions, énumération ; affirmations testées sur des familles d'exemples) ; mutation 349/349 détectées ; `--fausser in1-01` le montre. Chiffres des explications recalculés à part.
**Vérifié (moteur)** : `valider --strict` : 0 erreur, 0 « à vérifier » ; `verifier_page.mjs … captures hors-ligne` : 83/83 (dernière génération).
**Captures regardées** : QCM, résumé, formules, mobile, partiel blanc, PDF p. 1 et 40, fiches (dérivées, probas, espace), questions ☘ et longues (bureau, mobile). **Corrigé** : gras Markdown contenant une formule, « ; » et « ) » seuls en début de ligne, énoncé en texte brut (so2-01), option trop longue (co0-01).
**Pas vérifié** : texte de l'arrêté lui-même (403) ; explications relues par moi seul ; ni enseignant ni élèves ; Firefox/Safari.
**Limite** : pas de figure ; QCM seulement (pas de rédaction) ; partie « Algorithmique (listes) » non couverte ; un « ? » peut encore passer seul à la ligne après une formule sur mobile (rendu du moteur).
**À décider** : relecture humaine avant diffusion ; lien depuis `../index.html` (non modifié ici) ; version 2027-2028 (nouveau programme de Tle) après relecture.
