"""Construit pack.json pour « 6e — Fractions et nombres décimaux : 96 questions corrigées ».

Contenu 100 % original (aucun manuel, aucun site, aucun cours d'enseignant recopié).
Périmètre : programme de mathématiques du cycle 3, BO n° 16 du 17/04/2025 (NOR MENE2504620A),
appliqué en 6e depuis la rentrée 2025, donc en vigueur en 6e en 2026-2027. Rubriques citées :
« Les nombres entiers et décimaux » et « Les fractions » (6e), avec leurs « Automatismes » et
« Connaissances et capacités attendues ». Les exemples officiels du programme ne sont pas repris.

Public : élèves de 11 ans. Phrases courtes, contextes de la vie courante, aucune consigne
qui dépend d'une couleur, aucun lien, aucune collecte.

Usage : python construire_pack.py   (écrit pack.json à côté)
La bonne réponse est écrite en premier, puis les options sont mélangées de façon reproductible.
"""
from __future__ import annotations

import json
import random
import re
from pathlib import Path

ICI = Path(__file__).resolve().parent

BO = "BO n° 16 du 17/04/2025, cycle 3, 6e"
SRC = {
    "fa": f"{BO} : Les fractions, automatismes",
    "tab": f"{BO} : Les fractions, automatismes (tables de multiplication réactivées)",
    "fq": f"{BO} : Les fractions, le sens quotient d'une fraction",
    "fo": f"{BO} : Les fractions, la fraction comme opérateur multiplicatif",
    "fc": f"{BO} : Les fractions, comparer des fractions",
    "fop": f"{BO} : Les fractions, effectuer des opérations sur les fractions",
    "pct": f"{BO} : Les fractions, pourcentages",
    "da": f"{BO} : Les nombres entiers et décimaux, automatismes",
    "dn": f"{BO} : Les nombres entiers et décimaux, valeur des chiffres et écritures d'un décimal",
    "dd": f"{BO} : Les nombres entiers et décimaux, repérer un décimal sur une demi-droite graduée",
    "dc": f"{BO} : Les nombres entiers et décimaux, comparer, ordonner, encadrer",
    "dr": f"{BO} : Les nombres entiers et décimaux, valeur arrondie",
    "op": f"{BO} : Les nombres entiers et décimaux, additionner et soustraire des décimaux",
    "mul": f"{BO} : Les nombres entiers et décimaux, produit de deux décimaux",
    "x01": f"{BO} : Les nombres entiers et décimaux, multiplier par 0,1, 0,01, 0,001",
    "og": f"{BO} : Les nombres entiers et décimaux, contrôler avec un ordre de grandeur",
    "div": f"{BO} : Les nombres entiers et décimaux, divisions décimales et euclidiennes",
    "pbm": f"{BO} : Les nombres entiers et décimaux, problèmes (multiplications de décimaux)",
    "pbd": f"{BO} : Les nombres entiers et décimaux, problèmes (divisions)",
    "pbf": f"{BO} : Les fractions, résoudre des problèmes avec des fractions",
}

QUESTIONS: list[dict] = []

NBSP = "\u00a0"


def typo(t: str) -> str:
    """Fractions en grand (\\dfrac) ; espaces insécables avant ? ! : ; % € » (hors formules)."""
    t = t.replace(r"\frac", r"\dfrac").replace(r"\ddfrac", r"\dfrac")  # fractions lisibles à 11 ans
    morceaux = re.split(r"(\$[^$]*\$)", t)
    for i in range(0, len(morceaux), 2):
        m = morceaux[i]
        m = re.sub(r" ([?!:;%€»])", NBSP + r"\1", m)
        m = m.replace("« ", "«" + NBSP)
        m = re.sub(r"(\d) (\d{3})\b", r"\1" + NBSP + r"\2", m)  # 2 500 → 2 500 insécable
        m = re.sub(r"(\d) (L|cL|g|kg|m|cm|mm|km|min|s|h)\b", r"\1" + NBSP + r"\2", m)  # 0,5 L insécable
        morceaux[i] = m
    return "".join(morceaux)


def guillemets(explication: str, options: list[str]) -> str:
    """Une phrase qui commence par une option écrite en texte (« 0,8 a 8 dixièmes ») : l'option est mise
    entre guillemets, pour qu'on ne lise pas « … après 1. 5 compte … » sur un petit écran."""
    textes = [o for o in options if "$" not in o]
    textes += [m.group(1) for o in textes if (m := re.match(r"(\d[\d,]*) \w{4,}$", o))]  # « 36 bonbons » → « 36 »
    for o in sorted(set(textes), key=len, reverse=True):
        explication = re.sub(r"(?<=\. )" + re.escape(o) + r"(?=[ ,:])(?! \d| %)", "« " + o + " »", explication)
    return explication


def Q(id_, niveau, src, enonce, bonnes, fausses, explication, place=None):
    """bonnes : texte (choix unique) ou liste de textes (trèfle ☘, plusieurs bonnes réponses).
    place : (choix unique, facultatif) rang voulu de la bonne réponse après le mélange, pour garder les
    positions équilibrées ; utilisé seulement pour les questions ajoutées le 23/12 (additions de fractions)."""
    multi = isinstance(bonnes, list)
    bonnes = bonnes if multi else [bonnes]
    explication = guillemets(explication, bonnes + fausses)
    # Dans les options, les fractions s'affichent en grand (\dfrac) pour rester lisibles.
    bonnes = [typo(b.replace(r"\frac", r"\dfrac")) for b in bonnes]
    fausses = [typo(f.replace(r"\frac", r"\dfrac")) for f in fausses]
    options = bonnes + fausses
    rnd = random.Random(id_)
    rnd.shuffle(options)
    if place is not None and not multi:
        options.remove(bonnes[0])
        options.insert(place - 1, bonnes[0])
    QUESTIONS.append({
        "id": id_, "niveau": niveau, "multi": multi, "enonce": typo(enonce), "options": options,
        "reponses": bonnes, "explication": typo(explication), "source": SRC[src],
    })


# ---------------------------------------------------------------------------
# NIVEAU 0 — Je reconnais (22)
# ---------------------------------------------------------------------------
Q("f0-01", 0, "fa", "Une pizza est coupée en 8 parts égales. Léo mange 3 parts. Quelle fraction de la pizza a-t-il mangée ?",
  r"$\frac{3}{8}$", [r"$\frac{8}{3}$", r"$\frac{5}{8}$", r"$\frac{3}{5}$"],
  r"La pizza a 8 parts égales : 8 est le dénominateur (en bas). Léo en mange 3 : 3 est le numérateur (en haut). "
  r"$\frac{8}{3}$ met les nombres à l'envers. $\frac{5}{8}$ est la part qui reste. "
  r"$\frac{3}{5}$ compare les parts mangées (3) aux parts restantes (5), au lieu du total (8).")
Q("f0-02", 0, "fa", r"Dans la fraction $\frac{5}{7}$, quel nombre est le dénominateur ?",
  "7", ["5", "12", "2"],
  "Le dénominateur est le nombre du bas : 7. Il dit en combien de parts égales on partage. "
  "5 est le numérateur, le nombre du haut. 12 = 5 + 7 et 2 = 7 − 5 : ici, on ne calcule rien.")
Q("f0-03", 0, "fa", r"Combien font $\frac{1}{4} + \frac{1}{4}$ ?",
  r"$\frac{1}{2}$", [r"$\frac{2}{8}$", r"$\frac{1}{8}$", r"$\frac{1}{16}$"],
  r"Un quart plus un quart font deux quarts : $\frac{2}{4}$, c'est-à-dire $\frac{1}{2}$. "
  r"$\frac{2}{8}$ ajoute aussi les dénominateurs : or $\frac{2}{8} = \frac{1}{4}$, autant qu'un seul des deux quarts. "
  r"$\frac{1}{8}$ ajoute les dénominateurs et garde le 1. $\frac{1}{16}$ multiplie les dénominateurs (4 × 4).")
Q("f0-04", 0, "fa", r"Quelle est l'écriture décimale de $\frac{1}{4}$ ?",
  "0,25", ["0,4", "1,4", "4"],
  r"$\frac{1}{4} = 1 \div 4 = 0{,}25$. Pense à l'argent : un quart d'euro, c'est 25 centimes. "
  r"0,4 écrit le dénominateur après la virgule. 1,4 colle le numérateur et le dénominateur. "
  r"4, c'est $4 \div 1$ : la fraction est lue à l'envers.")
Q("f0-05", 0, "fc", "Quelle fraction est plus grande que 1 ?",
  r"$\frac{7}{4}$", [r"$\frac{3}{4}$", r"$\frac{4}{7}$", r"$\frac{4}{4}$"],
  r"Une fraction dépasse 1 quand le numérateur est plus grand que le dénominateur : 7 quarts, c'est plus que 4 quarts (une unité). "
  r"$\frac{3}{4}$ : il manque un quart pour faire 1. $\frac{4}{7}$ : 4 parts sur 7, moins que 1. "
  r"$\frac{4}{4}$ vaut exactement 1, pas plus.")
Q("f0-06", 0, "fo", r"Combien font $\frac{1}{3}$ de 12 bonbons ?",
  "4 bonbons", ["36 bonbons", "9 bonbons", "3 bonbons"],
  r"Un tiers de 12, c'est 12 partagé en 3 parts égales : $12 \div 3 = 4$. "
  "36 multiplie par 3 au lieu de diviser. 9, c'est 12 − 3 : on ne retire pas le dénominateur. "
  "3 est le nombre de parts, pas le nombre de bonbons dans une part.")

Q("d0-01", 0, "dn", "Dans le nombre 652,371, quel est le chiffre des centièmes ?",
  "7", ["6", "3", "1"],
  "Après la virgule : 3 est le chiffre des dixièmes, 7 celui des centièmes, 1 celui des millièmes. "
  "6 est le chiffre des centaines : « centaines » et « centièmes » se ressemblent, mais les centaines sont avant la virgule. "
  "3 est le premier chiffre après la virgule (les dixièmes). 1 est au 3e rang (les millièmes).")
Q("d0-02", 0, "da", r"Quelle est l'écriture décimale de $\frac{3}{100}$ ?",
  "0,03", ["0,3", "3,100", "300"],
  r"$\frac{1}{100} = 0{,}01$ (un centième). Donc 3 centièmes : 0,03, avec le 3 au 2e rang après la virgule. "
  r"0,3, c'est 3 dixièmes, $\frac{3}{10}$. 3,100 colle les deux nombres. "
  r"300, c'est $3 \times 100$ : on a multiplié au lieu de diviser.")
