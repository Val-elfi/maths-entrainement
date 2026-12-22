# RÉSUMÉ — pack « Algèbre linéaire pour l'info (L1-L2) » (22/12/2026)

**Choix** : rang 6 de `catalogue/gamme.md` ; périmètre = maquettes publiques [S14]-[S16] de `catalogue/programmes.md` (tronc commun L1-L2, point 3), citées dans la référence de chaque question (libellé « Référence : » du moteur).
**Fait** : `construire_pack.py` → `pack.json` original : 10 fiches, 120 questions (4 × 30), 13 trèfles ☘ (11 %), 57 avec matrices ; exemples d'info (transformations 2D/3D, coordonnées homogènes, Markov, PageRank, parité et Hamming sur F2, moindres carrés, Fibonacci).
**Fait** : `algebre-lineaire-info.html` (autonome, hors ligne, sans prénom, « ← Accueil » vers ../index.html), `fiche-produit.md` (contenu seul, ni prix ni vente), captures + PDF de 53 pages dans `captures/`.
**Règle respectée** : aucun cours d'enseignant ni dossier privé lu ; aucun manuel, sujet ni cours en ligne copié.
**Vérifié (calculs)** : `verifier_calculs.py` (sympy exact, données ressaisies) : 120/120 questions recalculées option par option, aucune « à relire » ; affirmations testées sur matrices symboliques, contre-exemples ou grilles exhaustives ; mutation 352/352 détectées ; `--fausser d1-01` le montre.
**Vérifié (moteur)** : `valider --strict` : 0 erreur, 0 « à vérifier » ; `verifier_page.mjs` hors ligne : 84/84 (captures dans mon dossier).
**Vérifié (affichage)** : les 120 questions ouvertes et corrigées à 390 px et 1280 px : aucun débordement, aucune erreur KaTeX (script de contrôle hors dépôt).
**Captures regardées** : QCM, résumé, mobile, PDF p. 1, Hamming (mobile), PageRank, projection (mobile), transposition 4 × 4 (mobile), homogènes, fiches déterminant et informatique.
**Corrigé** : `\mathrm{rg} f` affiché « rgf » → `\operatorname` ; gras Markdown contenant une formule (non rendu) ; famille de 3 vecteurs de R⁴ qui débordait sur téléphone (e2-02) ; renvoi « le dernier » refusé par le validateur.
**Pas vérifié** : contenu réel des UE (noms seulement ; Nanterre date de 2022) ; explications relues par moi seul ; ni enseignant ni étudiants ; Firefox/Safari.
**Limites** : formes quadratiques non traitées ; pas de figure (transformations décrites par leurs matrices) ; conventions fixées dans chaque énoncé (Markov en ligne, homogènes en colonne, X = PX').
**À décider** : relecture humaine avant diffusion ; lien depuis `../index.html` (non modifié ici).
