"""1.5 : groupes de questions (ex. chapitres), nom de l'épreuve selon le public, liens relatifs dans le résumé.

Le tirage (PP.tirer, PP.quotas) est exécuté par node, comme dans test_fonctions.py ; la page est vérifiée dans
Chromium par outils/verifier_page.mjs (score par thème et par niveau, onglet renommé).
"""

import json
import re

import pytest

from partiel_pret import pack as P
from partiel_pret.generer import cle_stockage, donnees_qcm, generer_html
from partiel_pret.surete import analyser, lien_permis, nettoyer
from partiel_pret.valider import valider

from test_fonctions import ALEA, GABARIT, js


def donnees(page: str) -> dict:
    return json.loads(re.search(r"const D=(\{.*?\});\n", page, re.S).group(1))


def _avec_groupes(pack, noms=("Chapitre 1", "Chapitre 2")):
    for k, q in enumerate(pack["questions"]):
        q["groupe"] = noms[k % len(noms)]
    return pack


# ---------------------------------------------------------------- groupes : données et validation

def test_sans_groupe_rien_ne_change(pack_valide):
    """Pas de « groupe » : ni D.gr ni q.g, même clé de stockage, aucun problème signalé."""
    d = donnees(generer_html(pack_valide))
    assert "gr" not in d and all("g" not in q for q in d["qs"])
    assert d["key"] == cle_stockage(pack_valide)
    assert valider(pack_valide).problemes == []


def test_groupes_dans_les_donnees(pack_valide):
    """Ordre des groupes = ordre d'apparition dans le pack (pas l'ordre après tri par niveau)."""
    for q in pack_valide["questions"]:
        q["groupe"] = "Suites" if q["source"] in ("1", "2") else "Limites"
    pack_valide["questions"][0]["groupe"] = "  Suites  "  # espaces réduits
    d = donnees(generer_html(pack_valide))
    assert d["gr"] == ["Suites", "Limites"]
    attendu = [0 if q["source"] in ("1", "2") else 1 for q in P.normaliser(pack_valide)["questions"]]
    assert [q["g"] for q in d["qs"]] == attendu
    r = valider(pack_valide)
    assert not r.erreurs and r.stats["par_groupe"] == {"Suites": 8, "Limites": 12}
    assert "Groupes : Suites : 8, Limites : 12." in r.texte()


def test_groupe_ne_change_pas_la_cle(pack_valide, copie):
    """Ranger les questions en chapitres ne remet pas la progression (localStorage) à zéro."""
    avant = cle_stockage(pack_valide)
    assert cle_stockage(_avec_groupes(copie(pack_valide))) == avant


def test_groupe_manquant_devient_autres_questions(pack_valide):
    pack_valide["questions"][3]["groupe"] = "Chapitre 1"
    d = donnees_qcm(P.normaliser(pack_valide), P.groupes(pack_valide))
    assert d["gr"] == ["Chapitre 1", P.GROUPE_SANS]
    assert sum(q["g"] == 0 for q in d["qs"]) == 1


def test_groupe_echappe(pack_valide):
    _avec_groupes(pack_valide, ("Maths & co", 'Ch. "2"'))
    page = generer_html(pack_valide)
    assert donnees(page)["gr"] == ["Maths &amp; co", "Ch. &quot;2&quot;"]
    assert valider(pack_valide).erreurs == []


def test_groupe_dans_le_schema_et_la_liste_des_textes(pack_valide):
    _avec_groupes(pack_valide)
    assert ("question 1", "groupe", "Chapitre 1", P.LIBELLE) in set(P.champs_affiches(pack_valide))


# ---------------------------------------------------------------- tirage (node)

# Ancien PP.tirer (moteur 1.4), recopié tel quel : sans groupe, le nouveau doit rendre exactement le même tirage.
ANCIEN = ("const tirer14=(niveaux,n,alea=Math.random)=>{const par=new Map();niveaux.forEach((l,i)=>{if(!par.has(l))"
          "par.set(l,[]);par.get(l).push(i)});const files=[...par.keys()].sort((a,b)=>a-b).map(l=>PP.melanger(par.get(l),"
          "alea));const out=[];const m=Math.min(Math.max(0,Math.floor(n)||0),niveaux.length);while(out.length<m)for(const f"
          " of files)if(f.length&&out.length<m)out.push(f.pop());return PP.melanger(out,alea)};")