Q("d0-03", 0, "da", r"Quel nombre est égal à $4 + \frac{7}{10}$ ?",
  "4,7", ["4,07", "4,710", "11"],
  r"$\frac{7}{10}$ = 7 dixièmes = 0,7. Donc $4 + 0{,}7 = 4{,}7$. "
  "4,07 met le 7 au rang des centièmes. 4,710 recopie le 7 et le 10 à la suite. "
  "11, c'est 4 + 7 : on a oublié que ce sont des dixièmes.")
Q("d0-04", 0, "dc", "Quel est le plus grand de ces nombres ?",
  "3,8", ["3,15", "3,09", "3,7"],
  "Les quatre nombres ont 3 unités : on compare les dixièmes. 3,8 en a 8 ; 3,7 en a 7 ; 3,15 en a 1 ; 3,09 en a 0. "
  "Le piège : croire que 3,15 est plus grand car 15 > 8. Écris 3,80 et 3,15 : 80 centièmes > 15 centièmes. "
  "3,7 est proche, mais 7 dixièmes < 8 dixièmes. 3,09 n'a aucun dixième : c'est le plus petit.")
Q("d0-05", 0, "da", r"Combien fait $3{,}6 \times 10$ ?",
  "36", ["3,60", "30,6", "0,36"],
  "Multiplier par 10 : chaque chiffre prend une valeur 10 fois plus grande. 6 dixièmes deviennent 6 unités : 36. "
  "3,60 ajoute un zéro à la fin : cela ne change pas le nombre (3,60 = 3,6). "
  "30,6 glisse un zéro au milieu. 0,36 divise par 10 au lieu de multiplier.")
Q("d0-06", 0, "da", r"Combien fait $45 \div 100$ ?",
  "0,45", ["4,5", "4 500", "0,045"],
  "Diviser par 100 : chaque chiffre prend une valeur 100 fois plus petite. 4 dizaines deviennent 4 dixièmes : 0,45. "
  "4,5 divise seulement par 10. 0,045 divise par 1 000. 4 500 multiplie par 100 au lieu de diviser.")

Q("o0-01", 0, "op", r"Calcule $2{,}7 + 1{,}5$.",
  "4,2", ["3,12", "4,12", "3,2"],
  "On aligne les virgules. 7 dixièmes + 5 dixièmes = 12 dixièmes = 1 unité et 2 dixièmes. "
  "Unités : 2 + 1 + 1 de retenue = 4. Résultat : 4,2. "
  "3,12 écrit « 12 » après la virgule sans faire la retenue. 4,12 fait la retenue mais garde aussi le 12. "
  "3,2 oublie la retenue.")
Q("o0-02", 0, "op", r"Calcule $5 - 0{,}4$.",
  "4,6", ["0,1", "5,4", "4,4"],
  "5 = 5,0 = 50 dixièmes. On retire 4 dixièmes : 46 dixièmes, soit 4,6. "
  "0,1 calcule 5 − 4 sans regarder la virgule. 5,4 ajoute au lieu de retirer. "
  "4,4 retire bien 1 unité mais recopie le 4 : il fallait 10 − 4 = 6 dixièmes.")
Q("o0-03", 0, "mul", r"Combien fait $0{,}5 \times 8$ ?",
  "4", ["40", "0,4", "8,5"],
  r"0,5, c'est une demie : $0{,}5 \times 8$, c'est la moitié de 8, donc 4. "
  "40 calcule 5 × 8 et oublie la virgule. 0,4 met deux chiffres après la virgule (0,40) : il n'y en a qu'un en tout, "
  "celui de 0,5. Donc 5 × 8 = 40 devient 4,0, c'est-à-dire 4. "
  "8,5 colle les deux nombres.")
Q("o0-04", 0, "x01", r"Multiplier un nombre par 0,1, c'est la même chose que :",
  "le diviser par 10", ["le multiplier par 10", "lui ajouter 0,1", "le diviser par 100"],
  r"$0{,}1 = \frac{1}{10}$ : prendre un dixième d'un nombre, c'est le diviser par 10. Exemple : $3 \times 0{,}1 = 0{,}3 = 3 \div 10$. "
  "Multiplier par 10 rend le nombre plus grand : c'est le contraire. Ajouter 0,1 donne 3,1, pas 0,3. "
  "Diviser par 100, c'est multiplier par 0,01.")

Q("m0-01", 0, "tab", r"Calcule de tête : $6 \times 7$.",
  "42", ["48", "36", "13"],
  "6 × 7 = 42 (table de 6 ou de 7). 48, c'est 6 × 8. 36, c'est 6 × 6. 13, c'est 6 + 7.")
Q("m0-02", 0, "op", "Quel est le double de 3,5 ?",
  "7", ["6,10", "1,75", "6,5"],
  "Le double de 3,5, c'est 3,5 + 3,5 : on fait 3 + 3 = 6 et 0,5 + 0,5 = 1. Total : 7. "
  "6,10 double chaque partie à part : 10 dixièmes font 1 unité, pas « 10 » après la virgule. "
  "1,75 est la moitié de 3,5, pas le double. 6,5 double seulement la partie entière.")
Q("m0-03", 0, "fa", r"Calcule de tête : $1 - \frac{1}{4}$.",
  r"$\frac{3}{4}$", ["0", r"$\frac{1}{3}$", r"$\frac{5}{4}$"],
  r"1 unité = 4 quarts. 4 quarts − 1 quart = 3 quarts : $\frac{3}{4}$. "
  r"0 vient de « 1 − 1 » : mais on retire un quart, pas une unité. "
  r"$\frac{1}{3}$ calcule 4 − 1 = 3 en bas. $\frac{5}{4}$ ajoute au lieu de retirer.")

Q("p0-01", 0, "op", "Lina a 5 € d'argent de poche. Elle achète une glace à 2,30 €. Combien lui reste-t-il ?",
  "2,70 €", ["3,30 €", "7,30 €", "3,70 €"],
  "5,00 − 2,30 = 2,70. Vérifie : 2,30 + 2,70 = 5,00. "
  "3,30 € retire les euros (5 − 2 = 3) mais garde les 30 centimes au lieu de les retirer. "
  "7,30 € ajoute au lieu de retirer. 3,70 € oublie la retenue : pour retirer 30 centimes, il faut casser un euro.")
Q("p0-02", 0, "pbd", "Une recette pour 4 personnes demande 200 g de farine. Combien faut-il de farine pour 2 personnes ?",
  "100 g", ["400 g", "198 g", "50 g"],
  "2 personnes, c'est la moitié de 4 personnes. Il faut donc la moitié de la farine : 200 ÷ 2 = 100 g. "
  "400 g double au lieu de partager. 198 g retire 2 g parce qu'il y a 2 personnes de moins : "
  "dans une recette, quand on a deux fois moins de personnes, on prend deux fois moins de chaque ingrédient. "
  "50 g divise par 4 : c'est la farine pour 1 personne.")
Q("p0-03", 0, "fo", "Un ruban mesure 1 m. On en coupe la moitié. Combien mesure le morceau coupé, en centimètres ?",
  "50 cm", ["0,5 cm", "5 cm", "200 cm"],
  "1 m = 100 cm. La moitié de 100 cm : 50 cm. "
  "0,5 cm garde « 0,5 » (la moitié de 1 m = 0,5 m) mais oublie de convertir en centimètres. "
  "5 cm se trompe de rang : 0,5 m = 50 cm. 200 cm double au lieu de partager.")

# ---------------------------------------------------------------------------
# NIVEAU 1 — Je comprends (22 + 2 ajoutées plus bas)
# ---------------------------------------------------------------------------
Q("f1-01", 1, "fq", r"$\frac{3}{4}$, c'est aussi le résultat de :",
  r"$3 \div 4$", [r"$4 \div 3$", r"$3 \times 4$", r"$4 - 3$"],
  r"Sens quotient : $\frac{3}{4}$ est le quart de 3, c'est-à-dire $3 \div 4 = 0{,}75$. "
  r"$4 \div 3$ lit la fraction à l'envers. $3 \times 4 = 12$. "
  r"$4 - 3 = 1$ : la barre de fraction n'est pas un signe moins.")
Q("f1-02", 1, "fq", r"Quel nombre complète l'égalité $5 \times \ldots = 2$ ?",
  r"$\frac{2}{5}$", [r"$\frac{5}{2}$", "3", "10"],
  r"$\frac{2}{5}$ est le nombre qui, multiplié par 5, donne 2 : $5 \times \frac{2}{5} = 2$. "
  r"$\frac{5}{2}$ donne $5 \times 2{,}5 = 12{,}5$. "
  "3 répond à « 5 − … = 2 » : ici, c'est une multiplication. 10, c'est 5 × 2 : il faut trouver le nombre qui donne 2.")
Q("f1-03", 1, "fc", r"Quelles fractions sont égales à $\frac{1}{2}$ ?",
  [r"$\frac{2}{4}$", r"$\frac{5}{10}$"], [r"$\frac{2}{3}$", r"$\frac{1}{4}$", r"$\frac{2}{1}$"],
  r"On multiplie le numérateur <b>et</b> le dénominateur par le même nombre : par 2, on obtient $\frac{2}{4}$ ; par 5, $\frac{5}{10}$. "
  r"$\frac{2}{3}$ ajoute 1 en haut et en bas : ajouter ne donne pas une fraction égale. "
  r"$\frac{1}{4}$ double seulement le dénominateur : les parts sont deux fois plus petites. "
  r"$\frac{2}{1}$ est la fraction renversée : elle vaut 2.")
Q("f1-04", 1, "fq", "Laquelle de ces fractions est égale à un nombre entier ?",
  r"$\frac{12}{4}$", [r"$\frac{4}{12}$", r"$\frac{12}{5}$", r"$\frac{3}{4}$"],
  r"$\frac{12}{4} = 12 \div 4 = 3$ : c'est un entier. "
  r"$\frac{4}{12}$ est plus petit que 1 (c'est $\frac{1}{3}$). "
  r"$\frac{12}{5} = 2{,}4$ : un décimal, pas un entier. $\frac{3}{4} = 0{,}75$.")
