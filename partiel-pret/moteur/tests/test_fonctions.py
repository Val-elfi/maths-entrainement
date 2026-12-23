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
    assert r[0] == {"ok": 4, "n": 4, "pts": 4, "note": 20, "err": [], "part": {}}
    assert r[1] == {"ok": 1, "n": 4, "pts": 1, "note": 5, "err": [1, 2, 3], "part": {}}  # sans info : tout ou rien
    assert r[2]["note"] == 0 and r[2]["err"] == [0, 1, 2, 3]
    assert r[3]["note"] == 0
    assert r[4]["note"] == 6.7  # 1/3 → 6,7 / 20


# ---------- Points partiels des questions ☘ (meta.bareme_multi) ----------

def test_points_bareme_partiel():
    """k bonnes, f fausses : +1/k par bonne case, −1/f par fausse case, plancher 0, tout cocher = 0."""
    r = js("const P=(b,s,n,m=true,bm='partiel')=>PP.points(b,s,n,m,bm);return ["
           "P([0,2],[0,2],4),P([0,2],[2,0],4),P([0,2],[0],4),P([0,2],[0,1],4),P([0,2],[1],4),P([0,2],[0,1,2,3],4),"
           "P([0,1,2],[0,1],4),P([0,1,2],[0,1,2,3],4),P([0,1,2],[0,3],4),P([0],[0,1],4),P([0,2],[],4),P([0,2],undefined,4),"
           "P([0,2],[0,0],4),P([0,1,2,3],[0,1],4)]")
    assert r == [1, 1, 0.5, 0, 0, 0, 0.667, 0, 0, 0.667, 0, 0, 0.5, 0.5]


def test_points_tout_ou_rien_et_choix_unique():
    r = js("return [PP.points([0,2],[0],4,true,'tout_ou_rien'),PP.points([0,2],[0,2],4,true,'tout_ou_rien'),"
           "PP.points([1],[1],4,false,'partiel'),PP.points([1],[0],4,false,'partiel'),PP.points([0,2],[0],4,false,'partiel')]")
    assert r == [0, 1, 1, 0, 0]


def test_noter_points_partiels():
    r = js("const b=[[0,2],[1],[0,1,2],[3]],info=[{n:4,m:true},{n:4,m:false},{n:5,m:true},{n:4,m:false}];"
           "const rep={0:[0],1:[1],2:[0,1,4],3:[0]};"
           "return [PP.noter(b,rep,info,'partiel'),PP.noter(b,rep,info,'tout_ou_rien')]")
    partiel, tor = r
    # q0 : 1/2 ; q1 : 1 ; q2 : 1/3+1/3−1/2 = 1/6 ; q3 : 0 → 1,667 / 4 → 8,3 / 20
    assert partiel["ok"] == 1 and partiel["pts"] == 1.667 and partiel["note"] == 8.3
    assert partiel["err"] == [0, 2, 3] and partiel["part"] == {"0": 0.5, "2": 0.167}
    assert tor["pts"] == 1 and tor["note"] == 5 and tor["part"] == {}
    assert js("return PP.fmtPts(1.667)+'|'+PP.fmtPts(0.5)+'|'+PP.fmtPts(2)") == "1,67|0,5|2"


def test_historique_ancien_format_converti():
    """Essais enregistrés avant les points partiels : toujours lus, marqués « tout_ou_rien », pts = ok."""
    r = js("const ancien={d:'2026-12-20T10:00:00Z',n:10,ok:6,note:12,t:1000,max:600000,cause:'rendu'};"
           "const neuf={d:'2026-12-22T10:00:00Z',n:10,ok:6,pts:6.5,note:13,bareme:'partiel',t:1000,max:600000,cause:'temps'};"
           "const h=PP.ajouter([ancien,{...ancien,bareme:'bizarre'}],neuf);return [PP.histo([ancien]),h]")
    lu, h = r
    assert lu == [{"d": "2026-12-20T10:00:00Z", "n": 10, "ok": 6, "note": 12, "t": 1000, "max": 600000,
                   "cause": "rendu", "bareme": "tout_ou_rien", "pts": 6}]
    assert [e["bareme"] for e in h] == ["partiel", "tout_ou_rien", "tout_ou_rien"] and h[0]["pts"] == 6.5