def test_tirer_sans_groupe_identique_a_la_version_1_4():
    r = js(ANCIEN + "const graine=s=>{let g=s;return()=>(g=(g*16807)%2147483647)/2147483647};"
           "const niv=[...Array(13).fill(0),...Array(30).fill(1),...Array(7).fill(2),...Array(21).fill(3)];let pareil=0,n=0;"
           "for(let s=1;s<300;s++)for(const k of [1,5,10,20,40,80]){n++;"
           "pareil+=JSON.stringify(PP.tirer(niv,k,graine(s)))===JSON.stringify(tirer14(niv,k,graine(s)))"
           "&&JSON.stringify(PP.tirer(niv,k,graine(s),undefined))===JSON.stringify(tirer14(niv,k,graine(s)))}return [pareil,n]")
    assert r[0] == r[1]


def test_quotas_au_plus_juste():
    r = js(ALEA + "const cas=[[[44,52,41,43,36,47,43],20],[[44,52,41,43,36,47,43],40],[[44,52,41,43,36,47,43],5],"
           "[[1,1,98],3],[[1,1,98],10],[[3,3,3],100],[[10,10,10],10],[[5],3],[[2,9],0]];"
           "return cas.map(([t,m])=>[t,m,PP.quotas(t,m,alea)])")
    for t, m, q in r:
        mm = min(m, sum(t))
        assert sum(q) == mm and all(0 <= x <= s for x, s in zip(q, t)), (t, m, q)
        if mm >= len(t):
            assert min(q) >= 1, (t, m, q)  # chaque groupe représenté
        else:
            assert sorted(q) == [0] * (len(t) - mm) + [1] * mm
        ideal = [mm * s / sum(t) for s in t]
        if mm >= len(t) and min(ideal) >= 1:  # plus forts restes : jamais plus d'une question d'écart
            assert all(abs(x - e) < 1 for x, e in zip(q, ideal)), (t, m, q, ideal)
    assert r[3][2] == [1, 1, 1] and r[4][2] == [1, 1, 8] and r[5][2] == [3, 3, 3]


def test_tirer_avec_groupes_sans_doublon():
    r = js(ALEA + "const niv=[],gr=[];for(let g=0;g<5;g++)for(let k=0;k<12;k++){niv.push(k%4);gr.push(g)}"
           "return [3,5,10,20,60,99].map(n=>{const t=PP.tirer(niv,n,alea,gr);return [t.length,new Set(t).size,"
           "[0,1,2,3,4].map(g=>t.filter(i=>gr[i]===g).length)]})")
    for (longueur, uniques, par_groupe), n in zip(r, (3, 5, 10, 20, 60, 60)):
        assert longueur == uniques == n
        if n >= 5:
            assert min(par_groupe) >= 1 and max(par_groupe) - min(par_groupe) <= 1, par_groupe