Q("f1-05", 1, "fq", "Sur une demi-droite graduée, l'origine est 0. L'unité (de 0 à 1) est partagée en 3 parts égales. "
  "Le point A est à la 5e graduation après 0. Quelle est l'abscisse de A ?",
  r"$\frac{5}{3}$", [r"$\frac{3}{5}$", "5", r"$\frac{1}{3}$"],
  r"Une graduation vaut $\frac{1}{3}$. Cinq graduations : $\frac{5}{3}$, un peu plus de 1,5. C'est cohérent : 1 est à la 3e graduation, et A est plus loin. "
  r"$\frac{3}{5}$ est plus petit que 1, or A est après 1. "
  r"5 compte chaque graduation comme une unité. $\frac{1}{3}$ est la valeur d'une seule graduation.")
Q("f1-06", 1, "fo", r"Combien font $\frac{3}{4}$ de 24 billes ?",
  "18 billes", ["6 billes", "32 billes", "21 billes"],
  r"Un quart de 24 : $24 \div 4 = 6$. Trois quarts : $6 \times 3 = 18$. "
  r"6 est seulement un quart : il manque le $\times 3$. "
  r"32, c'est $24 \div 3 \times 4$ : la fraction est prise à l'envers. 21, c'est 24 − 3 : on ne retire pas le numérateur.")

Q("d1-01", 1, "dn", "Dans le nombre 70,409, que vaut le chiffre 9 ?",
  "9 millièmes", ["9 centièmes", "9 dixièmes", "9 unités"],
  "Après la virgule : 4 dixièmes, 0 centième, 9 millièmes. Le 9 est au 3e rang : il vaut 9 millièmes, soit 0,009. "
  "« 9 centièmes » oublie le 0, qui occupe le rang des centièmes. "
  "« 9 dixièmes » prend le 9 pour le premier chiffre après la virgule. « 9 unités » ne tient pas compte de la virgule.")
Q("d1-02", 1, "dn", "Quelle écriture est égale à 2,35 ?",
  r"$\frac{235}{100}$", [r"$\frac{235}{10}$", r"$\frac{2}{35}$", r"$2 + \frac{35}{10}$"],
  r"2,35 = 235 centièmes = $\frac{235}{100}$. "
  r"$\frac{235}{10} = 23{,}5$ : un rang de trop. "
  r"$\frac{2}{35}$ met la partie entière en haut et la partie décimale en bas : ce nombre est plus petit que 1. "
  r"$2 + \frac{35}{10} = 2 + 3{,}5 = 5{,}5$ : il fallait $\frac{35}{100}$.")
Q("d1-03", 1, "dc", "Range dans l'ordre croissant : 2,4 ; 2,38 ; 2,5.",
  "2,38 < 2,4 < 2,5", ["2,4 < 2,5 < 2,38", "2,5 < 2,4 < 2,38", "2,4 < 2,38 < 2,5"],
  "Écris-les avec deux chiffres après la virgule : 2,38 ; 2,40 ; 2,50. Donc 2,38 < 2,4 < 2,5. "
  "« 2,4 < 2,5 < 2,38 » compare 4, 5 et 38 comme des entiers : c'est l'erreur classique. "
  "« 2,5 < 2,4 < 2,38 » range du plus grand au plus petit (ordre décroissant). "
  "« 2,4 < 2,38 < 2,5 » fait la même erreur, mais seulement entre 2,4 et 2,38.")
Q("d1-04", 1, "dc", "Quel nombre est compris entre 4,5 et 4,6 ?",
  "4,53", ["4,05", "4,65", "4,48"],
  "4,5 = 4,50 et 4,6 = 4,60. Entre 50 et 60 centièmes, il y a 53 centièmes : 4,53 convient. "
  "4,05 n'a aucun dixième : il est plus petit que 4,5. 4,65 dépasse 4,60. 4,48 est juste avant 4,50.")
Q("d1-05", 1, "dr", "Quel est l'arrondi de 12,68 au dixième ?",
  "12,7", ["12,6", "13"],
  "Au dixième : un seul chiffre après la virgule. 12,68 est entre 12,6 et 12,7, plus près de 12,7 "
  "(le chiffre suivant, 8, vaut 5 ou plus). "
  "12,6 coupe le nombre sans regarder le 8 : couper, ce n'est pas arrondir. 13 est l'arrondi à l'unité.")
Q("d1-06", 1, "da", r"Combien fait $8 \div 1\,000$ ?",
  "0,008", ["0,08", "8 000", "0,0008"],
  "Diviser par 1 000 : chaque chiffre prend une valeur 1 000 fois plus petite. 8 unités deviennent 8 millièmes : 0,008. "
  "0,08 divise seulement par 100. 8 000 multiplie au lieu de diviser. 0,0008 divise par 10 000 (un zéro de trop).")

Q("o1-01", 1, "op", r"Calcule $12{,}5 - 3{,}75$.",
  "8,75", ["9,25", "16,25", "9,75"],
  "On écrit 12,50 − 3,75 en alignant les virgules : 12,50 − 3,75 = 8,75. Vérifie : 8,75 + 3,75 = 12,50. "
  "9,25 calcule 75 − 50 au lieu de 50 − 75 : on n'a pas le droit d'échanger les nombres, il fallait casser une unité. "
  "16,25 additionne. 9,75 retire les unités (12 − 3 = 9) mais recopie les 75 centièmes.")
Q("o1-02", 1, "mul", r"Calcule $0{,}3 \times 0{,}2$.",
  "0,06", ["0,6", "0,5", "6"],
  r"$3 \times 2 = 6$. Il y a deux chiffres après la virgule en tout (un dans 0,3, un dans 0,2) : 0,06. "
  "Contrôle : c'est 3 dixièmes de 0,2, donc moins que 0,2. "
  "0,6 ne met qu'un chiffre après la virgule. 0,5 additionne. 6 oublie les virgules.")
Q("o1-03", 1, "mul", r"Calcule $2{,}5 \times 4$.",
  "10", ["8,20", "100", "6,5"],
  r"$2{,}5 \times 4 = 2 \times 4 + 0{,}5 \times 4 = 8 + 2 = 10$. "
  "8,20 multiplie la partie entière et la partie décimale à part, sans retenue (et 8,20 = 8,2). "
  "100 calcule 25 × 4 et oublie la virgule. 6,5 ajoute 4 au lieu de multiplier.")
Q("o1-04", 1, "x01", r"Combien fait $35 \times 0{,}01$ ?",
  "0,35", ["3,5", "3 500", "0,035"],
  r"Multiplier par 0,01, c'est diviser par 100 : $35 \div 100 = 0{,}35$. "
  "3,5 divise seulement par 10 (c'est × 0,1). 3 500 multiplie par 100. 0,035 divise par 1 000 (c'est × 0,001).")

Q("m1-01", 1, "op", r"Calcule de tête : $3{,}7 + 2{,}3$.",
  "6", ["5,10", "6,10", "1,4"],
  "7 dixièmes + 3 dixièmes = 10 dixièmes = 1 unité. 3 + 2 + 1 = 6. "
  "5,10 écrit « 10 » après la virgule sans faire la retenue (et 5,10 = 5,1). "
  "6,10 fait la retenue mais écrit quand même 10 après la virgule. 1,4 soustrait au lieu d'additionner.")
Q("m1-02", 1, "mul", r"Calcule de tête : $14 \times 0{,}5$.",
  "7", ["70", "28", "14,5"],
  r"Multiplier par 0,5, c'est prendre la moitié : $14 \times 0{,}5 = 7$. "
  "70 calcule 14 × 5 et oublie la virgule. 28 double au lieu de prendre la moitié. 14,5 colle les deux nombres.")
Q("m1-03", 1, "fa", r"Calcule de tête : $\frac{1}{2} + \frac{1}{4}$.",
  r"$\frac{3}{4}$", [r"$\frac{2}{6}$", r"$\frac{2}{4}$", r"$\frac{1}{8}$"],
  r"$\frac{1}{2} = \frac{2}{4}$. Donc 2 quarts + 1 quart = 3 quarts : $\frac{3}{4}$. "
  r"$\frac{2}{6}$ ajoute les numérateurs et les dénominateurs. "
  r"$\frac{2}{4}$ ajoute les numérateurs sans changer $\frac{1}{2}$ en quarts. $\frac{1}{8}$ multiplie les dénominateurs.")

Q("p1-01", 1, "pbm", "Pour faire un gâteau, il faut 0,25 L de lait. Combien de lait faut-il pour 3 gâteaux ?",
  "0,75 L", ["3,25 L", "75 L", "0,28 L"],
  r"$0{,}25 \times 3 = 0{,}75$ : trois quarts de litre (0,25 L, c'est un quart de litre). "
  "3,25 L ajoute 3 au lieu de multiplier. 75 L oublie la virgule : bien trop pour 3 gâteaux. "
  "0,28 L ajoute 3 centièmes.")
Q("p1-02", 1, "op", "Au saut en longueur, Inès saute 3,08 m et Sami 3,8 m. De combien le saut de Sami dépasse-t-il celui d'Inès ?",
  "0,72 m", ["0 m", "6,88 m", "0,88 m"],
  "3,8 = 3,80. Puis 3,80 − 3,08 = 0,72 m. Vérifie : 3,08 + 0,72 = 3,80. "
  "0 m croit que 3,08 et 3,8 sont égaux : or 3,08 a 0 dixième et 3,8 en a 8. "
  "6,88 m additionne les deux sauts. 0,88 m retire dans chaque colonne le plus petit chiffre du plus grand, sans retenue.")
Q("p1-03", 1, "pct", "Un club compte 40 enfants. 25 % d'entre eux font du judo. Combien d'enfants font du judo ?",
  "10 enfants", ["25 enfants", "15 enfants", "4 enfants"],
  r"25 % = $\frac{25}{100} = \frac{1}{4}$. Le quart de 40 : $40 \div 4 = 10$. "
  "25 confond le pourcentage avec le nombre d'enfants. 15, c'est 40 − 25 : on ne retire pas un pourcentage comme un nombre. "
  "4, c'est 10 % de 40 (40 ÷ 10).")

