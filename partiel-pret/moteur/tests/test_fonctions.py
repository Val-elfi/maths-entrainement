"""Fonctions de la page : partiel blanc (chrono), version imprimable, accessibilité.

Les fonctions JavaScript « pures » du gabarit (bloc /*pur:debut*/ … /*pur:fin*/ : tirage, note,
durées, historique, stockage) sont exécutées par node ; le reste du comportement (DOM, horloge
accélérée, impression) est vérifié dans Chromium par outils/verifier_page.mjs.
"""

import json
import re
import shutil
import subprocess
from html.parser import HTMLParser
from importlib import resources

import pytest

from partiel_pret.generer import LETTRES, donnees_qcm, generer_html, html_impression
from partiel_pret import pack as P

GABARIT = resources.files("partiel_pret").joinpath("gabarit/page.html").read_text(encoding="utf-8")
NODE = shutil.which("node")


def _bloc_pur() -> str:
    m = re.search(r"/\*pur:debut\*/(.*?)/\*pur:fin\*/", GABARIT, re.S)
    assert m, "bloc /*pur:debut*/ … /*pur:fin*/ introuvable dans le gabarit"
    return m.group(1)


def js(expression: str):
    """Évalue une expression JS après le bloc pur du gabarit ; renvoie sa valeur JSON."""
    if not NODE:
        pytest.skip("node absent")
    code = _bloc_pur() + f"\nconst __r=(()=>{{{expression}}})();process.stdout.write(JSON.stringify(__r===undefined?null:__r));"
    sortie = subprocess.run([NODE, "-e", code], capture_output=True, text=True, timeout=30)
    assert sortie.returncode == 0, sortie.stderr
    return json.loads(sortie.stdout)


# Générateur pseudo-aléatoire déterministe pour les tirages
ALEA = "let g=7;const alea=()=>(g=(g*16807)%2147483647)/2147483647;"
STO = ("const sto=()=>{const m=new Map();return{getItem:k=>m.has(k)?m.get(k):null,"
       "setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k),m}};"
       "const plein={getItem:()=>{throw new Error('bloqué')},setItem:()=>{throw new Error('quota')},"
       "removeItem:()=>{throw new Error('bloqué')}};")


# ---------- Partiel blanc : fonctions pures (node) ----------

def test_tirer_n_questions_sans_doublon_tous_niveaux():
    r = js(ALEA + "const niv=[...Array(30).fill(0),...Array(30).fill(1),...Array(30).fill(2),...Array(30).fill(3)];"
           "return [10,20,40].map(n=>{const t=PP.tirer(niv,n,alea);return [t.length,new Set(t).size,"
           "[0,1,2,3].map(l=>t.filter(i=>niv[i]===l).length)]})")
    for (longueur, uniques, par_niveau), n in zip(r, (10, 20, 40)):
        assert longueur == uniques == n
        assert max(par_niveau) - min(par_niveau) <= 1, par_niveau  # réparti sur tous les niveaux


def test_tirer_niveau_court_et_n_trop_grand():
    r = js(ALEA + "const niv=[0,0,0,0,0,0,0,0,1,2];const a=PP.tirer(niv,6,alea);const b=PP.tirer(niv,40,alea);"
           "return [a.map(i=>niv[i]),b.length,new Set(b).size,PP.tirer(niv,0,alea).length,PP.tirer([],10,alea).length]")
    niveaux_a, nb, uniques, zero, vide = r
    assert 1 in niveaux_a and 2 in niveaux_a and len(niveaux_a) == 6
    assert nb == uniques == 10 and zero == 0 and vide == 0


def test_tirer_melange():
    """L'ordre n'est pas « par niveau » : les questions sont mélangées."""
    r = js(ALEA + "const niv=[...Array(20).fill(0),...Array(20).fill(1)];const t=PP.tirer(niv,20,alea);"
           "return t.map(i=>niv[i])")
    assert r != sorted(r)


