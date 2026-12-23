"""Chaque contrôle est déclenché par un pack fautif fait exprès."""

import pytest

from partiel_pret import latex
from partiel_pret.valider import (ATTENTION, ERREUR, Options, enonce_dependant, renvoi_au_cours, renvois_de_place,
                                  valider)


def test_pack_valide_sans_probleme(pack_valide):
    r = valider(pack_valide)
    assert r.problemes == [], r.texte()
    assert not r.bloquant(strict=True)


def test_demo_sans_probleme(demo):
    r = valider(demo)
    assert r.problemes == [], r.texte()
    assert r.stats["par_niveau"] == {"Limpide": 10, "Propriétés": 10, "Formules": 10, "Calculs et pièges": 10}


def _q(p, i=0):
    return p["questions"][i]


# (description, mutation, code attendu, gravité)
CAS = [
    ("champ obligatoire absent", lambda p: p.pop("titre"), "STRUCTURE", ERREUR),
    ("champ inconnu (faute de frappe)", lambda p: _q(p).update(reponse=[0]), "STRUCTURE", ERREUR),
    ("mauvais type", lambda p: _q(p).update(multi="non"), "STRUCTURE", ERREUR),
    ("niveau booléen", lambda p: _q(p).update(niveau=True), "STRUCTURE", ERREUR),
    ("format inconnu", lambda p: p.update(format="autre@9"), "FORMAT_INCONNU", ERREUR),
    ("type de source inconnu", lambda p: p.update(type_source="livre"), "TYPE_SOURCE", ERREUR),
    ("date illisible", lambda p: p["meta"].update(date="21/12/2026"), "META_DATE", ATTENTION),
    ("section vide", lambda p: p["resume"]["sections"][0].update(contenu="  "), "SECTION_VIDE", ERREUR),
    ("format de section inconnu", lambda p: p["resume"]["sections"][0].update(format="rtf"), "SECTION_FORMAT", ERREUR),
    ("id de section en double", lambda p: [s.update(id="r-a") for s in p["resume"]["sections"]], "SECTION_ID", ERREUR),
    ("niveau hors limites", lambda p: _q(p).update(niveau=7), "NIVEAU_HORS_LIMITES", ERREUR),
    ("niveau sans question", lambda p: p["niveaux"].append("Bonus"), "NIVEAU_VIDE", ERREUR),
    ("trop peu de questions dans un niveau",
     lambda p: p.update(questions=[q for q in p["questions"] if q["niveau"] != 0 or "0-0 " in q["enonce"]]),
     "NIVEAU_PEU_DE_QUESTIONS", ATTENTION),
    ("niveaux déséquilibrés", lambda p: p["questions"].extend(dict(q, enonce=q["enonce"] + f" ({k})")
                                                             for k in range(3) for q in p["questions"][:5]),
     "NIVEAUX_DESEQUILIBRES", ATTENTION),
    ("questions pas rangées", lambda p: p["questions"].reverse(), "NIVEAUX_DESORDRE", ATTENTION),
    ("énoncé vide", lambda p: _q(p).update(enonce=""), "ENONCE_VIDE", ERREUR),
    ("une seule option", lambda p: _q(p).update(options=["seule"], reponses=[0]), "OPTIONS_NOMBRE", ERREUR),
    ("sept options", lambda p: _q(p).update(options=[f"opt {k}" for k in range(7)]), "OPTIONS_NOMBRE", ERREUR),
    ("option vide", lambda p: _q(p)["options"].__setitem__(1, " "), "OPTION_VIDE", ERREUR),
    ("options en double", lambda p: _q(p)["options"].__setitem__(1, "  Valeur numéro A0 "), "OPTIONS_EN_DOUBLE", ERREUR),
    ("options en double (accolades LaTeX)", lambda p: _q(p).update(options=["$x^2$", "$x^{2}$", "$x$", "$2x$"]),
     "OPTIONS_EN_DOUBLE", ERREUR),
    ("options en double (\\frac12)", lambda p: _q(p).update(options=["$\\frac12$", "$\\dfrac{1}{2}$", "$2$", "$1$"]),
     "OPTIONS_EN_DOUBLE", ERREUR),
    ("options en double (\\left( et espaces)",
     lambda p: _q(p).update(options=["$\\left( a + b \\right)^2$", "$(a+b)^2$", "$a^2$", "$b^2$"]), "OPTIONS_EN_DOUBLE", ERREUR),
    ("barème inconnu", lambda p: p["meta"].update(bareme_multi="moitié"), "BAREME_INCONNU", ERREUR),
    ("aucune réponse", lambda p: _q(p).update(reponses=[]), "REPONSE_ABSENTE", ERREUR),
    ("indice hors limites", lambda p: _q(p).update(reponses=[4]), "REPONSE_HORS_LIMITES", ERREUR),
    ("indice négatif", lambda p: _q(p).update(reponses=[-1]), "REPONSE_HORS_LIMITES", ERREUR),
    ("réponse texte introuvable", lambda p: _q(p).update(reponses=["valeur inexistante"]), "REPONSE_INTROUVABLE", ERREUR),
    ("réponse en double", lambda p: _q(p).update(multi=True, reponses=[0, 0, 1]), "REPONSE_EN_DOUBLE", ERREUR),
    ("choix unique, deux réponses", lambda p: _q(p).update(reponses=[0, 1]), "CHOIX_UNIQUE_PLUSIEURS_REPONSES", ERREUR),
    ("trèfle avec une seule réponse", lambda p: _q(p).update(multi=True), "MULTI_UNE_SEULE_REPONSE", ATTENTION),
    ("trèfle tout juste", lambda p: _q(p).update(multi=True, reponses=[0, 1, 2, 3]), "MULTI_TOUT_JUSTE", ATTENTION),
    ("dollars impairs", lambda p: _q(p).update(enonce="Que vaut $x^2 ?"), "LATEX_DOLLARS_IMPAIRS", ERREUR),
    ("dollars impairs dans le résumé", lambda p: p["resume"]["sections"][0].update(contenu="$a"), "LATEX_DOLLARS_IMPAIRS", ERREUR),
    ("accolades déséquilibrées", lambda p: _q(p).update(explication="Car $\\frac{1}{2$."), "LATEX_ACCOLADES", ERREUR),
    ("explication vide", lambda p: _q(p).update(explication=" "), "EXPLICATION_VIDE", ERREUR),
    ("source absente", lambda p: _q(p).update(source=""), "SOURCE_ABSENTE", ERREUR),
    ("source sans numéro", lambda p: _q(p).update(source="voir cours"), "SOURCE_ILLISIBLE", ERREUR),
    ("script dans une option", lambda p: _q(p)["options"].__setitem__(0, "<script>alert(1)</script>"), "HTML_INTERDIT", ERREUR),
    ("onerror dans le résumé", lambda p: p["resume"]["sections"][0].update(contenu='<p onerror="x()">t</p>'), "HTML_INTERDIT", ERREUR),
    ("balise non autorisée", lambda p: _q(p).update(enonce="Voir <img src=x>ceci"), "BALISE_NON_AUTORISEE", ERREUR),
    ("bonne réponse bien plus longue",
     lambda p: _q(p)["options"].__setitem__(0, "une réponse beaucoup plus longue que toutes les autres réunies"),
     "OPTIONS_LONGUEUR_INEGALE", ATTENTION),
    ("bonne réponse toujours la plus longue",
     lambda p: [q["options"].__setitem__(q["reponses"][0], q["options"][q["reponses"][0]] + " (bis)") for q in p["questions"]],
     "BONNE_REPONSE_SOUVENT_LA_PLUS_LONGUE", ERREUR),
    ("bonne réponse toujours en premier", lambda p: [q.update(reponses=[0]) for q in p["questions"]],
     "POSITION_REPONSE_DESEQUILIBREE", ATTENTION),
    ("question en double", lambda p: p["questions"].insert(1, dict(_q(p))), "QUESTION_EN_DOUBLE", ATTENTION),
    ("niveau scolaire inconnu", lambda p: p.update(niveau_scolaire="Terminale"), "NIVEAU_SCOLAIRE_INCONNU", ERREUR),
    ("LaTeX lourd au collège", lambda p: (p.update(niveau_scolaire="4e"), _q(p).update(enonce="Que vaut $\\sum_i x_i$ ?")),
     "LATEX_LOURD_COLLEGE", ATTENTION),
    # --- correctifs de la relecture du 22/12 (HTML : liste blanche analysée, voir surete.py)
    ("attribut collé par une barre (énoncé)", lambda p: _q(p).update(enonce="<b/onmouseover=alert(1)>survol</b> ?"),
     "HTML_INTERDIT", ERREUR),
    ("attribut collé par une barre (titre)", lambda p: p.update(titre="<i/onmouseover=alert(1)>T</i>"), "HTML_INTERDIT", ERREUR),
    ("attribut collé (option)", lambda p: _q(p)["options"].__setitem__(0, "<span/onclick=alert(1)>a</span>"),
     "HTML_INTERDIT", ERREUR),
    ("attribut collé (nav)", lambda p: p["resume"]["sections"][0].update(nav="<b/onclick=alert(1)>N</b>"),
     "HTML_INTERDIT", ERREUR),
    ("image avec /onerror (résumé)", lambda p: p["resume"]["sections"][0].update(contenu='<img src="x"/onerror=alert(1)>'),
     "BALISE_NON_AUTORISEE", ERREUR),
    ("details/ontoggle (résumé)", lambda p: p["resume"]["sections"][0].update(contenu="<details/open/ontoggle=alert(1)>"),
     "BALISE_NON_AUTORISEE", ERREUR),
    ("lien javascript&colon; (résumé)",
     lambda p: p["resume"]["sections"][0].update(contenu='<a href="javascript&colon;alert(1)">clic</a>'),
     "HTML_INTERDIT", ERREUR),
    ("lien relatif hors du résumé (énoncé)", lambda p: _q(p).update(enonce='<a href="../c2.html">voir</a> ?'),
     "BALISE_NON_AUTORISEE", ERREUR),
    ("lien relatif dans le titre d'une section", lambda p: p["resume"]["sections"][0].update(titre='<a href="c2.html">C2</a>'),
     "BALISE_NON_AUTORISEE", ERREUR),
    ("lien avec class (résumé)", lambda p: p["resume"]["sections"][0].update(contenu='<a href="c2.html" class="x">C2</a>'),
     "HTML_INTERDIT", ERREUR),
    ("lien sans texte (résumé)", lambda p: p["resume"]["sections"][0].update(contenu='<p><a href="c2.html"> </a></p>'),
     "HTML_INTERDIT", ERREUR),
    # --- groupes (chapitres) et libellé de l'épreuve (1.5)
    ("groupe vide", lambda p: _q(p).update(groupe="  "), "GROUPE_VIDE", ERREUR),
    ("groupe trop long", lambda p: [q.update(groupe="G" * 41) for q in p["questions"]], "GROUPE_LONG", ERREUR),
    ("HTML dans un groupe", lambda p: [q.update(groupe="<b>Ch. 1</b>") for q in p["questions"]], "LIBELLE_HTML", ERREUR),
    ("questions sans groupe à côté de groupes", lambda p: _q(p).update(groupe="Chapitre 1"), "GROUPE_MANQUANT", ATTENTION),
    ("groupes presque identiques", lambda p: [q.update(groupe="Chapitre 1" if k % 2 else "chapitre  1")
                                               for k, q in enumerate(p["questions"])], "GROUPES_PROCHES", ATTENTION),
    ("groupe d'une seule question", lambda p: [q.update(groupe="Seul" if k == 0 else "Autre")
                                                for k, q in enumerate(p["questions"])], "GROUPE_UNE_QUESTION", ATTENTION),
    ("libellé d'épreuve trop long", lambda p: p["meta"].update(libelle_examen="E" * 41), "LIBELLE_EXAMEN_LONG", ERREUR),
    ("HTML dans le libellé d'épreuve", lambda p: p["meta"].update(libelle_examen="<i>Brevet</i>"), "LIBELLE_HTML", ERREUR),
    ("formule cachée dans un attribut",
     lambda p: _q(p).update(enonce='<span title="$" onmouseover="alert(1)" x="$">t</span> ?'), "HTML_INTERDIT", ERREUR),
    ("attribut style", lambda p: _q(p).update(enonce='<b style="color:red">x</b> ?'), "HTML_INTERDIT", ERREUR),
    ("script dans l'explication", lambda p: _q(p).update(explication="ok <script>alert(1)</script>"), "HTML_INTERDIT", ERREUR),
    ("commentaire non fermé (titre)", lambda p: p.update(titre="Titre <!-- x"), "COMMENTAIRE_HTML", ERREUR),
    ("commentaire non fermé (énoncé)", lambda p: _q(p).update(enonce="question <!-- cachée"), "COMMENTAIRE_HTML", ERREUR),
    ("commentaire non fermé (résumé)", lambda p: p["resume"]["sections"][0].update(contenu="<p>texte <!-- oubli</p>"),
     "COMMENTAIRE_HTML", ERREUR),
    ("commentaire fermé", lambda p: _q(p).update(explication="Car <!-- note --> oui."), "COMMENTAIRE_HTML", ERREUR),
    ("balise non fermée", lambda p: _q(p).update(enonce="<b>question non fermée ?"), "BALISE_NON_FERMEE", ERREUR),
    ("balise sans >", lambda p: _q(p).update(enonce="si a <b alors"), "BALISE_NON_FERMEE", ERREUR),
    ("fermeture d'une balise interdite", lambda p: _q(p).update(enonce="fin</font> ?"), "BALISE_NON_AUTORISEE", ERREUR),
    ("fermeture orpheline", lambda p: _q(p).update(enonce="fin</div> ?"), "BALISE_NON_FERMEE", ERREUR),
    ("HTML dans un nom de niveau", lambda p: p["niveaux"].__setitem__(0, "<img src=x onerror=alert(1)>"), "LIBELLE_HTML", ERREUR),
    ("HTML dans la matière", lambda p: p.update(matiere="<img src=x onerror=alert(1)>"), "LIBELLE_HTML", ERREUR),
    ("HTML dans niveau_etudes", lambda p: p.update(niveau_etudes="<svg onload=alert(1)>"), "LIBELLE_HTML", ERREUR),
    ("HTML dans la source", lambda p: _q(p).update(source="3 <b>"), "LIBELLE_HTML", ERREUR),
    ("réponse en texte partiel", lambda p: _q(p).update(reponses=["valeur numéro"]), "REPONSE_INTROUVABLE", ERREUR),
    ("réponse en texte, casse différente", lambda p: _q(p).update(reponses=["VALEUR NUMÉRO A0"]), "REPONSE_INTROUVABLE", ERREUR),
    ("indice ou texte ? (contradictoire)", lambda p: _q(p).update(options=["1", "2", "3", "4"], reponses=[3]),
     "REPONSE_AMBIGUE", ERREUR),
    ("indice ou texte ? (options numériques)", lambda p: _q(p).update(options=["$12$", "15", "2,5", "-3"], reponses=[1]),
     "REPONSE_INDICE_OU_TEXTE", ATTENTION),
    ("section citée inexistante", lambda p: (p.update(type_source="section"), [q.update(source="1") for q in p["questions"]],
                                             _q(p).update(source="9")), "SOURCE_HORS_DOCUMENT", ERREUR),
    ("noms de niveaux en double", lambda p: p["niveaux"].__setitem__(1, "limpide"), "NIVEAUX_EN_DOUBLE", ERREUR),
    ("titre invisible", lambda p: p.update(titre="\u200b "), "TITRE_VIDE", ERREUR),
    ("version vide", lambda p: p["meta"].update(version=" "), "META_VERSION", ATTENTION),
    ("LaTeX : \\left sans \\right", lambda p: _q(p).update(enonce="Que vaut $\\left( x$ ?"), "LATEX_LEFT_RIGHT", ERREUR),
    ("LaTeX : commande inconnue", lambda p: _q(p).update(enonce="Que vaut $\\fracc{1}{2}$ ?"), "LATEX_COMMANDE_INCONNUE", ERREUR),
    ("LaTeX : $$ et $ mélangés", lambda p: _q(p).update(enonce="A $$x$ et $y$$ B ?"), "LATEX_DOLLARS_IMBRIQUES", ERREUR),
    ("LaTeX : environnement inconnu", lambda p: _q(p).update(enonce="$\\begin{tabular}x\\end{tabular}$ ?"),
     "LATEX_ENVIRONNEMENT", ERREUR),
    ("LaTeX : \\begin non fermé", lambda p: _q(p).update(enonce="$\\begin{pmatrix}1$ ?"), "LATEX_ENVIRONNEMENT", ERREUR),
    ("LaTeX : \\href interdit", lambda p: _q(p).update(enonce="$\\href{javascript:alert(1)}{x}$ ?"), "LATEX_INTERDIT", ERREUR),
    ("référence au programme trop vague", lambda p: (p.update(type_source="programme"), _q(p).update(source="BO")),
     "SOURCE_ILLISIBLE", ERREUR),
    # --- relecture qualité des QCM du 22/12 : questions autonomes
    ("explication : « la dernière option »",
     lambda p: _q(p).update(explication="Car $x=2$ ; la dernière option applique la règle de $x^n$."),
     "OPTION_DESIGNEE_PAR_SA_PLACE", ERREUR),
    ("explication elliptique « la 3e est »", lambda p: _q(p).update(explication="La 3e est la binomiale."),
     "OPTION_DESIGNEE_PAR_SA_PLACE", ERREUR),
    ("énoncé : « l'option B »", lambda p: _q(p).update(enonce="Pourquoi l'option B est-elle fausse ?"),
     "OPTION_DESIGNEE_PAR_SA_PLACE", ERREUR),
    ("option : « aucune des réponses précédentes »",
     lambda p: _q(p)["options"].__setitem__(3, "aucune des réponses précédentes"), "OPTION_DESIGNEE_PAR_SA_PLACE", ERREUR),
    ("énoncé « Même graphe : » sans données", lambda p: _q(p).update(enonce="Même graphe : quel est son noyau ?"),
     "ENONCE_DEPENDANT", ATTENTION),
    ("énoncé « Même Exemple 1 : » sans données",
     lambda p: _q(p).update(enonce="Même Exemple 1 : plus court chemin de $s_2$ à $s_3$ ?"), "ENONCE_DEPENDANT", ATTENTION),
]