# ---------------------------------------------------------------------------
# NIVEAU 2 — Je calcule (22 + 3 ajoutées plus bas)
# ---------------------------------------------------------------------------
Q("f2-01", 2, "fc", "Quelle fraction est la plus grande ?",
  r"$\frac{5}{6}$", [r"$\frac{5}{9}$", r"$\frac{5}{8}$", r"$\frac{5}{7}$"],
  r"Même numérateur : on prend 5 parts à chaque fois. Plus les parts sont grandes, plus la fraction est grande. "
  r"Un sixième est plus grand qu'un septième, un huitième ou un neuvième : $\frac{5}{6}$ est la plus grande. "
  r"$\frac{5}{9}$ est le piège : 9 > 6, mais les neuvièmes sont les plus petites parts, c'est la plus petite fraction. "
  r"$\frac{5}{8}$ et $\frac{5}{7}$ : des huitièmes et des septièmes sont plus petits que des sixièmes.")
Q("f2-02", 2, "fc", r"Range dans l'ordre croissant : $\frac{3}{2}$ ; 1 ; $\frac{3}{4}$.",
  r"$\frac{3}{4} < 1 < \frac{3}{2}$", [r"$\frac{3}{4} < \frac{3}{2} < 1$", r"$\frac{3}{2} < 1 < \frac{3}{4}$", r"$1 < \frac{3}{4} < \frac{3}{2}$"],
  r"$\frac{3}{4}$ : 3 quarts, moins qu'une unité. $\frac{3}{2}$ : 3 demis, soit 1,5, plus qu'une unité. Donc $\frac{3}{4} < 1 < \frac{3}{2}$. "
  r"« $\frac{3}{4} < \frac{3}{2} < 1$ » croit qu'une fraction est toujours plus petite que 1. "
  r"« $\frac{3}{2} < 1 < \frac{3}{4}$ » est l'ordre décroissant. "
  r"« $1 < \frac{3}{4} < \frac{3}{2}$ » croit que toute fraction dépasse 1.")
Q("f2-03", 2, "fop", r"Calcule $\frac{2}{3} + \frac{1}{6}$.",
  r"$\frac{5}{6}$", [r"$\frac{3}{9}$", r"$\frac{3}{6}$", r"$\frac{2}{18}$"],
  r"On écrit les deux fractions en sixièmes : $\frac{2}{3} = \frac{4}{6}$. Puis $\frac{4}{6} + \frac{1}{6} = \frac{5}{6}$. "
  r"$\frac{3}{9}$ ajoute aussi les dénominateurs. "
  r"$\frac{3}{6}$ ajoute les numérateurs sans changer $\frac{2}{3}$ en sixièmes. "
  r"$\frac{2}{18}$ multiplie les deux fractions au lieu de les ajouter.")
Q("f2-04", 2, "fop", r"Calcule $3 \times \frac{2}{7}$.",
  r"$\frac{6}{7}$", [r"$\frac{6}{21}$", r"$\frac{5}{7}$", r"$\frac{2}{21}$"],
  r"3 fois 2 septièmes = 6 septièmes : $\frac{6}{7}$. On multiplie seulement le numérateur. "
  r"$\frac{6}{21}$ multiplie aussi le dénominateur : $\frac{6}{21} = \frac{2}{7}$, on revient au départ. "
  r"$\frac{5}{7}$ ajoute 3 au numérateur. $\frac{2}{21}$ multiplie le dénominateur : le résultat devient 3 fois plus petit.")
Q("f2-05", 2, "fc", r"Complète : $\frac{3}{5} = \frac{\ldots}{20}$.",
  "12", ["18", "4", "60"],
  r"Pour passer de 5 à 20, on multiplie par 4. On fait pareil en haut : $3 \times 4 = 12$. Donc $\frac{3}{5} = \frac{12}{20}$. "
  "18 ajoute 15 en haut comme en bas (5 + 15 = 20) : ajouter ne donne pas une fraction égale. "
  "4 est le nombre par lequel on multiplie, pas le numérateur. 60, c'est 3 × 20.")
Q("f2-06", 2, "dr", r"Quelle est la valeur arrondie au centième de $\frac{1}{3}$ ?",
  "0,33", ["0,3", "0,34", "1,3"],
  r"$1 \div 3 = 0{,}333\ldots$ : le 3 se répète sans fin ($\frac{1}{3}$ n'est pas un nombre décimal). "
  "Au centième : 0,33, car le chiffre suivant est 3 (moins que 5). "
  "0,3 est l'arrondi au dixième. 0,34 arrondit vers le haut alors que le chiffre suivant est 3. 1,3 colle le numérateur et le dénominateur.")

Q("d2-01", 2, "dn", "Quel nombre est égal à 3 unités et 45 millièmes ?",
  "3,045", ["3,45", "3,0045", "3 045"],
  "45 millièmes = 0,045 : le 5 est au rang des millièmes. Donc 3 + 0,045 = 3,045. "
  "3,45, c'est 3 unités et 45 centièmes. 3,0045 met un zéro de trop (45 dix-millièmes). 3 045 oublie la virgule.")
Q("d2-02", 2, "dc", "Encadre 5,862 au dixième. Entre quels nombres se trouve-t-il ?",
  "5,8 et 5,9", ["5,9 et 6", "5,86 et 5,87", "5,7 et 5,8"],
  "Au dixième : avec un seul chiffre après la virgule. 5,862 a 8 dixièmes : il est après 5,8 (= 5,800) et avant 5,9 (= 5,900). "
  "« 5,9 et 6 » croit que 5,862 > 5,9 parce que 862 > 9. "
  "« 5,86 et 5,87 » sont des centièmes, pas des dixièmes. "
  "« 5,7 et 5,8 » : 5,862 est plus grand que 5,8, il ne peut pas être avant.")
Q("d2-03", 2, "dr", "Un livre coûte 19,87 €. Quel est son prix arrondi à l'euro ?",
  "20 €", ["19 €", "19,9 €", "19,8 €"],
  "À l'euro, c'est à l'unité : pas de chiffre après la virgule. 19,87 est entre 19 et 20, plus près de 20 "
  "(le chiffre des dixièmes, 8, vaut 5 ou plus). "
  "19 € coupe la partie décimale sans arrondir. 19,9 € est l'arrondi au dixième, pas à l'unité. "
  "19,8 € coupe au dixième : ce n'est ni à l'unité ni un arrondi.")
Q("d2-04", 2, "dd", "Sur une demi-droite graduée, l'intervalle de 2 à 3 est partagé en 10 parts égales. "
  "Le point B est à la 4e graduation après 2. Quelle est l'abscisse de B ?",
  "2,4", ["2,04", "6", "0,4"],
  "Entre 2 et 3, 10 parts égales : une graduation vaut un dixième, 0,1. Quatre graduations après 2 : 2 + 0,4 = 2,4. "
  "2,04 compte des centièmes au lieu de dixièmes. 6, c'est 2 + 4 : chaque graduation est prise pour une unité. "
  "0,4 oublie de partir de 2.")
Q("d2-05", 2, "dc", "Quels nombres sont plus grands que 0,7 ?",
  ["0,71", "0,8"], ["0,698", "0,65", "0,07"],
  "Compare d'abord les dixièmes. 0,71 a 7 dixièmes, comme 0,7, plus 1 centième : il est plus grand. 0,8 a 8 dixièmes : plus grand. "
  "0,698 a seulement 6 dixièmes : plus petit, même s'il a plus de chiffres. "
  "0,65 a 6 dixièmes : plus petit (65 > 7 ne compte pas). 0,07 n'a aucun dixième, seulement 7 centièmes.")
Q("d2-06", 2, "da", "1 kg = 1 000 g. Combien de grammes y a-t-il dans 2,5 kg ?",
  "2 500 g", ["250 g", "2,500 g", "0,0025 g"],
  r"$2{,}5 \times 1\,000 = 2\,500$ : 2 kg et demi, c'est 2 000 g + 500 g. "
  "250 g multiplie seulement par 100. 2,500 g ajoute des zéros après la virgule : le nombre ne change pas (2,500 = 2,5). "
  "0,0025 g divise par 1 000 au lieu de multiplier.")

Q("o2-01", 2, "mul", r"Calcule $1{,}2 \times 0{,}4$.",
  "0,48", ["4,8", "0,048", "1,6"],
  r"$12 \times 4 = 48$. Deux chiffres après la virgule en tout (un dans 1,2, un dans 0,4) : 0,48. "
  r"Contrôle : $1 \times 0{,}4 = 0{,}4$, le résultat est proche. "
  "4,8 ne met qu'un chiffre après la virgule. 0,048 en met trois. 1,6 additionne.")
Q("o2-02", 2, "og", r"Quel est le bon ordre de grandeur de $4{,}9 \times 20{,}3$ ?",
  "100", ["10", "1 000", "25"],
  r"4,9 est proche de 5 et 20,3 est proche de 20 : $5 \times 20 = 100$. (Le résultat exact, 99,47, est tout près.) "
  "10 a un zéro de moins et 1 000 un zéro de plus : ils se trompent de rang. 25 ajoute 5 et 20 au lieu de les multiplier.")
Q("o2-03", 2, "div", r"Calcule $7{,}2 \div 3$.",
  "2,4", ["2,04", "24", "21,6"],
  "72 dixièmes ÷ 3 = 24 dixièmes = 2,4. Vérifie : 2,4 × 3 = 7,2. "
  "2,04 ajoute un zéro : 2,04 × 3 = 6,12. 24 oublie la virgule. 21,6 multiplie par 3 au lieu de diviser.")
Q("o2-04", 2, "div", "On range 50 œufs dans des boîtes de 6. Combien de boîtes pleines obtient-on, et combien d'œufs restent ?",
  "8 boîtes, il reste 2 œufs", ["7 boîtes, il reste 8 œufs", "9 boîtes, il ne reste rien", "8,3 boîtes"],
  r"$6 \times 8 = 48$ et $50 - 48 = 2$ : 8 boîtes pleines et 2 œufs restants. Le reste, 2, est plus petit que 6 : c'est fini. "
  "Avec 8 œufs restants, on remplit encore une boîte : le reste doit être plus petit que 6. "
  "Pour 9 boîtes, il faudrait 54 œufs : on n'en a que 50. 8,3 boîtes : on cherche des boîtes pleines, pas un nombre décimal.")

Q("m2-01", 2, "x01", r"Calcule de tête : $230 \times 0{,}1$.",
  "23", ["2 300", "2,3", "230,1"],
  r"Multiplier par 0,1, c'est diviser par 10 : $230 \div 10 = 23$. "
  "2 300 multiplie par 10. 2,3 divise par 100. 230,1 ajoute 0,1 au lieu de multiplier.")