def test_noter_sur_20():
    r = js("const b=[[0],[1],[0,2],[3]];return ["
           "PP.noter(b,{0:[0],1:[1],2:[2,0],3:[3]}),"     # tout juste, ordre des cochées indifférent
           "PP.noter(b,{0:[0],1:[2],2:[0],3:[]}),"        # faux, multi incomplet, vide
           "PP.noter(b,{}),PP.noter([],{}),"
           "PP.noter([[0],[0],[0]],{0:[0]})]")
    assert r[0] == {"ok": 4, "n": 4, "note": 20, "err": []}
    assert r[1] == {"ok": 1, "n": 4, "note": 5, "err": [1, 2, 3]}
    assert r[2]["note"] == 0 and r[2]["err"] == [0, 1, 2, 3]
    assert r[3]["note"] == 0
    assert r[4]["note"] == 6.7  # 1/3 → 6,7 / 20


def test_formats_note_horloge_duree():
    r = js("return [PP.fmtNote(13.5),PP.fmtNote(20),PP.horloge(1200000),PP.horloge(59001),PP.horloge(-5),"
           "PP.horloge(NaN),PP.duree(605000),PP.duree(45000),PP.duree(-1),PP.duree(undefined)]")
    assert r == ["13,5", "20", "20:00", "01:00", "00:00", "00:00", "10 min 05 s", "45 s", "0 s", "0 s"]


def test_tailles_et_defaut():
    r = js("return [PP.tailles(120),PP.tailles(25),PP.tailles(12),PP.tailles(7),"
           "PP.parDefaut(120),PP.parDefaut(12),PP.parDefaut(7)]")
    assert r == [[10, 20, 40], [10, 20], [10], [7], 20, 10, 7]


def test_historique_10_derniers_et_valeurs_etrangeres():
    r = js("const e=k=>({d:'2026-12-22',n:20,ok:k,note:k,t:1000,max:1200000,cause:'rendu'});"
           "let h=null;for(let k=0;k<13;k++)h=PP.ajouter(h,e(k));"
           "return [h.length,h[0].ok,h[9].ok,PP.histo('texte'),PP.histo([{n:'x'},null,e(1)]).length,"
           "PP.libre(null),PP.libre([]),PP.libre('autre'),PP.libre({a:1})]")
    assert r[:3] == [10, 12, 3]           # plus récent en premier, 10 gardés
    assert r[3] == [] and r[4] == 1        # entrées abîmées ignorées
    assert r[5:] == [True, True, False, False]  # jamais d'écriture sur une valeur étrangère


def test_stockage_try_catch():
    r = js(STO + "const s=sto();const a=PP.ecrire('k',{x:1},s);const b=PP.lire('k',s);PP.effacer('k',s);"
           "return [a,b,PP.lire('k',s),PP.ecrire('k',1,plein),PP.lire('k',plein),"
           "(PP.effacer('k',plein),'ok'),PP.lire('absent',s),(s.setItem('j','{abîmé'),PP.lire('j',s))]")
    assert r == [True, {"x": 1}, None, False, None, "ok", None, None]


def test_essai_valide():
    r = js("const lg=i=>4;const ok={etat:'encours',t:[0,2],perm:[[0,1,2,3],[3,2,1,0]],rep:{},debut:1,fin:2};"
           "return [PP.essaiValide(ok,3,lg),PP.essaiValide({...ok,t:[0,9]},3,lg),PP.essaiValide({...ok,etat:'fini'},3,lg),"
           "PP.essaiValide({...ok,perm:[[0,1],[0,1,2,3]]},3,lg),PP.essaiValide(null,3,lg),PP.essaiValide({...ok,fin:'x'},3,lg)]")
    assert r == [True, False, False, False, False, False]


# ---------- Partiel blanc : présence dans la page ----------

def test_page_contient_partiel_blanc(pack_valide):
    page = generer_html(pack_valide)
    assert 'id="nav-examen"' in page and 'id="v-examen"' in page and 'id="examen"' in page
    assert "KEY+':chrono'" in page and "KEY+':partiels'" in page  # clés dérivées de la clé du pack
    assert 'aria-live="polite"' in page and 'role="timer"' in page


def test_un_seul_script_de_page_avec_empreinte(pack_valide):
    """Tout le JS ajouté vit dans le script de la page : son empreinte CSP le couvre."""
    page = generer_html(pack_valide)
    scripts = re.findall(r"<script>(.*?)</script>", page, re.S)
    assert len(scripts) == 3 and "PP.tirer" in scripts[-1] and "window.print()" in scripts[-1]
    assert "window.open" not in page


# ---------- Version imprimable ----------