# Renvois de place : vrais positifs (dont les 22 cas de la relecture) et faux positifs à éviter (corpus réel).
PLACE_OUI = [
    ("La 1re option (déterminant $-1$) est une réflexion.", False),
    ("Le dernier choix n'est vrai que si $cov(X,Y)=0$.", False),
    ("La 2e option est la transposée.", False),
    ("la 3<sup>e</sup> option divise par $n-1$", False),
    ("La troisième réponse oublie le carré.", False),
    ("la première proposition est fausse", False),
    ("Les réponses A et C sont fausses.", False),
    ("l'option (D) confond moyenne et médiane", False),
    ("l'option 2 oublie le signe", False),
    ("la réponse n° 3 est la bonne", False),
    ("la bonne réponse est la 2e.", False),
    ("l'option du milieu est un piège", False),
    ("La dernière bonne réponse vient du cours.", False),
    ("La 3e est la binomiale (avec remise).", True),
    ("La 3e formule dit seulement que le cube est défini ; la dernière oublie l'unicité.", True),
    ("La deuxième formule définit un élément maximal ; la dernière un minimum.", True),
    ("Les 1re et dernière sont des symétries.", True),
    ("Les deux suivantes ont des colonnes de somme 1.", True),
    ("Seule la première n'a que des productions $X\\to aY$.", True),
    ("Les deux dernières : moyenne d'ordre $p$, presque sûre.", True),
]
PLACE_NON = [
    "Dans la première ligne de la matrice, on lit $a_{11}$.",
    "$f(e_1)$ est la 1re colonne, $f(e_2)$ la 2e.",
    "Le premier terme vaut $u_0=3$ ; le 3e terme vaut 12.",
    "Le premier reste est le chiffre des unités ; le dernier reste non nul est $18$.",
    "Avec $P$ faux et $R$ vrai : la 1re vaut V, la 2e vaut F.",
    "4 valeurs : la médiane est entre la 2e et la 3e, (5 + 7) ÷ 2 = 6.",
    "Parmi les propositions suivantes, laquelle est vraie ?",
    "Quelle affirmation suivante est exacte ?",
    "D'après la Proposition 3 du cours, $f$ est continue.",
    "30 % des élèves sont en 1re et suivent la spécialité.",
    "l'indice muet $k$ est en 2e position pour $A$ et en 1re pour $B$.",
    "On retire le premier de la file et on ajoute ses enfants.",
    "Pour la 1re lettre, 26 choix ; le premier choix de boule est libre.",
    "La réponse à la question dépend du second membre.",
    "Le risque de première espèce vaut $\\alpha$ ; le premier quartile est 4.",
    "La réponse a été vue en cours ; la proposition $A$ est fausse, l'option d'achat aussi.",
]