SIMULATION = """
// Pack de 306 questions en 7 chapitres (tailles d'un vrai semestre), 4 niveaux de difficulté répartis inégalement.
const T=[44,52,41,43,36,47,43],niv=[],gr=[];
T.forEach((t,g)=>{for(let k=0;k<t;k++){gr.push(g);niv.push(k<t*0.3?0:k<t*0.55?1:k<t*0.75?2:3)}});
const G=T.length,TOT=niv.length,R=20000,res={};
for(const N of [5,10,20,40]){
  let absAvant=0,absApres=0,ecartQuota=0,ecartNivGroupe=0,niveauxManquants=0,doublons=0;const vu=T.map(()=>0);
  for(let r=0;r<R;r++){
    const a=PP.tirer(niv,N,alea),b=PP.tirer(niv,N,alea,gr);
    const ga=new Set(a.map(i=>gr[i])),gb=new Set(b.map(i=>gr[i]));
    if(ga.size<Math.min(G,N))absAvant++;if(gb.size<Math.min(G,N))absApres++;
    if(new Set(b).size!==b.length||b.length!==N)doublons++;
    if(new Set(b.map(i=>niv[i])).size<Math.min(4,N))niveauxManquants++;
    for(let g=0;g<G;g++){const ids=b.filter(i=>gr[i]===g);vu[g]+=ids.length;
      if(N>=G)ecartQuota=Math.max(ecartQuota,Math.abs(ids.length-N*T[g]/TOT));
      const c=[0,1,2,3].map(l=>ids.filter(i=>niv[i]===l).length);ecartNivGroupe=Math.max(ecartNivGroupe,Math.max(...c)-Math.min(...c))}
  }
  res[N]={absAvant:absAvant/R,absApres:absApres/R,ecartQuota,ecartNivGroupe,niveauxManquants:niveauxManquants/R,doublons,
          partMin:Math.min(...vu.map((v,g)=>v/R/N/(T[g]/TOT)))};
}
return res;
"""


def test_simulation_20000_tirages_couverture_des_groupes():
    """20 000 partiels blancs par taille : avec les groupes, aucun chapitre ne manque (N ≥ 7), chaque chapitre a sa
    part à moins d'une question près, et les niveaux restent équilibrés dans chaque chapitre. Sans groupe
    (tirage par niveau seulement, moteur 1.4), des chapitres manquent souvent."""
    r = js(ALEA + SIMULATION)
    for n in ("10", "20", "40"):
        x = r[n]
        assert x["absApres"] == 0, (n, x)           # chaque chapitre représenté, à chaque tirage
        assert x["ecartQuota"] < 1, (n, x)          # part proportionnelle, au plus juste
        assert x["ecartNivGroupe"] <= 1, (n, x)     # dans un chapitre : niveaux à tour de rôle
        assert x["niveauxManquants"] == 0 and x["doublons"] == 0, (n, x)
        assert x["absAvant"] > 0.01, (n, x)         # l'ancien tirage laissait des chapitres de côté
    assert r["10"]["absAvant"] > 0.5 and r["20"]["absAvant"] > 0.1
    # N < nombre de chapitres : N chapitres différents tirés au hasard (chacun reçoit ≥ 80 % de sa part proportionnelle).
    assert r["5"]["doublons"] == 0 and r["5"]["absApres"] == 0 and r["5"]["partMin"] > 0.8
    print("\nSimulation 20 000 tirages :", json.dumps(r, indent=1))


# ---------------------------------------------------------------- page : résultat, libellés

def test_page_score_par_theme_et_par_niveau():
    assert "Par thème" in GABARIT and "Par niveau" in GABARIT
    assert "GR?Q.map(q=>q.g):undefined" in GABARIT  # sans groupe : appel identique à 1.4


@pytest.mark.parametrize("niveau,nom", [("6e", "Entraînement chronométré"), ("3e", "Entraînement chronométré"),
                                        ("2nde", "Entraînement chronométré"), ("Tle", "Entraînement chronométré"),
                                        ("L1", "Partiel blanc"), ("M2", "Partiel blanc"), (None, "Partiel blanc")])
def test_nom_de_l_epreuve_selon_le_public(pack_valide, niveau, nom):
    if niveau:
        pack_valide["niveau_scolaire"] = niveau
    page = generer_html(pack_valide)
    assert f'<a href="#examen" id="nav-examen">{nom}</a>' in page
    assert donnees(page)["ex"]["nom"] == nom
    assert f"(QCM et {nom[0].lower() + nom[1:]})" in page


def test_libelle_examen_force_et_echappe(pack_valide):
    pack_valide["niveau_scolaire"] = "3e"
    pack_valide["meta"]["libelle_examen"] = "Brevet  blanc & co"
    page = generer_html(pack_valide)
    assert '<a href="#examen" id="nav-examen">Brevet blanc &amp; co</a>' in page
    ex = donnees(page)["ex"]
    assert ex["nom"] == "Brevet blanc &amp; co" and ex["resultat"] == "Résultat : Brevet blanc &amp; co"
    assert js(f"return PP.brut({json.dumps(ex['nom'])})") == "Brevet blanc & co"
    assert js("return PP.brut('&amp;lt; &lt;b&gt; &quot;x&quot; &#x27;')") == "&lt; <b> \"x\" '"