Q("m2-02", 2, "mul", r"Calcule de tête : $0{,}25 \times 8$.",
  "2", ["0,2", "200", "8,25"],
  r"0,25, c'est un quart : le quart de 8 est 2. Ou bien : $25 \times 8 = 200$, puis deux chiffres après la virgule : 2,00 = 2. "
  "0,2 met trois chiffres après la virgule (0,200) au lieu de deux. 200 oublie la virgule. 8,25 colle les deux nombres.")
Q("m2-03", 2, "fop", r"Calcule de tête : $\frac{3}{4} - \frac{1}{2}$.",
  r"$\frac{1}{4}$", [r"$\frac{2}{2}$", r"$\frac{2}{4}$", r"$\frac{5}{4}$"],
  r"$\frac{1}{2} = \frac{2}{4}$. Donc 3 quarts − 2 quarts = 1 quart : $\frac{1}{4}$. "
  r"$\frac{2}{2}$ soustrait en haut et en bas (3 − 1 et 4 − 2) : il vaut 1, plus que $\frac{3}{4}$, c'est impossible. "
  r"$\frac{2}{4}$ retire 1 quart au lieu de 2 : $\frac{1}{2}$ n'a pas été changé en quarts. $\frac{5}{4}$ ajoute au lieu de retirer.")

Q("p2-01", 2, "pbm", "Tom reçoit 7,50 € d'argent de poche par semaine. Combien reçoit-il en 4 semaines ?",
  "30 €", ["28,50 €", "11,50 €", "1,875 €"],
  r"$7{,}50 \times 4 = 7 \times 4 + 0{,}50 \times 4 = 28 + 2 = 30$ €. "
  "28,50 € multiplie les euros mais oublie de multiplier les 50 centimes. "
  "11,50 € ajoute 4 au lieu de multiplier. 1,875 € divise par 4 au lieu de multiplier.")
Q("p2-02", 2, "fo", r"Une recette demande $\frac{3}{4}$ de litre de jus. Combien cela fait-il de centilitres ? (1 L = 100 cL)",
  "75 cL", ["34 cL", "0,75 cL", "25 cL"],
  r"Un quart de 100 cL : $100 \div 4 = 25$. Trois quarts : $25 \times 3 = 75$ cL. "
  r"34 cL colle le numérateur et le dénominateur. 0,75 cL oublie de convertir : $\frac{3}{4}$ L = 0,75 L, pas 0,75 cL. "
  "25 cL est un seul quart : il manque le × 3.")
Q("p2-03", 2, "pct", "Sur 10 tirs au but, Maé marque 7 fois. Quelle part de ses tirs est réussie, en pourcentage ?",
  "70 %", ["7 %", "30 %", "17 %"],
  r"7 sur 10 = $\frac{7}{10} = \frac{70}{100}$ = 70 %. "
  "7 % confond « 7 sur 10 » et « 7 sur 100 ». 30 % est la part des tirs manqués. 17 % ajoute 7 et 10.")

# ---------------------------------------------------------------------------
# NIVEAU 3 — Problèmes et défis (22 + 3 ajoutées plus bas)
# ---------------------------------------------------------------------------
Q("f3-01", 3, "pbf", r"Une classe compte 28 élèves. Les $\frac{3}{7}$ des élèves mangent à la cantine. Combien d'élèves ne mangent pas à la cantine ?",
  "16 élèves", ["12 élèves", "4 élèves", "25 élèves"],
  r"Un septième de 28 : $28 \div 7 = 4$. Trois septièmes : $4 \times 3 = 12$ élèves à la cantine. Les autres : $28 - 12 = 16$. "
  "12 est le nombre d'élèves qui mangent à la cantine : on demande les autres. "
  "4 est un seul septième. 25, c'est 28 − 3 : on ne retire pas le numérateur.")
Q("f3-02", 3, "pbf", r"Une bouteille de jus est pleine. Lucas boit $\frac{1}{4}$ de la bouteille, puis Jade en boit $\frac{1}{8}$. Quelle fraction de la bouteille reste-t-il ?",
  r"$\frac{5}{8}$", [r"$\frac{3}{8}$", r"$\frac{5}{6}$", r"$\frac{2}{12}$"],
  r"$\frac{1}{4} = \frac{2}{8}$. Ils boivent $\frac{2}{8} + \frac{1}{8} = \frac{3}{8}$. Il reste $\frac{8}{8} - \frac{3}{8} = \frac{5}{8}$. "
  r"$\frac{3}{8}$ est la part bue, pas la part qui reste. "
  r"$\frac{2}{12}$ ajoute les numérateurs et les dénominateurs (1 + 1 et 4 + 8). "
  r"$\frac{5}{6}$ fait cette même erreur, puis calcule $1 - \frac{2}{12} = \frac{10}{12} = \frac{5}{6}$.")
Q("f3-03", 3, "fc", r"Pour un gâteau, Zoé utilise $\frac{2}{3}$ d'une tablette de chocolat. Adam utilise $\frac{5}{6}$ d'une tablette identique. Qui utilise le plus de chocolat ?",
  "Adam", ["Zoé", "Ils en utilisent autant."],
  r"On écrit les deux fractions en sixièmes : $\frac{2}{3} = \frac{4}{6}$. Or $\frac{5}{6} > \frac{4}{6}$ : Adam en utilise plus, d'un sixième de tablette. "
  "« Zoé » croit que des tiers sont toujours plus que des sixièmes : c'est vrai pour une part, pas pour 2 parts contre 5. "
  r"« Autant » : $\frac{4}{6}$ et $\frac{5}{6}$ ne sont pas égaux.")
Q("f3-04", 3, "fq", "Quelles écritures sont égales à 0,75 ?",
  [r"$\frac{3}{4}$", r"$\frac{75}{100}$", "75 %"], [r"$\frac{7}{5}$", "7,5 %"],
  r"0,75 = 75 centièmes = $\frac{75}{100}$ = 75 %. Et $\frac{3}{4} = 3 \div 4 = 0{,}75$ (trois quarts d'euro = 75 centimes). "
  r"$\frac{7}{5}$ reprend les chiffres 7 et 5 : il vaut 1,4. "
  "7,5 % = 7,5 centièmes = 0,075 : dix fois trop petit.")
Q("f3-05", 3, "fq", "On partage 3 pizzas identiques en parts égales entre 4 amis. Quelle quantité de pizza reçoit chaque ami ?",
  r"$\frac{3}{4}$ de pizza", [r"$\frac{4}{3}$ de pizza", r"$\frac{1}{4}$ de pizza", r"$\frac{1}{12}$ de pizza"],
  r"3 pizzas partagées en 4 : $3 \div 4 = \frac{3}{4}$ de pizza chacun (sens quotient : le quart de 3). "
  "Il y a plus d'amis que de pizzas : chacun a moins d'une pizza. "
  r"$\frac{4}{3}$ dépasse 1 pizza par ami : impossible. "
  r"$\frac{1}{4}$ serait la part avec une seule pizza. $\frac{1}{12}$ : si on coupe chaque pizza en 4, il y a 12 parts, "
  r"mais chaque ami en reçoit 3, et chaque part est un quart de pizza, pas un douzième.")
Q("f3-06", 3, "fq", r"Sur une demi-droite graduée, le point C a pour abscisse $\frac{11}{4}$. Entre quels nombres entiers qui se suivent se trouve-t-il ?",
  "entre 2 et 3", ["entre 11 et 12", "entre 0 et 1", "entre 3 et 4"],
  r"$\frac{11}{4} = \frac{8}{4} + \frac{3}{4} = 2 + \frac{3}{4} = 2{,}75$ : entre 2 et 3. "
  r"« 11 et 12 » prend chaque quart pour une unité. « 0 et 1 » : $\frac{11}{4}$ dépasse 1, car 11 > 4. "
  r"« 3 et 4 » : 3 = $\frac{12}{4}$, déjà plus que $\frac{11}{4}$.")

Q("d3-01", 3, "dc", "Au 50 m nage libre, voici les temps : Ana 38,5 s ; Ben 38,45 s ; Chloé 38,09 s. Le plus petit temps gagne. Qui gagne ?",
  "Chloé", ["Ana", "Ben"],
  "Avec deux chiffres après la virgule : 38,50 ; 38,45 ; 38,09. Le plus petit est 38,09 : Chloé gagne. "
  "« Ana » croit que 38,5 est le plus petit parce que 5 < 45 : or 38,5 = 38,50, c'est le temps le plus long. "
  "« Ben » : 38,45 est entre les deux, plus grand que 38,09.")
Q("d3-02", 3, "dr", "Trois amis partagent le prix d'un cadeau de 25 € en parts égales. Combien paie chacun, arrondi au centime ?",
  "8,33 €", ["8,3 €", "8,34 €", "75 €"],
  r"$25 \div 3 = 8{,}333\ldots$ (le 3 se répète). Au centime, c'est au centième : 8,33 €, car le chiffre suivant est 3. "
  "8,3 € est l'arrondi au dixième. 8,34 € arrondit vers le haut sans raison. 75 € multiplie par 3 au lieu de diviser.")
Q("d3-03", 3, "dc", r"Quels nombres sont compris entre $\frac{1}{2}$ et $\frac{3}{4}$ ?",
  ["0,6", "0,7"], ["0,8", "0,45", "0,25"],
  r"$\frac{1}{2} = 0{,}5$ et $\frac{3}{4} = 0{,}75$. Les nombres 0,6 et 0,7 sont entre 0,5 et 0,75. "
  r"0,8 dépasse 0,75. 0,45 est plus petit que 0,5. 0,25 vaut $\frac{1}{4}$ : plus petit que $\frac{1}{2}$.")
Q("d3-04", 3, "dn", "Quel nombre a 4 dizaines, 0 unité, 7 dixièmes, 0 centième et 3 millièmes ?",
  "40,703", ["40,73", "47,03", "4,703"],
  "Dizaines 4, unités 0, virgule, dixièmes 7, centièmes 0, millièmes 3 : 40,703. "
  "40,73 oublie le 0 des centièmes : le 3 devient 3 centièmes. "
  "47,03 met le 7 aux unités. 4,703 met le 4 aux unités au lieu des dizaines.")