@pytest.mark.parametrize("texte,explication", PLACE_OUI, ids=[t for t, _ in PLACE_OUI])
def test_renvoi_de_place_detecte(texte, explication):
    assert renvois_de_place(texte, explication=explication), texte


@pytest.mark.parametrize("texte", PLACE_NON)
def test_renvoi_de_place_sans_faux_positif(texte):
    assert renvois_de_place(texte, explication=True) == [], renvois_de_place(texte, explication=True)


def test_ellipse_ignoree_hors_explication():
    """« la 3e est … » dans un énoncé désigne en général un objet de l'énoncé, pas une option."""
    assert renvois_de_place("La 3e est-elle vraie ?") == []


DEPENDANT_OUI = [
    "Même Exemple 1 : quelle est la somme des degrés des sommets ?",
    "Ce même exemple a-t-il des circuits ?",
    "Même $A$. Quelles sont ses valeurs propres ?",
    "Même $\\mathcal B_2$. Quelle est $P=\\mathrm{pass}(\\mathcal B_{\\text{can}},\\mathcal B_2)$ ?",
    "Même graphe à 6 sommets : quel est son noyau ?",
    "Même graphe : quand on sélectionne $C$ (marque 12), la marque de $D$ (14) change-t-elle ?",
    "Avec le même automate GNF, pourquoi $abbb$ est-il refusé ?",
    "Reprendre l'exemple du cours : quel est le rang ?",
    "Même question avec $n=5$.",
    "D'après la question précédente, que vaut $u_3$ ?",
]
DEPENDANT_NON = [
    "Même graphe $G$ (arêtes $ab$, $ac$, $bc$, $bd$, $cd$, $de$). Quelles affirmations sont vraies ?",
    "Même série $2,4,4,5,7,8$. Que valent la variance et l'écart-type ?",
    "Même série : $Cov=1{,}2$, $\\sigma_x^2=2$. Que vaut $r$ ?",
    "Suite de l'exemple : avec $L_2=(0\\ 7\\ 7\\ 1)$ et $L_3=(0\\ -5\\ -4\\ -3)$, quelle opération annule le $-5$ ?",
    "Même tableau que plus haut :<table><tr><td>60</td><td>40</td></tr></table> Probabilité de $F$ ?",
    "Mêmes classes $[0;10[$, $[10;20[$, fréquences $0{,}2$ ; $0{,}4$. Que vaut la moyenne ?",
    "Quelle est la même valeur pour $f(2)$ et $f(3)$ ?",
    "Mémoriser : que vaut $2^{10}$ ?",
]