def test_bareme_dans_la_page(pack_valide):
    from partiel_pret.generer import TEXTES_BAREME
    page = generer_html(pack_valide)
    d = json.loads(re.search(r"const D=(\{.*?\});\n", page, re.S).group(1))
    assert d["bm"] == "partiel" and TEXTES_BAREME["partiel"][1] in page
    assert page.count("Barème des questions ☘") == 2  # aide du QCM + consigne imprimée
    pack_valide["meta"]["bareme_multi"] = "tout_ou_rien"
    page = generer_html(pack_valide)
    assert '"bm":"tout_ou_rien"' in page and "☘ notées tout ou rien" in page
    assert "points partiels" not in page.split("<script")[0]
    assert "{{BAREME" not in page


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

def test_focus_visible_sur_tout_element_focalisable():
    """Chromium rend focalisable au clavier tout conteneur qui défile (ex. une option faite d'une formule) :
    tout élément focalisé a un contour de 3 px ; les options n'ont plus de faux défilement de 1 à 5 px
    (indices, racines, \\dfrac de KaTeX), vérifié dans Chromium par outils/verifier_page.mjs."""
    css = GABARIT[GABARIT.index("<style>"):GABARIT.index("</style>")]
    assert ":focus-visible{outline:3px solid var(--slate);outline-offset:2px}" in css
    assert ".opt .t{padding:6px 3px 6px 0;margin-block:-4px;overflow-y:hidden}" in css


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


# ---------- Suivi : révision espacée (boîtes de Leitner) et index commun (node) ----------

T0 = "const t0=new Date(2027,0,10,10,0).getTime(),J=d=>PP.minuit(t0,d);"


def test_minuit_jour_local():
    r = js(T0 + "const d=new Date(PP.minuit(t0,3));return [d.getHours(),d.getMinutes(),d.getDate(),d.getMonth(),PP.minuit(t0,0)<=t0]")
    assert r == [0, 0, 13, 0, True]


def test_leitner_juste_monte_faux_redescend():
    r = js(T0 + "let s=PP.suivi(null);const out=[];for(let k=0;k<6;k++){s=PP.noterSuivi(s,4,true,t0);out.push([s.q[4].b,s.q[4].e===J(PP.JOURS[s.q[4].b-1])])}"
           "s=PP.noterSuivi(s,4,false,t0+5);out.push([s.q[4].b,s.q[4].e===J(1),s.q[4].n,s.q[4].r,s.q[4].o,s.q[4].d===t0+5]);return out")
    assert [b for b, *_ in r[:6]] == [2, 3, 4, 5, 5, 5]  # nouvelle question : boîte 1, juste → boîte suivante
    assert all(ok for _, ok in r[:6])
    assert r[6] == [1, True, 7, 6, 0, True]  # erreur → boîte 1, demain ; 7 essais, 6 réussites


def test_jours_de_revision():
    assert js("return PP.JOURS") == [1, 3, 7, 14, 30]


def test_a_revoir_et_bilan():
    r = js(T0 + "let s=PP.suivi(null);s=PP.noterSuivi(s,0,true,t0);s=PP.noterSuivi(s,2,false,t0);s=PP.noterSuivi(s,9,false,t0);"
           "return [PP.aRevoir(s,t0,5),PP.aRevoir(s,J(1),5),PP.aRevoir(s,J(3),5),PP.aRevoir(s,J(1)-1,5),PP.bilanSuivi(s,5,J(3))]")
    assert r[0] == [] and r[1] == [2] and r[2] == [0, 2] and r[3] == []  # 9 ≥ nombre de questions : ignorée
    assert r[4] == {"vues": 2, "reussies": 1, "aRevoir": 2}


def test_suivi_lecture_tolerante_et_valeurs_etrangeres():
    r = js("return [PP.suivi('texte'),PP.suivi([1]),PP.suivi({q:[1]}),PP.suivi({}),"
           "PP.suivi({v:1,q:{'0':{n:1,r:1,b:9,e:5,o:1,d:3},'x':{n:1,r:1,b:1,e:1},'1':{n:'a'},'2':null},autre:7})]")
    assert r[:3] == [None, None, None]  # jamais écrasées
    assert r[3] == {"v": 1, "q": {}}
    assert r[4] == {"v": 1, "autre": 7, "q": {"0": {"n": 1, "r": 1, "d": 3, "o": 1, "b": 5, "e": 5}}}