Q("d3-05", 3, "dd", "Sur une demi-droite graduée, A a pour abscisse 1,2 et B a pour abscisse 1,3. "
  "Le segment [AB] est partagé en 10 parts égales. Le point M est à la 7e graduation après A. Quelle est l'abscisse de M ?",
  "1,27", ["1,9", "1,207", "1,37"],
  "De 1,2 à 1,3, l'écart est 0,1, soit 10 centièmes. Une graduation vaut donc 1 centième. 7 graduations : 1,2 + 0,07 = 1,27. "
  "1,9 = 1,2 + 0,7 : ici une graduation ne vaut pas un dixième. 1,207 compte des millièmes. "
  "1,37 est après B (1,3) : impossible, M est entre A et B.")
Q("d3-06", 3, "pbd", "Une pile de 100 feuilles mesure 1,2 cm de haut. Quelle est l'épaisseur d'une feuille ?",
  "0,012 cm", ["0,12 cm", "120 cm", "0,0012 cm"],
  r"$1{,}2 \div 100 = 0{,}012$ cm. Contrôle : une feuille est très fine, bien moins d'un millimètre (0,1 cm). "
  "0,12 cm divise seulement par 10. 120 cm multiplie par 100. 0,0012 cm divise par 1 000.")

Q("o3-01", 3, "pbm", "Le kilo de pommes coûte 2,40 €. Combien coûtent 1,5 kg de pommes ?",
  "3,60 €", ["3,90 €", "36 €", "4,80 €"],
  r"1,5 kg = 1 kg et un demi-kilo : 2,40 + 1,20 = 3,60 €. (Ou $2{,}4 \times 1{,}5 = 3{,}6$.) Ordre de grandeur : un peu plus de 2 × 1,5 = 3. "
  "3,90 € additionne 2,40 et 1,5. 36 € : 24 × 15 = 360, mais il faut deux chiffres après la virgule (3,60), pas un seul (36,0). 4,80 € est le prix de 2 kg.")
Q("o3-02", 3, "op", "Mia a 20 €. Elle achète un livre à 7,95 € et un stylo à 2,50 €. Combien lui reste-t-il ?",
  "9,55 €", ["10,45 €", "30,45 €", "12,05 €"],
  "Elle dépense 7,95 + 2,50 = 10,45 €. Il lui reste 20,00 − 10,45 = 9,55 €. "
  "10,45 € est ce qu'elle dépense, pas ce qui reste. 30,45 € ajoute tout, même les 20 €. "
  "12,05 € = 20 − 7,95 : le stylo est oublié.")
Q("o3-03", 3, "pbd", "Un ruban de 4,5 m est coupé en 6 morceaux de même longueur. Combien mesure un morceau ?",
  "0,75 m", ["27 m", "7,5 m", "1,33 m"],
  r"$4{,}5 \div 6 = 0{,}75$ m. Vérifie : $0{,}75 \times 6 = 4{,}5$. "
  "27 m multiplie par 6 : un morceau ne peut pas être plus long que le ruban. 7,5 m se trompe de virgule. "
  r"1,33 m fait la division à l'envers ($6 \div 4{,}5$).")
Q("o3-04", 3, "pbm", "Un tour de piste mesure 0,4 km. Sam fait 12 tours. Quelle distance parcourt-il ?",
  "4,8 km", ["48 km", "0,48 km", "12,4 km"],
  r"$0{,}4 \times 12 = 4{,}8$ km ($4 \times 12 = 48$, puis un chiffre après la virgule). "
  "48 km oublie la virgule. 0,48 km met deux chiffres après la virgule au lieu d'un. 12,4 km ajoute au lieu de multiplier.")

Q("m3-01", 3, "mul", r"Calcule de tête : $2{,}5 \times 3{,}7 \times 4$.",
  "37", ["370", "3,7", "13,7"],
  r"On regroupe : $2{,}5 \times 4 = 10$, puis $10 \times 3{,}7 = 37$. "
  "370 multiplie par 100 au lieu de 10. 3,7 oublie le × 10. 13,7 ajoute 10 et 3,7 au lieu de les multiplier.")
Q("m3-02", 3, "fo", r"Combien de minutes y a-t-il dans $\frac{3}{4}$ d'heure ?",
  "45 min", ["75 min", "34 min", "15 min"],
  r"1 h = 60 min. Un quart d'heure : $60 \div 4 = 15$ min. Trois quarts : $15 \times 3 = 45$ min. "
  r"75 min lit $\frac{3}{4}$ = 0,75 comme « 75 minutes » : une heure n'a pas 100 minutes. "
  "34 min colle le numérateur et le dénominateur. 15 min est un seul quart d'heure.")
Q("m3-03", 3, "op", r"Calcule de tête : $6 - 2{,}75$.",
  "3,25", ["4,75", "4,25", "8,75"],
  "6 − 2 = 4, puis 4 − 0,75 = 3,25. Vérifie : 3,25 + 2,75 = 6. "
  "4,75 retire les unités mais ajoute les 75 centièmes au lieu de les retirer. "
  "4,25 calcule bien 1 − 0,75 = 0,25 mais oublie d'enlever cette unité aux 4 unités. 8,75 additionne.")

Q("p3-01", 3, "pbm", "Une recette pour 4 personnes demande 0,5 L de lait. Combien de lait faut-il pour 6 personnes ?",
  "0,75 L", ["2,5 L", "3 L", "0,25 L"],
  "6 personnes = 4 personnes + 2 personnes (la moitié de 4). Lait : 0,5 + 0,25 = 0,75 L. "
  "2,5 L ajoute 2 L parce qu'il y a 2 personnes de plus. 3 L, c'est 0,5 × 6 : or 0,5 L sert pour 4 personnes, pas pour 1. "
  "0,25 L est le lait pour 2 personnes seulement.")
Q("p3-02", 3, "pbf", "Noé a 36 € d'économies. Il dépense le tiers pour un jeu, puis 4,50 € pour une place de cinéma. Combien lui reste-t-il ?",
  "19,50 €", ["28,50 €", "7,50 €", "16,50 €"],
  r"Le tiers de 36 : $36 \div 3 = 12$ €. Il dépense 12 + 4,50 = 16,50 €. Il reste 36 − 16,50 = 19,50 €. "
  "28,50 € retire 3 € au lieu du tiers. 7,50 € retire les deux tiers (24 €) au lieu d'un tiers. "
  "16,50 € est ce qu'il dépense, pas ce qui reste.")
Q("p3-03", 3, "pbd", "Pour une sortie, 75 élèves prennent des minibus de 8 places. Combien de minibus faut-il au minimum ?",
  "10", ["9", "9,375", "3"],
  r"$75 = 8 \times 9 + 3$. Avec 9 minibus, on transporte 72 élèves ; il reste 3 élèves, il faut donc un minibus de plus : 10. "
  "9 oublie les 3 élèves restants. 9,375 : on ne peut pas prendre une partie de minibus. "
  "3 est le reste : le nombre d'élèves qui n'ont pas de place dans 9 minibus.")

# ---------------------------------------------------------------------------
# AJOUT du 23/12/2026 — additionner, soustraire des fractions de dénominateurs quelconques, dans des cas simples
# (8 questions : niveau 1 : 2, niveau 2 : 3, niveau 3 : 3). Attendu de 6e : Eduscol, « Exemples pour la mise en
# œuvre du programme de mathématiques en 6e — Exemples de réussite » (2025), p. 8 : « Il sait additionner et
# soustraire des fractions de dénominateurs quelconques dans des cas simples ». Au CM2, seulement l'un des
# dénominateurs multiple de l'autre. Exemples officiels non repris.
# ---------------------------------------------------------------------------
Q("f1-07", 1, "fop", r"Pour ajouter $\frac{1}{2}$ et $\frac{1}{3}$, on coupe l'unité en parts égales. Avec ces parts, "
  "on doit pouvoir faire exactement une moitié et exactement un tiers. Quels nombres de parts conviennent ?",
  ["6 parts", "12 parts"], ["5 parts", "3 parts", "8 parts"],
  r"Il faut des parts qui font exactement une moitié et exactement un tiers : un nombre qui est à la fois dans la table de 2 et dans la table de 3. "
  r"Avec 6 parts : $\frac{1}{2} = \frac{3}{6}$ et $\frac{1}{3} = \frac{2}{6}$. "
  r"Avec 12 parts aussi : $\frac{1}{2} = \frac{6}{12}$ et $\frac{1}{3} = \frac{4}{12}$. Le plus simple est de prendre 6 parts. "
  "Avec 5 parts, on a ajouté les dénominateurs (2 + 3) : avec des cinquièmes, on ne peut pas faire exactement une moitié. "
  "Avec 3 parts (des tiers), on ne peut pas faire exactement une moitié. "
  "Avec 8 parts (des huitièmes), on fait une moitié (4 huitièmes), mais pas exactement un tiers.")
Q("f1-08", 1, "fop", r"Pour calculer $\frac{3}{4} + \frac{1}{6}$, on écrit les deux fractions en douzièmes. Quelle écriture est juste ?",
  r"$\frac{9}{12} + \frac{2}{12}$", [r"$\frac{3}{12} + \frac{1}{12}$", r"$\frac{9}{12} + \frac{1}{12}$", r"$\frac{11}{12} + \frac{7}{12}$"],
  r"De 4 à 12, on multiplie par 3. On fait pareil en haut : $\frac{3}{4} = \frac{9}{12}$. "
  r"De 6 à 12, on multiplie par 2 : $\frac{1}{6} = \frac{2}{12}$. "
  r"« $\frac{3}{12} + \frac{1}{12}$ » change les dénominateurs mais oublie de multiplier les numérateurs : $\frac{3}{12}$ est bien plus petit que $\frac{3}{4}$. "
  r"« $\frac{9}{12} + \frac{1}{12}$ » multiplie le premier numérateur, mais oublie le second (1 × 2 = 2). "
  r"« $\frac{11}{12} + \frac{7}{12}$ » ajoute le même nombre en haut et en bas (3 + 8 et 4 + 8, puis 1 + 6 et 6 + 6) : cela ne donne pas une fraction égale.",
  place=1)

Q("f2-07", 2, "fop", r"Calcule $\frac{1}{2} + \frac{1}{3}$.",
  r"$\frac{5}{6}$", [r"$\frac{2}{5}$", r"$\frac{2}{6}$", r"$\frac{1}{6}$"],
  r"Une moitié, c'est 3 sixièmes : $\frac{1}{2} = \frac{3}{6}$. Un tiers, c'est 2 sixièmes : $\frac{1}{3} = \frac{2}{6}$. "
  r"Donc $\frac{3}{6} + \frac{2}{6} = \frac{5}{6}$. "
  r"$\frac{2}{5}$ ajoute les numérateurs et les dénominateurs : il est plus petit que $\frac{1}{2}$, alors qu'on a ajouté quelque chose à $\frac{1}{2}$. "
  r"$\frac{2}{6}$ prend le bon dénominateur, mais oublie de multiplier les numérateurs (1 + 1) : c'est autant que $\frac{1}{3}$ tout seul. "
  r"$\frac{1}{6}$ multiplie les deux fractions au lieu de les ajouter.")