@pytest.mark.parametrize("enonce", DEPENDANT_OUI)
def test_enonce_dependant_detecte(enonce):
    assert enonce_dependant(enonce), enonce


@pytest.mark.parametrize("enonce", DEPENDANT_NON)
def test_enonce_avec_donnees_accepte(enonce):
    assert enonce_dependant(enonce) is None, enonce


def test_enonce_dependant_bloque_en_strict(pack_valide):
    _q(pack_valide).update(enonce="Même matrice : quels sont $N_1$ et $N_2$ ?")
    r = valider(pack_valide)
    assert r.codes() == {"ENONCE_DEPENDANT"} and not r.bloquant() and r.bloquant(strict=True), r.texte()


@pytest.mark.parametrize("description,mutation,code,gravite", CAS, ids=[c[0] for c in CAS])
def test_controle_declenche(pack_valide, description, mutation, code, gravite):
    mutation(pack_valide)
    r = valider(pack_valide)
    trouves = [p for p in r.problemes if p.code == code]
    assert trouves, f"{code} attendu pour « {description} ». Rapport :\n{r.texte()}"
    assert all(p.gravite == gravite for p in trouves)
    # une erreur bloque toujours ; un avertissement seul ne bloque pas (sauf --strict)
    assert r.bloquant() is (gravite == ERREUR), r.texte()