class _Texte(HTMLParser):
    def __init__(self):
        super().__init__()
        self.morceaux = []

    def handle_data(self, d):
        self.morceaux.append(d)


def _texte(html: str) -> str:
    p = _Texte()
    p.feed(html)
    return " ".join(p.morceaux)


def test_impression_questions_puis_corrige(pack_valide):
    pack_valide["questions"][0]["explication"] = "EXPLICATION-UNIQUE-0"
    d = donnees_qcm(P.normaliser(pack_valide))
    h = html_impression(d)
    questions, corrige = h.split('<div class="imp-corrige">')
    assert questions.count('class="imp-q"') == len(d["qs"]) == corrige.count('class="imp-c"')
    assert "EXPLICATION-UNIQUE-0" not in questions and "EXPLICATION-UNIQUE-0" in corrige
    assert "<h2>Corrigé</h2>" in corrige
    for k in range(1, len(d["qs"]) + 1):
        assert f"<b>{k}.</b>" in questions and f"<b>{k}.</b>" in corrige
    assert questions.count("<h3>") == len(d["levels"])  # un titre par niveau


def test_impression_lettres_des_bonnes_reponses(pack_valide):
    pack_valide["questions"][0].update(multi=True, reponses=[1, 3])
    d = donnees_qcm(P.normaliser(pack_valide))
    corrige = html_impression(d).split('<div class="imp-corrige">')[1]
    q0 = d["qs"][0]
    assert f"<b>1.</b> <b>B</b> — {q0['o'][1]} ; <b>D</b> — {q0['o'][3]}</p>" in corrige
    assert LETTRES[:6] == "ABCDEF"


def test_impression_trefle_et_source(pack_valide):
    pack_valide["questions"][2]["multi"] = True
    pack_valide["questions"][2]["reponses"] = [0, 1]
    d = donnees_qcm(P.normaliser(pack_valide))
    h = html_impression(d)
    assert h.count('class="clover"') == 2  # consigne + la question multiple
    assert f"{d['src']} {d['qs'][0]['s']}" in h


def test_impression_dans_la_page_et_feuille_print(pack_valide):
    page = generer_html(pack_valide)
    assert '<section class="imprimable band" id="impression">' in page
    assert "@media print" in page and ".imprimable{display:none}" in page
    assert "#v-resume{display:block!important}" in page  # résumé imprimé même depuis l'onglet QCM
    assert 'id="imprimer"' in page and "Imprimer / PDF" in page
    # Ordre : résumé, puis questions + corrigé.
    assert page.index('id="v-resume"') < page.index('id="impression"') < page.index("<footer")
    assert "Corrigé" in _texte(page.split('id="impression"')[1].split("<footer")[0])


def test_impression_echappee(pack_valide):
    """Le texte imprimé vient des données nettoyées : aucune balise étrangère ne passe."""
    pack_valide["questions"][0]["options"][0] = '<img src=x onerror="alert(1)">A'
    pack_valide["questions"][0]["source"] = "<b>p. 3</b>"
    h = html_impression(donnees_qcm(P.normaliser(pack_valide)))
    assert "<img" not in h and "onerror" not in h and "&lt;b&gt;p. 3&lt;/b&gt;" in h


# ---------- Accessibilité (CSS) ----------

def test_focus_visible_et_taille_minimale():
    css = GABARIT[GABARIT.index("<style>"):GABARIT.index("</style>")]
    assert "a:focus-visible,summary:focus-visible,[tabindex]:focus-visible{outline:3px solid" in css
    assert "button:focus-visible{outline:3px solid" in css
    ecran = css.split("@media print")[0]
    tailles = [float(t) for t in re.findall(r"font(?:-size)?:[^;}]*?(\d+(?:\.\d+)?)px", ecran)]
    assert tailles and min(tailles) >= 13, sorted(tailles)[:5]
    assert "sub,sup{font-size:max(13px,.75em)}" in css


def test_raccourcis_documentes(pack_valide):
    page = generer_html(pack_valide)
    aide = page.split('<details class="aide">')[1].split("</details>")[0]
    for touche in ("<kbd>1</kbd>", "<kbd>Entrée</kbd>", "<kbd>←</kbd>", "<kbd>Tab</kbd>", "<kbd>P</kbd>"):
        assert touche in aide