Q("f2-08", 2, "fop", r"Calcule $\frac{5}{6} - \frac{1}{4}$.",
  r"$\frac{7}{12}$", [r"$\frac{4}{2}$", r"$\frac{4}{12}$", r"$\frac{4}{10}$"],
  r"12 est dans la table de 6 et dans la table de 4. $\frac{5}{6} = \frac{10}{12}$ (× 2 en haut et en bas) et "
  r"$\frac{1}{4} = \frac{3}{12}$ (× 3 en haut et en bas). Donc $\frac{10}{12} - \frac{3}{12} = \frac{7}{12}$. "
  r"$\frac{4}{2}$ soustrait les numérateurs et les dénominateurs : il vaut 2, plus que $\frac{5}{6}$ du départ. Impossible après une soustraction. "
  r"$\frac{4}{12}$ prend le bon dénominateur, mais oublie de multiplier les numérateurs (5 − 1). "
  r"$\frac{4}{10}$ prend 10 = 6 + 4 comme dénominateur commun et soustrait les numérateurs sans les changer (5 − 1) : 10 n'est même pas dans la table de 6. Il faut un nombre des deux tables.",
  place=1)
Q("f2-09", 2, "fop", r"Calcule $\frac{2}{3} + \frac{1}{5}$.",
  r"$\frac{13}{15}$", [r"$\frac{3}{8}$", r"$\frac{3}{15}$", r"$\frac{11}{15}$"],
  r"15 est dans la table de 3 et dans la table de 5. $\frac{2}{3} = \frac{10}{15}$ (× 5 en haut et en bas) et "
  r"$\frac{1}{5} = \frac{3}{15}$ (× 3 en haut et en bas). Donc $\frac{10}{15} + \frac{3}{15} = \frac{13}{15}$. "
  r"$\frac{3}{8}$ ajoute les numérateurs et les dénominateurs : il est plus petit que $\frac{2}{3}$, impossible quand on ajoute. "
  r"$\frac{3}{15}$ oublie de multiplier les numérateurs (2 + 1). "
  r"$\frac{11}{15}$ multiplie le premier numérateur, mais garde le 1 de $\frac{1}{5}$ : il fallait 1 × 3 = 3.")

Q("p3-04", 3, "pbf", r"Pour une pâte à crêpes, Maël verse $\frac{1}{2}$ litre de lait, puis encore $\frac{1}{5}$ de litre. "
  "Combien de lait a-t-il versé en tout ?",
  r"$\frac{7}{10}$ L", [r"$\frac{2}{7}$ L", r"$\frac{2}{10}$ L", r"$\frac{1}{10}$ L"],
  r"On compte en dixièmes de litre : $\frac{1}{2} = \frac{5}{10}$ et $\frac{1}{5} = \frac{2}{10}$. "
  r"Donc $\frac{5}{10} + \frac{2}{10} = \frac{7}{10}$ L. Vérifie avec les décimaux : 0,5 L + 0,2 L = 0,7 L. "
  r"$\frac{2}{7}$ L ajoute les numérateurs et les dénominateurs : c'est moins que le premier demi-litre. "
  r"$\frac{2}{10}$ L oublie de multiplier les numérateurs : c'est seulement le deuxième versement ($\frac{2}{10} = \frac{1}{5}$). "
  r"$\frac{1}{10}$ L multiplie les deux fractions au lieu de les ajouter.",
  place=2)
Q("p3-05", 3, "pbf", r"Mercredi, Inès lit pendant $\frac{1}{4}$ d'heure, puis joue du piano pendant $\frac{1}{3}$ d'heure. "
  "Combien de temps cela fait-il en tout, en fraction d'heure ?",
  r"$\frac{7}{12}$ d'heure", [r"$\frac{2}{7}$ d'heure", r"$\frac{2}{12}$ d'heure", r"$\frac{1}{12}$ d'heure"],
  r"12 est dans la table de 4 et dans la table de 3 : $\frac{1}{4} = \frac{3}{12}$ et $\frac{1}{3} = \frac{4}{12}$. "
  r"En tout : $\frac{3}{12} + \frac{4}{12} = \frac{7}{12}$ d'heure. "
  r"Vérifie en minutes : 15 min + 20 min = 35 min, et $\frac{7}{12}$ d'heure = $60 \div 12 \times 7 = 35$ min. "
  r"$\frac{2}{7}$ ajoute les numérateurs et les dénominateurs : un peu plus de 17 min, moins que les 20 min de piano. "
  r"$\frac{2}{12}$ oublie de multiplier les numérateurs : 10 min seulement. "
  r"$\frac{1}{12}$ multiplie les deux fractions : 5 min.",
  place=1)
Q("p3-06", 3, "pbf", r"Au goûter, Lou mange $\frac{1}{3}$ d'une tarte et Nils en mange $\frac{2}{5}$. Quelle fraction de la tarte reste-t-il ?",
  r"$\frac{4}{15}$", [r"$\frac{11}{15}$", r"$\frac{5}{8}$", r"$\frac{12}{15}$"],
  r"On compte en quinzièmes (15 est dans la table de 3 et dans la table de 5) : $\frac{1}{3} = \frac{5}{15}$ et $\frac{2}{5} = \frac{6}{15}$. "
  r"Ils mangent $\frac{5}{15} + \frac{6}{15} = \frac{11}{15}$. Il reste $\frac{15}{15} - \frac{11}{15} = \frac{4}{15}$. "
  r"$\frac{11}{15}$ est la part mangée, pas la part qui reste. "
  r"$\frac{5}{8}$ ajoute les numérateurs et les dénominateurs (1 + 2 et 3 + 5 donnent $\frac{3}{8}$), puis calcule $1 - \frac{3}{8}$. "
  r"$\frac{12}{15}$ oublie de multiplier les numérateurs : on croit qu'ils ont mangé $\frac{3}{15}$, c'est-à-dire $\frac{1}{5}$, "
  r"moins que la part de Lou toute seule.")