def test_source_hors_document(pack_valide):
    r = valider(pack_valide, Options(nb_pages=3))
    assert "SOURCE_HORS_DOCUMENT" in r.codes()
    assert not valider(pack_valide, Options(nb_pages=20)).problemes


def test_reponses_en_texte_acceptees(pack_valide):
    q = pack_valide["questions"][0]
    q["reponses"] = [q["options"][q["reponses"][0]]]
    assert valider(pack_valide).problemes == []


def test_source_programme_sans_numero_acceptee(pack_valide):
    pack_valide["type_source"] = "programme"
    pack_valide["niveau_scolaire"] = "1re"
    for q in pack_valide["questions"]:
        q["source"] = "BO 2019, 1re spécialité, Second degré"
    assert valider(pack_valide).problemes == []


@pytest.mark.parametrize("niveau", ["6e", "5e", "4e", "3e", "2nde", "1re", "Tle", "L1", "L2", "L3", "M1", "M2"])
def test_tous_les_niveaux_scolaires(pack_valide, niveau):
    pack_valide["niveau_scolaire"] = niveau
    assert valider(pack_valide).problemes == []


def test_latex_lourd_tolere_au_lycee(pack_valide):
    pack_valide["niveau_scolaire"] = "Tle"
    pack_valide["questions"][0]["enonce"] = "Que vaut $\\lim_{n\\to\\infty} u_n$ ?"
    assert valider(pack_valide).problemes == []