def test_reprise_des_reponses_d_avant_le_suivi():
    r = js(T0 + "const s0=PP.noterSuivi(PP.suivi(null),1,false,t0);"
           "const ans={0:{sel:[1],ok:true},1:{sel:[0],ok:true},2:{sel:[2],ok:false},50:{ok:true},x:{ok:true}};"
           "const m=PP.depuisAns(s0,ans,10,t0);return [Object.keys(m.q),m.q[0],m.q[1].n,m.q[2].e===J(0),m.q[0].e===J(3),"
           "PP.depuisAns(m,ans,10,t0)===m,PP.depuisAns(s0,null,10,t0)===s0]")
    assert r[0] == ["0", "1", "2"]
    assert r[1]["n"] == 1 and r[1]["r"] == 1 and r[1]["b"] == 2 and r[1]["d"] is None
    assert r[2] == 1  # déjà suivie : pas touchée
    assert r[3] and r[4]  # erreur à revoir aujourd'hui, réussite dans 3 jours
    assert r[5] and r[6]  # rien à reprendre → même objet (pas d'écriture)


def test_index_commun_fusion():
    r = js("const e={titre:'T',etiquette:'L1',n:40,chemin:'/L1/a.html',vu:1};"
           "const i0={v:1,packs:{'p:autre:1':{chemin:'/L2/b.html'},'p:a:ancien':{chemin:'/L1/a.html'},'bizarre':'x'},extra:2};"
           "const i=PP.indexer(i0,'p:a:neuf',e);"
           "return [Object.keys(i.packs).sort(),i.extra,i.packs['p:a:neuf'],PP.indexer(null,'k',e).packs.k.n,"
           "PP.indexer('texte','k',e),PP.indexer([1],'k',e),PP.indexer({packs:[]},'k',e)]")
    assert r[0] == ["bizarre", "p:a:neuf", "p:autre:1"]  # autres packs gardés, ancienne version de la même page remplacée
    assert r[1] == 2 and r[2]["n"] == 40 and r[3] == 40
    assert r[4] is None and r[5] is None and r[6] is None  # valeur étrangère : jamais écrasée


def test_page_suivi_et_index_dans_le_script(pack_valide):
    """Le script de page enregistre le suivi à chaque correction (QCM, erreurs, partiel blanc) et l'index."""
    for morceau in ("KEY+':suivi'", "'partiel-pret:index'", "suivre([[i,ok,t]])", "suivre(E.t.map(", "id=\"nav-revoir\"",
                    "location.pathname"):
        assert morceau in GABARIT, morceau
    d = json.loads(re.search(r"const D=(\{.*?\});\n", generer_html(pack_valide), re.S).group(1))
    assert d["t"] == "Pack de test" and d["et"] == "L1 · Maths"


# ---------- Accessibilité 1.4 : lecture des formules, réglages, structure, contrastes ----------

@pytest.mark.parametrize("tex,attendu", [
    ("0{,}77", "0,77"),
    ("x^2+1", "x au carré plus 1"),
    (r"\hat{y}=a+bx", "y chapeau égale a plus b x"),
    (r"\frac{1}{2}", "1 sur 2"),
    (r"\dfrac{a+b}{2}", "fraction a plus b sur 2 fin de fraction"),
    (r"\sqrt[3]{8}=2", "racine cubique de 8 égale 2"),
    ("u_{n+1}=2u_n", "u indice n plus 1 fin d'indice égale 2 u indice n"),
    (r"\sum_{i=1}^{n} x_i", "somme pour i égale 1 à n x indice i"),
    (r"\lim_{x\to 0}\frac{\sin x}{x}=1", "limite quand x tend vers 0 fraction sinus x sur x fin de fraction égale 1"),
    (r"A^{\top}", "A transposée"),
    (r"\begin{pmatrix}1&2\\3&4\end{pmatrix}", "matrice de 2 lignes, ligne 1: 1, 2; ligne 2: 3, 4; fin de matrice"),
    (r"\operatorname{cov}(x,y)", "cov parenthèse x, y fin de parenthèse"),
    (r"\binom{n}{k}", "k parmi n"),
    (r"x \in [0;1]", "x appartient à crochet 0; 1 crochet"),
    (r"\text{si } x>0", "si x supérieur à 0"),
    (r"\commandeinconnue{x}", "commandeinconnue x"),
    (r"\frac{1", "1 sur"),  # formule abîmée : jamais d'erreur
])
def test_parler_formule_en_francais(tex, attendu):
    """Nom accessible d'une formule dans un bouton / un titre : Chromium ignore le MathML dans ces noms."""
    assert js(f"return PP.parler({json.dumps(tex)})") == attendu