# ---------------------------------------------------------------------------
# Fiches méthode (8)
# ---------------------------------------------------------------------------
SECTIONS = [
    ("r-sens", "1. C'est quoi, une fraction ?", "1. C'est quoi, une fraction ?", r"""
- $\frac{3}{8}$ : le **dénominateur** (en bas, 8) dit en combien de parts égales on coupe. Le **numérateur** (en haut, 3) dit combien de parts on prend.
- **Partage** : une pizza coupée en 8 parts égales, j'en mange 3 : j'ai mangé $\frac{3}{8}$ de la pizza.
- **Quotient** : $\frac{3}{4}$, c'est aussi $3 \div 4 = 0{,}75$. Partager 3 pizzas entre 4 amis donne $\frac{3}{4}$ de pizza chacun.
- $\frac{3}{4}$ est le nombre qui, multiplié par 4, donne 3 : $4 \times \frac{3}{4} = 3$.
- Une fraction peut être un **entier** ($\frac{12}{4} = 3$), un **décimal** ($\frac{12}{5} = 2{,}4$) ou **ni l'un ni l'autre** ($\frac{1}{3} = 0{,}333\ldots$).

| Fraction | $\frac{1}{4}$ | $\frac{1}{2}$ | $\frac{3}{4}$ | $\frac{3}{2}$ | $\frac{5}{2}$ |
|---|---|---|---|---|---|
| Décimal | 0,25 | 0,5 | 0,75 | 1,5 | 2,5 |

> Astuce : pense à l'argent. Un quart d'euro = 25 centimes = 0,25 €.
"""),
    ("r-quantite", "2. Fraction d'une quantité", "2. Prendre une fraction d'une quantité", r"""
- $\frac{3}{4}$ de 24 billes : je **divise** par le dénominateur, puis je **multiplie** par le numérateur.
  $24 \div 4 = 6$ (un quart), puis $6 \times 3 = 18$ (trois quarts).
- La moitié = $\frac{1}{2}$ ; le tiers = $\frac{1}{3}$ ; le quart = $\frac{1}{4}$.
- Avec les heures : 1 h = 60 min. $\frac{3}{4}$ d'heure = $60 \div 4 \times 3 = 45$ min.
- **Pourcentages** : 50 % = la moitié ; 25 % = le quart ; 10 % = le dixième ; 75 % = les trois quarts.
  25 % de 40 enfants : $40 \div 4 = 10$ enfants.
- **Écrire une part en pourcentage** : 7 tirs réussis sur 10 = $\frac{7}{10} = \frac{70}{100}$ = 70 %.

> Piège : $\frac{3}{4}$ de 24, ce n'est pas 24 − 3. On partage d'abord.
"""),
    ("r-egales", "3. Comparer des fractions", "3. Fractions égales, comparer, demi-droite", r"""
- **Fractions égales** : on multiplie (ou on divise) le haut **et** le bas par le même nombre.
  $\frac{1}{2} = \frac{2}{4} = \frac{5}{10}$ ; $\frac{3}{5} = \frac{12}{20}$ (× 4 en haut et en bas).
- On n'**ajoute** jamais le même nombre en haut et en bas : $\frac{1}{2}$ n'est pas égal à $\frac{2}{3}$.
- **Comparer à 1** : numérateur plus petit → moins que 1 ($\frac{3}{4}$) ; égal → 1 ($\frac{4}{4}$) ; plus grand → plus que 1 ($\frac{7}{4}$).
- **Même numérateur** : la plus grande fraction a le plus petit dénominateur (les parts sont plus grandes). $\frac{5}{6} > \frac{5}{9}$.
- **Même dénominateur** : on compare les numérateurs. $\frac{5}{6} > \frac{4}{6}$.
- **Demi-droite graduée** : si l'unité (de 0 à 1) est coupée en 3 parts égales, une graduation vaut $\frac{1}{3}$. Le point à la 5e graduation a pour abscisse $\frac{5}{3}$.
- $\frac{11}{4} = \frac{8}{4} + \frac{3}{4} = 2 + \frac{3}{4}$ : le point est entre 2 et 3.
"""),
    ("r-calculs-fractions", "4. Calculer avec des fractions", "4. Ajouter, soustraire des fractions, multiplier par un entier", r"""
**Même dénominateur** : on ajoute les numérateurs, on garde le dénominateur.

$$\frac{1}{4} + \frac{2}{4} = \frac{3}{4}$$

**Dénominateurs différents** : on écrit d'abord les fractions avec le même dénominateur.

$$\frac{1}{2} + \frac{1}{4} = \frac{2}{4} + \frac{1}{4} = \frac{3}{4}$$

$$\frac{2}{3} + \frac{1}{6} = \frac{4}{6} + \frac{1}{6} = \frac{5}{6}$$

**Aucun dénominateur n'est dans la table de l'autre** (par exemple 2 et 3) : on cherche des parts qui servent aux deux fractions.

- **Avec une bande** : dessine une bande de papier, c'est l'unité. Pour $\frac{1}{2}$, il faudrait la couper en 2 ; pour $\frac{1}{3}$, en 3.
- Coupe-la plutôt en **6** parts égales (6 est dans la table de 2 et dans la table de 3).
- La moitié de la bande, c'est 3 parts sur 6. Le tiers de la bande, c'est 2 parts sur 6.
- Mets-les bout à bout : 3 parts + 2 parts = 5 parts sur 6.

$$\frac{1}{2} + \frac{1}{3} = \frac{3}{6} + \frac{2}{6} = \frac{5}{6}$$

- **Trouver le dénominateur commun** : récite la table du plus grand dénominateur et arrête-toi au premier nombre qui est aussi dans l'autre table. Pour 4 et 3 : 4 (pas dans la table de 3), 8 (non plus), 12 (oui).
- **Changer de dénominateur** : ce qu'on fait en bas, on le fait aussi en haut. $\frac{3}{4} = \frac{9}{12}$ : on multiplie par 3 en haut et en bas. $\frac{2}{3} = \frac{8}{12}$ : on multiplie par 4.

$$\frac{3}{4} - \frac{2}{3} = \frac{9}{12} - \frac{8}{12} = \frac{1}{12}$$

- **Vérifie** : quand on ajoute, le résultat est plus grand que chaque fraction de départ. $\frac{1}{2} + \frac{1}{3}$ ne peut pas valoir $\frac{2}{5}$, qui est plus petit que $\frac{1}{2}$.

**Soustraire** : pareil.

$$1 - \frac{1}{4} = \frac{4}{4} - \frac{1}{4} = \frac{3}{4}$$

**Entier × fraction** : on multiplie seulement le numérateur.

$$3 \times \frac{2}{7} = \frac{6}{7}$$

| Piège | Juste |
|---|---|
| $\frac{1}{4} + \frac{1}{4} = \frac{2}{8}$ | $\frac{2}{4} = \frac{1}{2}$ |
| $3 \times \frac{2}{7} = \frac{6}{21}$ | $\frac{6}{7}$ |
| $\frac{1}{2} + \frac{1}{3} = \frac{2}{5}$ | $\frac{5}{6}$ |
| $\frac{1}{2} = \frac{1}{6}$ | $\frac{1}{2} = \frac{3}{6}$ |
"""),
    ("r-decimaux", "5. Les nombres décimaux", "5. Écrire un nombre décimal", r"""
| Rang | Chiffre de 652,371 |
|---|---|
| centaines | 6 |
| dizaines | 5 |
| unités | 2 |
| **virgule** | , |
| dixièmes | 3 |
| centièmes | 7 |
| millièmes | 1 |

- Dans 652,371 : 3 est le chiffre des **dixièmes**, 7 celui des **centièmes**, 1 celui des **millièmes**.
- Attention : **centaines** (avant la virgule) et **centièmes** (après) ne sont pas la même chose.
- $\frac{1}{10} = 0{,}1$ ; $\frac{1}{100} = 0{,}01$ ; $\frac{1}{1\,000} = 0{,}001$.
- 1 unité = 10 dixièmes = 100 centièmes = 1 000 millièmes.
- **Fractions décimales** : 2,35 s'écrit aussi de ces façons :

$$2{,}35 = \frac{235}{100} = 2 + \frac{35}{100} = 2 + \frac{3}{10} + \frac{5}{100}$$

- Un zéro à la fin de la partie décimale ne change rien : 3,6 = 3,60. Un zéro au milieu change tout : 3,06 ≠ 3,6.
"""),
    ("r-comparer", "6. Comparer, ranger, arrondir", "6. Comparer, ranger, encadrer, arrondir", r"""
- **Comparer** : d'abord la partie entière, puis les dixièmes, puis les centièmes…
- **Astuce** : écris les nombres avec autant de chiffres après la virgule. 2,4 et 2,38 → 2,40 et 2,38. Donc 2,38 < 2,4.
- Plus de chiffres ne veut pas dire plus grand : 0,698 < 0,7.
- **Croissant** : du plus petit au plus grand. **Décroissant** : du plus grand au plus petit.
- **Encadrer** 5,862 : à l'unité, 5 < 5,862 < 6 ; au dixième, 5,8 < 5,862 < 5,9.
- **Intercaler** : entre 4,5 et 4,6, il y a 4,53 (et beaucoup d'autres).
- **Arrondir** au dixième : on regarde le chiffre juste après (les centièmes). Si c'est 0, 1, 2, 3 ou 4, on garde ; si c'est 5, 6, 7, 8 ou 9, on monte. 12,68 → 12,7.
- Couper sans regarder le chiffre suivant n'est pas arrondir : 12,68 coupé au dixième donne 12,6, mais l'arrondi est 12,7.
- $\frac{1}{3} = 0{,}333\ldots$ : arrondi au centième, 0,33.
- **Demi-droite graduée** : si l'intervalle de 2 à 3 est coupé en 10 parts égales, une graduation vaut 0,1.
"""),
    ("r-operations", "7. Calculer avec des décimaux", "7. Calculer avec des nombres décimaux", r"""
- **Additionner, soustraire** : on aligne les virgules. On complète avec des zéros : 5 − 0,4 = 5,0 − 0,4 = 4,6.
- **× 10, × 100, × 1 000** : chaque chiffre prend une valeur 10, 100, 1 000 fois plus grande. 3,6 × 10 = 36.
- **÷ 10, ÷ 100, ÷ 1 000** : chaque chiffre prend une valeur 10, 100, 1 000 fois plus petite. 45 ÷ 100 = 0,45.
- **× 0,1** = ÷ 10 ; **× 0,01** = ÷ 100 ; **× 0,001** = ÷ 1 000.
- **Multiplier deux décimaux** : on calcule sans les virgules, puis on met autant de chiffres après la virgule qu'il y en a en tout dans les deux nombres.
  $0{,}3 \times 0{,}2$ : $3 \times 2 = 6$, deux chiffres après la virgule → 0,06.
- **Ordre de grandeur** : on arrondit pour vérifier. $4{,}9 \times 20{,}3 \approx 5 \times 20 = 100$.
- **Division** : 7,2 ÷ 3 = 2,4. Vérifie : 2,4 × 3 = 7,2.
- **Division euclidienne** : 50 = 6 × 8 + 2. Le reste (2) est toujours plus petit que le diviseur (6).
"""),
    ("r-problemes", "8. Calcul mental et problèmes", "8. Calcul mental et problèmes", r"""
**Calcul mental**
- Multiplier par 0,5, c'est prendre la moitié : 14 × 0,5 = 7.
- Multiplier par 0,25, c'est prendre le quart : 0,25 × 8 = 2.
- Regrouper : 2,5 × 3,7 × 4 = (2,5 × 4) × 3,7 = 10 × 3,7 = 37.
- Compléter à l'unité : 0,75 + 0,25 = 1 ; 6 − 2,75 = 6 − 3 + 0,25 = 3,25.

**Résoudre un problème**
1. Je lis l'énoncé deux fois. Je repère la question.
2. Je cherche : addition, soustraction, multiplication, division, fraction ?
3. Je calcule, en écrivant chaque étape.
4. Je vérifie : l'**unité** (€, m, L…), l'**ordre de grandeur**, et si la réponse a du sens.

| Exemple | Méthode |
|---|---|
| 75 élèves, minibus de 8 places | 75 = 8 × 9 + 3 → il faut 10 minibus |
| 4 personnes → 0,5 L ; 6 personnes ? | 6 = 4 + 2 → 0,5 + 0,25 = 0,75 L |
| 36 €, il dépense le tiers | 36 ÷ 3 = 12 € dépensés |

> Ici, les options aident à repérer ses erreurs. Cherche ta réponse **avant** de les lire.
"""),
]


def construire() -> dict:
    sections = [{"id": i, "nav": n, "titre": t, "format": "markdown", "contenu": typo(c.strip())}
                for i, n, t, c in SECTIONS]
    return {
        "format": "partiel-pret/pack@1",
        "titre": "6e — Fractions et nombres décimaux : 96 questions corrigées",
        "sous_titre": "Fractions, nombres décimaux, calculs et petits problèmes de la vie de tous les jours : "
                      "8 fiches méthode et 96 questions, chaque erreur expliquée.",
        "matiere": "Maths",
        "niveau_etudes": "6e",
        "niveau_scolaire": "6e",
        "etiquette": "Maths 6e · Fractions et décimaux",
        "type_source": "programme",
        "resume": {"sections": sections},
        "niveaux": ["Je reconnais", "Je comprends", "Je calcule", "Problèmes et défis"],
        "questions": sorted(QUESTIONS, key=lambda q: q["niveau"]),  # ajouts du 23/12 rangés dans leur niveau
        "meta": {
            "client": "",
            "date": "2026-12-23",
            "version": "1",
            "document_source": "programme de mathématiques du cycle 3 (BO n° 16 du 17/04/2025), "
                               "appliqué en 6e depuis la rentrée 2025 : « Les nombres entiers et décimaux », « Les fractions »",
            "licence": "Usage personnel et familial. Reproduction et revente interdites.",
        },
    }


if __name__ == "__main__":
    pack = construire()
    ids = [q["id"] for q in QUESTIONS]
    assert len(ids) == len(set(ids)), "identifiants en double"
    (ICI / "pack.json").write_text(json.dumps(pack, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    from collections import Counter
    print(f"pack.json : {len(QUESTIONS)} questions, par niveau {dict(sorted(Counter(q['niveau'] for q in QUESTIONS).items()))}, "
          f"trèfles {sum(q['multi'] for q in QUESTIONS)}")