def test_dollar_echappe_ignore(pack_valide):
    pack_valide["questions"][0]["enonce"] = "Un livre coûte 5 \\$ : combien pour $n$ livres ?"
    assert valider(pack_valide).problemes == []


def test_structure_fausse_arrete_les_controles():
    r = valider({"format": "partiel-pret/pack@1"})
    assert r.erreurs and {p.code for p in r.problemes} == {"STRUCTURE"}


def test_strict_bloque_les_avertissements(pack_valide):
    pack_valide["meta"]["date"] = "demain"
    r = valider(pack_valide)
    assert not r.bloquant() and r.bloquant(strict=True)


def test_rapport_en_francais(pack_valide):
    pack_valide["questions"][0]["reponses"] = [9]
    texte = valider(pack_valide).texte()
    assert "BLOQUÉ" in texte and "question 1" in texte and "hors limites" in texte


def test_section_citee_dans_les_bornes(pack_valide):
    """type_source « section » : les numéros sont comparés au nombre de sections, pas aux pages du PDF."""
    pack_valide["type_source"] = "section"
    for q in pack_valide["questions"]:
        q["source"] = "1, 2"
    assert valider(pack_valide, Options(nb_pages=1)).problemes == []
    pack_valide["questions"][0]["source"] = "3"
    assert "SOURCE_HORS_DOCUMENT" in valider(pack_valide, Options(nb_pages=50)).codes()