def test_reglages_lecture_tolerante():
    r = js("return [PP.reglages(null),PP.reglages({touches:false,x:1}),PP.reglages('texte'),PP.reglages([1])]")
    assert r[0] == {"v": 1} and r[1] == {"touches": False, "x": 1, "v": 1}
    assert r[2] is None and r[3] is None  # valeur étrangère : jamais écrasée


def test_page_accessible_structure(pack_valide):
    """Questions = titres de niveau 2 focalisables ; options nommées « Réponse k : … » (coche et numéro cachés) ;
    état après correction en toutes lettres ; focus jamais perdu ; annonces ; touches 1 à 6 désactivables."""
    for morceau in ('role="heading" aria-level="2" id="q-titre" tabindex="-1"', 'id="x-q-titre"', 'aria-level="4"',
                    '<span class="sr">Réponse ${k+1} : </span><span class="box" aria-hidden="true">',
                    '<span class="k" aria-hidden="true">', "aria-keyshortcuts", "etatOpt(", "'ta réponse, juste'",
                    "focaliser('next','verdict')", "focaliser('q-titre')", "focaliser('x-q-titre')",
                    'id="x-annonce" role="status" aria-live="polite"', "annoncer(direVerdict(i))",
                    'role="timer"', '<span class="sr">Temps restant : </span>', "aria-current=\"true\"",
                    'id="touches"', "!touches())return", "'partiel-pret:reglages'", 'id="x-tt"', "facteur()",
                    "m.setAttribute('aria-label',PP.parler(", 'role="group" aria-label="${q.m?'):
        assert morceau in GABARIT, morceau
    page = generer_html(pack_valide)
    assert '<span class="clover" aria-hidden="true">☘</span><span class="sr">Trèfle </span>' in page
    assert 'title="Plusieurs réponses possibles">☘</span>\'' not in GABARIT  # ☘ jamais lu seul
    assert "<p class=\"qtext\">" not in GABARIT


def _couleurs_theme():
    racine = re.search(r":root\{color-scheme:light dark;([^}]*)\}", GABARIT).group(1)
    racine += ";" + re.search(r":root\{(--red-txt:[^}]*)\}", GABARIT).group(1)
    clair, sombre = {}, {}
    for nom, a, b in re.findall(r"--([\w-]+):light-dark\((#[0-9a-f]{3,6}),(#[0-9a-f]{3,6})\)", racine):
        clair[nom], sombre[nom] = a, b
    return clair, sombre


def _contraste(a, b):
    def lum(h):
        h = h.lstrip("#")
        h = "".join(c * 2 for c in h) if len(h) == 3 else h
        v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    l1, l2 = lum(a), lum(b)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


@pytest.mark.parametrize("theme", [0, 1], ids=["clair", "sombre"])
def test_contrastes_texte_aa(theme):
    """WCAG 1.4.3 (texte ≥ 4,5:1) pour chaque couleur de texte sur chaque fond où elle est écrite, thèmes clair et sombre."""
    c = _couleurs_theme()[theme]
    paires = [("ink", "bg"), ("ink", "panel"), ("mute", "bg"), ("mute", "panel"), ("slate", "bg"), ("slate", "panel"),
              ("red", "bg"), ("red-txt", "bg"), ("red-txt", "panel"), ("ok", "bg"), ("ok", "okbg"), ("ko", "bg"),
              ("ko", "kobg"), ("bg", "slate"), ("bg", "ink"), ("bg", "ok"), ("bg", "ko")]
    faibles = [(t, f, round(_contraste(c[t], c[f]), 2)) for t, f in paires if _contraste(c[t], c[f]) < 4.5]
    assert not faibles, faibles
    tab = re.search(r"\.tab\{background:light-dark\((#[0-9a-f]+),(#[0-9a-f]+)\)\}", GABARIT).groups()
    assert _contraste("#ffffff", tab[theme]) >= 4.5  # étiquette blanche sur rouge (13 px gras)