# ---------------------------------------------------------------- liens relatifs du résumé

@pytest.mark.parametrize("href", ["../chapitre-2/chapitre-2.html", "page.html", "page.html#r-3", "#r-2", "#examen",
                                  "./a_b-c.HTML", ".."])
def test_lien_relatif_accepte(href):
    assert lien_permis(href)
    a = analyser(f'<p>Voir <a href="{href}">la suite</a>.</p>', liens=True)
    assert a.problemes == [] and f'<a href="{href}">la suite</a>' in a.html


ATTAQUES_LIEN = [
    "javascript:alert(1)", "JavaScript:alert(1)", "JAVASCRIPT:alert(1)", " javascript:alert(1)", "javascript :alert(1)",
    "java&#09;script:alert(1)", "java&#x0A;script:alert(1)", "&#106;avascript:alert(1)", "&#x6A;avascript:alert(1)",
    "javascript&colon;alert(1)", "javascript&#58;alert(1)", "data:text/html,<script>alert(1)</script>",
    "DATA:text/html;base64,PHNjcmlwdD4=", "vbscript:msgbox(1)", "//evil.example/x", "..//evil.example",
    "/\\evil.example", "\\\\evil.example", "/etc/passwd", "https://evil.example", "http&#58;//evil.example",
    "page.html?x=1", "page.html x", "page.html\t", "page%2Ehtml", "", "a" * 301, "&#47;&#47;evil.example",
]


@pytest.mark.parametrize("href", ATTAQUES_LIEN)
def test_lien_dangereux_refuse(href):
    for guillemets in ('"{}"', "'{}'", "{}"):
        if not guillemets.startswith(("'", '"')) and (not href or any(c.isspace() for c in href)):
            continue
        a = analyser(f"<a href={guillemets.format(href)}>clic</a>", liens=True)
        assert "href" not in a.html, (href, a.html)
        assert a.problemes, href


def test_lien_seulement_dans_le_contenu_du_resume(pack_valide):
    lien = '<a href="../ok.html" onclick="x()">clic</a>'
    pack_valide["resume"]["sections"][0]["contenu"] = f"<p>{lien}</p>"
    pack_valide["resume"]["sections"][1]["contenu"] = lien  # Markdown : échappé, jamais un lien
    pack_valide["questions"][0]["enonce"] = f"{lien} ?"
    pack_valide["questions"][0]["explication"] = lien
    pack_valide["titre"] = lien
    page = generer_html(pack_valide, forcer=True)
    assert page.count('<a href="../ok.html"') == 1 and '<a href="../ok.html">clic</a>' in page
    assert "<a href=\"../ok.html\" onclick" not in page  # Markdown : texte échappé (&lt;a …), jamais une balise
    d = donnees(page)
    assert "<a" not in json.dumps(d, ensure_ascii=False).replace("\\u003c", "<").replace("&lt;a", "")
    assert nettoyer(lien) == "clic" and "href" not in nettoyer(lien)


def test_lien_du_resume_valide_et_genere(pack_valide):
    pack_valide["resume"]["sections"][0]["contenu"] = (
        '<p>Suite : <a href="../suites/suites.html">chapitre Suites</a>, ou <a href="#r-2">la partie 2</a> '
        'avec $a<b$.</p>')
    assert valider(pack_valide).problemes == []
    page = generer_html(pack_valide)
    assert '<a href="../suites/suites.html">chapitre Suites</a>' in page and '<a href="#r-2">la partie 2</a>' in page
    # CSP inchangée : aucun script en plus, liens soulignés (pas seulement la couleur, WCAG 1.4.1)
    assert page.count("<script") == len(re.findall(r"'sha256-", page.split("<body")[0]))
    assert "#resume section a[href]{color:var(--slate);font-weight:600;text-decoration:underline" in page