def test_reponse_texte_sur_options_numeriques_acceptee(pack_valide):
    q = pack_valide["questions"][0]
    q.update(options=["1", "2", "3", "4"], reponses=["3"])
    assert valider(pack_valide).problemes == []


def test_latex_courant_accepte(pack_valide):
    pack_valide["questions"][0]["explication"] = (
        "$\\left\\lbrace x \\in \\mathbb{R} \\mid x^2 \\leqslant 1 \\right\\rbrace$, "
        "$$\\begin{pmatrix}1 & 0\\\\ 0 & 1\\end{pmatrix}$$, $\\operatorname{Var}(X)=\\sigma^2$, $a<b$, "
        "$\\newcommand{\\R}{\\mathbb{R}}\\R$, $\\text{donc } \\overline{x}$")
    assert valider(pack_valide).problemes == [], valider(pack_valide).texte()


node = pytest.mark.skipif(not latex.node_disponible(), reason="node absent")


@node
def test_katex_reel_avec_strict(pack_valide):
    """Syntaxe plausible mais refusée par KaTeX : vue seulement par le rendu réel (option --strict)."""
    pack_valide["questions"][0]["enonce"] = "Que vaut $x^2^3$ ?"
    assert valider(pack_valide).problemes == []
    r = valider(pack_valide, Options(katex_node=True))
    assert "LATEX_KATEX" in r.codes() and r.bloquant(), r.texte()
    pack_valide["questions"][0]["enonce"] = "Que vaut $x^{2^3}$ ?"
    assert valider(pack_valide, Options(katex_node=True)).problemes == []


def test_katex_sans_node(pack_valide, monkeypatch):
    monkeypatch.setattr(latex.shutil, "which", lambda _: None)
    r = valider(pack_valide, Options(katex_node=True))
    assert r.codes() == {"LATEX_NON_VERIFIE"} and r.bloquant(strict=True) and not r.bloquant()


def test_commandes_katex_lues_dans_le_kaTeX_embarque():
    c = latex.commandes_katex()
    assert len(c) > 800 and {"frac", "mathbb", "operatorname", "left", "right", "text"} <= c
    assert "fracc" not in c and "ce" not in c  # \ce (mhchem) n'est pas dans KaTeX de base


# ---------- Doublons : même formule écrite autrement ----------

@pytest.mark.parametrize("a, b", [
    ("$x^2$", "$x^{2}$"), ("$\\frac12$", "$\\frac{1}{2}$"), ("$\\dfrac{1}{2}$", "$\\frac 1 2$"),
    ("$\\left( a+b \\right)$", "$(a+b)$"), ("$a + b$", "$a+b$"), ("$a\\,b$", "$ab$"), ("$\\leq 3$", "$\\le3$"),
    ("$\\sqrt{x}$", "$\\sqrt x$"), ("$2$", "2"), ("$\\left\\{ x \\right\\}$", "$\\{x\\}$"),
    ("$\\Big( x \\Big)$", "$(x)$"), ("$x_{1}$ et <b>$y$</b>", "$x_1$ et $y$"), ("$\\displaystyle\\sum_{i}x_i$", "$\\sum_i x_i$"),
])
def test_normaliser_memes_formules(a, b):
    from partiel_pret.texte import normaliser
    assert normaliser(a) == normaliser(b)


@pytest.mark.parametrize("a, b", [
    ("$X$", "$x$"), ("$\\Delta$", "$\\delta$"), ("$x^{23}$", "$x^23$"), ("$\\frac{12}{5}$", "$\\frac125$"),
    ("$x_1$", "$x^1$"), ("$\\{x\\}$", "$x$"), ("$a-b$", "$b-a$"), ("$\\sqrt{xy}$", "$\\sqrt xy$"),
])
def test_normaliser_formules_differentes(a, b):
    from partiel_pret.texte import normaliser
    assert normaliser(a) != normaliser(b)


# ---------- Renvoi à un exemple du cours sans ses données (relecture n°2 : 11 des 12 défauts importants) ----------

RENVOI_OUI = [
    "Que renvoient les fonctions A, B, D de l'exemple 12 ?",
    "Combien de phrases engendre la grammaire du français du cours ?",
    "Quelle est la matrice d'adjacence de l'Exemple 1 ?",
    "Que vaut $A^2$ pour l'Exemple 1 ?",
    "L'Exemple 1 a-t-il des circuits ?",
    "Quel AFD obtient-on en déterminisant l'AFN du cours (états 0 et 1) ?",
    "Dans l'exercice 3 du TD, que vaut la limite ?",
    "Pour l'automate du cours, quel est le langage $N(M)$ accepté par pile vide ?",
    "Combien de mouvements faut-il pour accepter $01c10$ par pile vide avec l'automate du cours ?",
    "Avec la grammaire vue en cours, quel mot est engendré ?",
    "Dans le tableau donné plus haut, quelle est la médiane ?",
    "Cet exemple est-il un groupe ?",
    "Quel est le noyau du graphe de la diapo 18 ?",
]
RENVOI_NON = [
    "Par exemple, que vaut $2+3$ ?",
    "Quelle est la formule de la somme des carrés (exemple 9) ?",
    "À chaque étape de la dichotomie pour $\\sqrt a$ (TD1, exercice 4), que fait-on ?",
    "Laquelle de ces grammaires est rationnelle au sens du cours ?",
    "Fonction de coût Ridge du cours :",
    "Combien d'états a l'automate déterministe du cours qui reconnaît $\\{HELLO\\}$, puits compris ?",
    "Avec l'automate $\\omega c\\omega^R$ du cours, quels mots sont acceptés par pile vide ?",
    "Quelle expression décrit le langage de l'exemple « exactement trois $a$ » sur $\\{a,b,c\\}$ ?",
    "Exemple 1 du cours (arêtes $s_1s_2$, $s_1s_3$, $s_2s_3$, $s_2s_4$) : quelle est la somme des degrés ?",
    "Exemple du cours : arcs $1\\to4,1\\to6,2\\to5,3\\to2$. Quel est le niveau $N_1$ ?",
    "Dans l'exemple 6 ($u_{n+1}=1+\\frac2{1+u_n}$), pourquoi l'ordre s'inverse-t-il ?",
    "Histogramme : classe A d'amplitude 5 et de fréquence $0{,}2$. Quel rectangle est le plus haut ?",
    "Dans l'exemple du cours, $(A^2)_{11}=5$. Qu'est-ce que cela signifie ?",
    "Parmi ces exemples, lesquels sont des groupes ?",
    "Le tableau ci-dessus <table><tr><td>2</td><td>3</td></tr></table> : quelle est la somme ?",
]


@pytest.mark.parametrize("enonce", RENVOI_OUI)
def test_renvoi_au_cours_detecte(enonce):
    assert renvoi_au_cours(enonce), enonce


@pytest.mark.parametrize("enonce", RENVOI_NON)
def test_renvoi_au_cours_sans_faux_positif(enonce):
    assert renvoi_au_cours(enonce) is None, renvoi_au_cours(enonce)


def test_renvoi_au_cours_bloque_en_strict(pack_valide):
    _q(pack_valide).update(enonce="Quelle est la matrice d'adjacence de l'Exemple 1 ?")
    r = valider(pack_valide)
    assert r.codes() == {"ENONCE_DEPENDANT"} and not r.bloquant() and r.bloquant(strict=True), r.texte()
    assert "« l'Exemple 1 »" in r.texte()
