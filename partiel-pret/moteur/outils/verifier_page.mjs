// Vérification de bout en bout d'une page générée, dans Chromium (Playwright).
// Usage : node outils/verifier_page.mjs exemples/demo.html captures/ [hors-ligne]
// « hors-ligne » : toute requête réseau est bloquée (vérifie le mode autonome, sans CDN).
// Répond à 3 questions (juste, faux, juste), vérifie score, mode erreurs, sauvegarde locale,
// clavier, onglet Résumé, rendu KaTeX, absence d'erreur console ; prend des captures.
// Puis : partiel blanc chronométré (horloge accélérée page.clock), version imprimable
// (emulateMedia print + page.pdf → impression.pdf), accessibilité (focus visible, texte ≥ 13 px,
// 390 px sans débordement sur chaque vue ; 1.6 : figures nommées, dans l'écran à 390 px, texte ≥ 13 px, contrastes ; 1.4 : nom accessible de chaque option y compris les formules seules,
// titre de question, focus après Valider / Suivante / début d'épreuve, annonces, touches 1 à 6 désactivables,
// thème sombre, zoom 200 % et 320 px).
// axe-core (facultatif) : si `AXE_CORE=/chemin/axe.min.js` ou si `axe-core` se trouve depuis le dossier courant,
// passage axe (WCAG 2.2 A/AA + bonnes pratiques) sur chaque vue, thèmes clair et sombre ; sinon sauté.
import { createRequire } from 'node:module';
import { readFileSync, mkdirSync, existsSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const [, , pageArg = 'exemples/demo.html', capturesArg = 'captures', mode = ''] = process.argv;
const horsLigne = mode === 'hors-ligne';
const fichier = resolve(pageArg);
const captures = resolve(capturesArg);
mkdirSync(captures, { recursive: true });

// Les bonnes réponses sont lues dans le fichier lui-même (bloc « const D=… »).
const html = readFileSync(fichier, 'utf8');
const D = JSON.parse(html.match(/const D=(\{.*?\});\n/s)[1]);
// Nombre de formules attendues dans le résumé : lu dans le HTML source (marche pour tout pack).
const resumeSource = (html.match(/<div class="wrap" id="resume">([\s\S]*?)<\/div><\/section>/) || ['', ''])[1];
const formulesResume = (resumeSource.replace(/\\\$/g, '').match(/\$/g) || []).length > 0;

// axe-core facultatif : jamais obligatoire pour les tests.
const cheminAxe = (() => {
  if (process.env.AXE_CORE && existsSync(process.env.AXE_CORE)) return process.env.AXE_CORE;
  for (const base of [join(process.cwd(), 'x.js'), import.meta.url]) { try { return createRequire(base).resolve('axe-core/axe.min.js'); } catch { /* absent */ } }
  return null;
})();
const AXE = cheminAxe ? readFileSync(cheminAxe, 'utf8') : null;
const AXE_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'];
async function passageAxe(page, vue) {
  if (!AXE) return;
  if (!(await page.evaluate(() => typeof window.axe === 'object'))) await page.evaluate(AXE);
  const r = await page.evaluate(t => window.axe.run(document, { runOnly: { type: 'tag', values: t } }), AXE_TAGS);
  ok(r.violations.length === 0, `axe-core, ${vue} : aucune violation` + (r.violations.length ? ' : ' + r.violations.map(v => `${v.id} [${v.impact}] ×${v.nodes.length} (${v.nodes[0].target.join(' ')})`).join(' | ') : ''));
}

const verifs = [];
// 1.5 : nom de l'épreuve chronométrée (« Partiel blanc », « Entraînement chronométré » ou meta.libelle_examen), échappé.
const brut = t => String(t ?? '').replace(/&(amp|lt|gt|quot|#x27);/g, (m, e) => ({ amp: '&', lt: '<', gt: '>', quot: '"', '#x27': "'" })[e]);
const EX = Object.fromEntries(Object.entries(D.ex || { nom: 'Partiel blanc', commence: 'Partiel blanc commencé', resultat: 'Résultat du partiel blanc' }).map(([k, v]) => [k, brut(v)]));
const GR = Array.isArray(D.gr) && D.gr.length ? D.gr : null;
const ok = (cond, msg) => { verifs.push([!!cond, msg]); if (!cond) console.error('ÉCHEC : ' + msg); };

const proxy = process.env.HTTPS_PROXY && !horsLigne ? { server: process.env.HTTPS_PROXY } : undefined;
const navigateur = await chromium.launch({ proxy });
const erreursConsole = [];
const requetesReseau = [];

async function nouvellePage(contexte, avant) {
  const page = await contexte.newPage();
  if (avant) await avant(page);
  await page.route(/^https?:/, r => { requetesReseau.push(r.request().url()); return horsLigne ? r.abort() : r.continue(); });
  page.on('console', m => { if (m.type() === 'error') erreursConsole.push(m.text()); });
  page.on('pageerror', e => erreursConsole.push(String(e)));
  await page.goto(pathToFileURL(fichier).href, { waitUntil: 'networkidle' });
  return page;
}

async function repondre(page, juste) {
  const i = await page.evaluate(() => +document.querySelector('.map button.cur').dataset.q);
  const q = D.qs[i];
  const choix = juste ? q.a : [[...q.o.keys()].find(k => !q.a.includes(k))];
  for (const o of choix) await page.click(`#card .opt[data-o="${o}"]`);
  await page.click('#check');
  return i;
}

const score = page => page.$eval('#score', e => e.textContent.trim());
// Score « x/ n points » (1.2, points partiels des ☘) ou « x/ n justes » (pages d'avant).
const scoreEst = (s, x, n) => new RegExp(`^${x}\\/ ${n} (justes|points?)\\b`).test(s);

// Tab sur toute la vue (au plus max arrêts) : chaque élément focalisé doit avoir un contour ≥ 2 px et un
// contraste ≥ 3:1 avec le fond sur lequel le contour est dessiné (WCAG 1.4.11). Renvoie les fautifs.
async function parcoursFocus(page, max = 150) {
  await page.evaluate(() => { document.activeElement?.blur(); window.__vus = new WeakSet(); });
  const mauvais = [];
  let n = 0, corps = 0;
  for (; n < max; n++) {
    await page.keyboard.press('Tab');
    const f = await page.evaluate(() => {
      const a = document.activeElement;
      // <body> : le focus est sorti de la page (barre du navigateur), ignoré ; élément déjà vu : tour complet.
      if (!a || a === document.body) return { etape: 'corps' };
      if (window.__vus.has(a)) return { etape: 'fin' };
      window.__vus.add(a);
      const s = getComputedStyle(a), rgb = c => (c.match(/[\d.]+/g) || []).map(Number);
      const lum = ([r, g, b]) => [r, g, b].map(v => (v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)
        .reduce((t, v, k) => t + v * [0.2126, 0.7152, 0.0722][k], 0);
      let e = parseFloat(s.outlineOffset) < 0 ? a : a.parentElement, fond = null;
      for (; e && !fond; e = e.parentElement) { const c = rgb(getComputedStyle(e).backgroundColor); if (c.length === 3 || c[3] > 0.5) fond = c; }
      if (!fond) { const c = rgb(getComputedStyle(document.documentElement).backgroundColor); fond = c.length === 3 || c[3] > 0 ? c : [255, 255, 255]; }
      const l1 = lum(rgb(s.outlineColor)), l2 = lum(fond), contraste = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
      return { etape: 'ok', nom: (a.id ? '#' + a.id : a.tagName.toLowerCase() + '.' + a.className) + ' « ' + a.textContent.trim().slice(0, 12) + ' »',
               ok: s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) >= 2 && contraste >= 3,
               detail: `${s.outlineWidth}, contraste ${Math.round(contraste * 10) / 10}` };
    });
    if (f.etape === 'fin') break;
    if (f.etape === 'corps') { if (++corps > 2) break; n--; continue; }
    if (!f.ok) mauvais.push(`${f.nom} (${f.detail})`);
  }
  return { n, mauvais };
}

// Éléments qui dépassent à droite de l'écran (hors conteneurs défilants et formules).
const debordements = page => page.evaluate(() => {
  const W = document.documentElement.clientWidth, out = [];
  for (const el of document.querySelectorAll('body *')) {
    if (!el.getClientRects().length || el.closest('.katex')) continue;
    const r = el.getBoundingClientRect();
    if (r.right <= W + 1 || r.width === 0) continue;
    let p = el.parentElement, defile = false;
    while (p && p !== document.body) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden') { defile = true; break; } p = p.parentElement; }
    if (!defile) out.push(`${el.tagName.toLowerCase()}${el.id ? '#' + el.id : ''}.${el.className} (${Math.round(r.right)} px)`);
  }
  return out.slice(0, 5);
});
// Texte visible écrit en moins de 13 px (indices et exposants des formules KaTeX exclus).
const petitsTextes = page => page.evaluate(() => {
  const out = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) {
    const n = w.currentNode, el = n.parentElement;
    if (!n.textContent.trim() || !el || el.closest('.katex') || !el.getClientRects().length) continue;
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs < 12.95) out.push(`${el.tagName.toLowerCase()}.${el.className} ${fs}px « ${n.textContent.trim().slice(0, 20)} »`);
  }
  return out.slice(0, 5);
});
// Figures (1.6) : SVG écrit par le moteur. Nom (alt), rôle, dessin caché aux lecteurs d'écran, largeur, taille réelle
// du texte (14,5 unités du viewBox × échelle d'affichage).
const examinerFigures = (p, sel) => p.$$eval(sel, l => l.filter(s => s.getClientRects().length).map(s => {
  const r = s.getBoundingClientRect(), vb = s.viewBox.baseVal;
  return { nom: s.getAttribute('aria-label') || '', role: s.getAttribute('role'), titre: s.querySelector('title')?.textContent || '',
           cache: s.querySelector(':scope > g')?.getAttribute('aria-hidden'), droite: r.right, W: document.documentElement.clientWidth,
           fs: vb && vb.width ? 14.5 * r.width / vb.width : 0 }; }));
// Contraste des tracés (≥ 3:1, WCAG 1.4.11) et des textes (≥ 4,5:1) des figures avec le fond de la figure.
const contrastesFigures = p => p.evaluate(() => {
  const rgb = c => (c.match(/[\d.]+/g) || []).map(Number);
  const lum = ([r, g, b]) => [r, g, b].map(v => (v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4).reduce((t, v, k) => t + v * [0.2126, 0.7152, 0.0722][k], 0);
  const cr = (a, b) => { const l1 = lum(rgb(a)), l2 = lum(rgb(b)); return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05); };
  const out = [];
  for (const s of document.querySelectorAll('.pp-fig svg')) {
    if (!s.getClientRects().length) continue;
    const fond = getComputedStyle(s).backgroundColor;
    for (const e of s.querySelectorAll('text, .pp-c1, .pp-c2, .pp-c3, .pp-c4, .pp-barre, .pp-t, .pp-poly, .pp-boite, .pp-pt, .pp-seg, .pp-mq')) {
      const st = getComputedStyle(e), texte = e.tagName === 'text', c = cr(texte || e.matches('.pp-barre, .pp-pt') ? st.fill : st.stroke, fond);
      if (c < (texte ? 4.5 : 3)) out.push(`${e.tagName}.${e.getAttribute('class')} ${c.toFixed(1)}:1`);
    }
  }
  return [...new Set(out)].slice(0, 5);
});
// Partiel blanc : position → indice de la question du pack (attribut data-i de la carte).
async function xrepondre(page, juste) {
  const i = +(await page.getAttribute('#x-card', 'data-i'));
  const q = D.qs[i];
  const choix = juste ? q.a : [[...q.o.keys()].find(k => !q.a.includes(k))];
  for (const o of choix) await page.click(`#x-card .opt[data-xo="${o}"]`);
  return i;
}

try {
  const contexte = await navigateur.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1, offline: horsLigne });
  let page = await nouvellePage(contexte);

  ok(await page.locator('#card .katex').count() > 0 || await page.locator('#card .qtext').count() > 0, 'carte de question affichée');
  ok(await page.locator('.map button').count() === D.qs.length, `carte des questions : ${D.qs.length} boutons`);

  await repondre(page, true);
  ok(await page.locator('.verdict.ok').count() === 1, 'Q1 juste → verdict « Bonne réponse »');
  ok(scoreEst(await score(page), 1, 1), 'score 1/1 après Q1 : ' + await score(page));
  await page.click('#next');
  await repondre(page, false);
  ok(await page.locator('.verdict.ko').count() === 1, 'Q2 fausse → verdict « Mauvaise réponse »');
  ok(await page.locator('.verdict small').innerText().then(t => t.startsWith(D.src)), 'la correction cite sa source');
  await page.screenshot({ path: `${captures}/1-qcm-correction.png` });
  await page.click('#next');
  await repondre(page, true);
  const s3 = await score(page);
  ok(scoreEst(s3, 2, 3), 'score 2/3 après 3 réponses : ' + s3);
  ok((await page.locator('.map button.ok').count()) === 2 && (await page.locator('.map button.ko').count()) === 1,
     'carte : 2 vertes, 1 rouge');

  // Mode « revoir mes erreurs »
  await page.click('#errs');
  ok((await page.locator('#card .meta').innerText()).includes('Erreur 1 sur 1'), 'mode erreurs : « Erreur 1 sur 1 »');
  ok(await page.locator('.map button').count() === 1, 'mode erreurs : une seule question sur la carte');
  ok(await page.locator('#retry').count() === 1, 'mode erreurs : bouton Réessayer');
  await page.screenshot({ path: `${captures}/2-mode-erreurs.png` });
  await page.click('#errs');

  // Sauvegarde locale : après rechargement, la progression est là, sous la clé du pack.
  const cles = await page.evaluate(() => Object.keys(localStorage));
  ok(cles.includes(D.key), 'localStorage utilise la clé propre au pack : ' + D.key);
  await page.reload({ waitUntil: 'networkidle' });
  ok(scoreEst(await score(page), 2, 3), 'progression conservée après rechargement');

  // Clavier : touche 1 puis Entrée sur une question non répondue.
  const repondues = await page.evaluate(k => Object.keys(JSON.parse(localStorage.getItem(k)).ans).map(Number), D.key);
  const libre = D.qs.findIndex((q, i) => !repondues.includes(i) && !q.m);
  if (libre >= 0) {
    await page.click(`.map button[data-q="${libre}"]`);
    await page.evaluate(() => document.activeElement?.blur());
    await page.keyboard.press('1');
    await page.keyboard.press('Enter');
    ok(/\/ 4 (justes|points)/.test(await score(page)), 'clavier : 1 puis Entrée valide une 4e réponse');
  }

  // Points partiels (☘, barème « partiel ») : une seule des k bonnes cases cochée → 1/k point.
  const repondues2 = await page.evaluate(k => Object.keys(JSON.parse(localStorage.getItem(k)).ans).map(Number), D.key);
  const qp = D.qs.findIndex((q, i) => q.m && q.a.length >= 2 && q.a.length < q.o.length && !repondues2.includes(i));
  if ((D.bm || 'partiel') === 'partiel' && qp >= 0) {
    const avantPts = parseFloat((await score(page)).replace(',', '.'));
    await page.click(`.map button[data-q="${qp}"]`);
    await page.click(`#card .opt[data-o="${D.qs[qp].a[0]}"]`);
    await page.click('#check');
    const k = D.qs[qp].a.length, attendu = String(Math.round(100 / k) / 100).replace('.', ',');
    ok((await page.textContent('#card .verdict strong')).includes(`${attendu} point sur 1`), `☘ points partiels : 1 bonne case sur ${k} → ${attendu} point (verdict)`);
    const apresPts = parseFloat((await score(page)).replace(',', '.'));
    ok(Math.abs(apresPts - avantPts - 1 / k) < 0.011, `☘ points partiels comptés dans le score (${avantPts} → ${apresPts})`);
    ok((await page.textContent('#bareme')).includes('1/k'), 'barème des ☘ affiché sous la carte');
  } else if ((D.bm || 'partiel') === 'partiel') ok(true, 'points partiels : aucune ☘ à plusieurs réponses dans ce pack');
  else ok((await page.textContent('#bareme')).includes('tout ou rien') || (await page.textContent('#bareme')).includes('elles seules'), 'barème « tout ou rien » affiché');

  // Onglet Résumé + KaTeX
  await page.click('#nav-resume');
  await page.waitForTimeout(200);
  ok(await page.locator('#v-resume').isVisible(), 'onglet Résumé visible');
  ok(await page.locator('#v-qcm').isHidden(), 'QCM masqué pendant le résumé');
  const nbKatex = await page.locator('#resume .katex').count();
  ok(!formulesResume || nbKatex > 0, `KaTeX rendu dans le résumé (${nbKatex} formules)`);
  // Sections lues dans la page (aucune dépendance à un pack précis) : chacune a un titre et un lien.
  const sections = await page.$$eval('#resume section[id]', l => l.map(s => s.id));
  ok(sections.length > 0, `résumé : ${sections.length} section(s)`);
  const liens = await page.$$eval('.secnav [data-go]', l => l.map(a => a.dataset.go));
  ok(sections.every(id => liens.includes(id)), 'résumé : un lien de navigation par section');
  ok(await page.locator('.katex-error').count() === 0, 'aucune formule en erreur (.katex-error)');
  const dollars = await page.$eval('#resume', e => [...e.querySelectorAll('p,li,td')].filter(n => /\$/.test(n.textContent)).length);
  ok(dollars === 0, 'aucun $ brut restant dans le résumé');
  await page.screenshot({ path: `${captures}/3-resume.png` });
  await page.locator(`#${sections[sections.length - 1]}`).scrollIntoViewIfNeeded();
  await page.screenshot({ path: `${captures}/4-resume-formules.png` });

  // Mobile
  const mobile = await navigateur.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, offline: horsLigne });
  const pm = await nouvellePage(mobile);
  await pm.screenshot({ path: `${captures}/5-mobile-qcm.png`, fullPage: false });
  const deborde = await pm.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1);
  ok(!deborde, 'mobile : pas de défilement horizontal');

  // Accessibilité : focus visible au clavier, aucun texte sous 13 px (bureau), chaque vue en 390 px.
  await page.click('#nav-qcm');
  await page.evaluate(() => document.activeElement?.blur());
  const sansContour = [];
  for (let k = 0; k < 8; k++) {
    await page.keyboard.press('Tab');
    const f = await page.evaluate(() => { const a = document.activeElement, s = getComputedStyle(a);
      // <body> : le focus a quitté la page (petit pack, tour complet) ; ce n'est pas un élément de la page.
      return { nom: a.id || a.textContent.trim().slice(0, 15), ok: a === document.body || s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) >= 2 }; });
    if (!f.ok) sansContour.push(f.nom);
  }
  ok(sansContour.length === 0, 'focus clavier visible sur 8 éléments successifs' + (sansContour.length ? ' : ' + sansContour.join(', ') : ''));
  // Toute la vue QCM (question déjà corrigée : options désactivées) puis le résumé, au clavier.
  for (const vue of ['qcm', 'resume']) {
    await page.click('#nav-' + vue);
    const { n, mauvais } = await parcoursFocus(page);
    ok(n > 4 && mauvais.length === 0, `vue ${vue} : focus visible (≥ 2 px, contraste ≥ 3:1) sur les ${n} arrêts de tabulation` + (mauvais.length ? ' : ' + mauvais.slice(0, 6).join(' | ') : ''));
  }
  for (const vue of ['qcm', 'resume', 'examen']) {
    await page.click('#nav-' + vue);
    const petits = await petitsTextes(page);
    ok(petits.length === 0, `vue ${vue} : aucun texte sous 13 px` + (petits.length ? ' : ' + petits.join(' | ') : ''));
  }
  for (const vue of ['resume', 'examen']) {
    await pm.click('#nav-' + vue);
    const d = await debordements(pm);
    ok(d.length === 0, `mobile 390 px, vue ${vue} : rien ne déborde` + (d.length ? ' : ' + d.join(' | ') : ''));
  }
  const dq = (await pm.click('#nav-qcm'), await debordements(pm));
  ok(dq.length === 0, 'mobile 390 px, vue qcm : rien ne déborde' + (dq.length ? ' : ' + dq.join(' | ') : ''));
  // Ponctuation (? ! ; : , . ) » %) jamais seule en début de ligne juste après une formule, ni « ou ( seul en fin
  // de ligne juste avant (1.3.1, span.pp-nb).
  const seules = [];
  for (const vue of ['resume', 'qcm']) {
    await pm.click('#nav-' + vue);
    seules.push(...await pm.evaluate(() => {
      const r = [];
      for (const k of document.querySelectorAll('.katex')) {
        if (!k.offsetParent || k.closest('.katex-display')) continue;
        let a = k; while (!a.nextSibling && a.parentNode && a.parentNode.childNodes.length === 1) a = a.parentNode;
        const n = a.nextSibling, m = n && n.nodeType === 3 && n.textContent.match(/^[ \u00a0\u202f]?[?!;:.,)\]»%]/);
        const bases = k.querySelectorAll('.katex-html>.base');
        if (!m || !bases.length) continue;
        const rg = document.createRange(); rg.setStart(n, m[0].length - 1); rg.setEnd(n, m[0].length);
        const r2 = rg.getBoundingClientRect();
        if (r2.height && (() => { const rb = bases[bases.length - 1].getBoundingClientRect(); return r2.top > (rb.top + rb.bottom) / 2; })()) r.push(n.textContent.slice(0, 20));
      }
      for (const k of document.querySelectorAll('.katex')) {  // « ou ( seul en fin de ligne avant une formule
        if (!k.offsetParent || k.closest('.katex-display')) continue;
        let a = k; while (!a.previousSibling && a.parentNode && a.parentNode.childNodes.length === 1) a = a.parentNode;
        const n = a.previousSibling, m = n && n.nodeType === 3 && n.textContent.match(/[«(][ \u00a0\u202f]?$/);
        const base = k.querySelector('.katex-html>.base');
        if (!m || !base) continue;
        const rg = document.createRange(); rg.setStart(n, m.index); rg.setEnd(n, m.index + 1);
        const r1 = rg.getBoundingClientRect();
        if (r1.height && (() => { const rb = base.getBoundingClientRect(); return r1.bottom < (rb.top + rb.bottom) / 2; })()) r.push(n.textContent.slice(-20));
      }
      return r;
    }));
  }
  ok(seules.length === 0, 'mobile 390 px, résumé et question : aucune ponctuation seule en début ou fin de ligne contre une formule' + (seules.length ? ' : ' + seules.slice(0, 5).join(' | ') : ''));

  // ===== Figures (1.6) : présentes, nommées (alt du pack), dans l'écran à 390 px, texte ≥ 13 px, contrastées =====
  const nbFigResume = (resumeSource.match(/<figure class="pp-fig">/g) || []).length;
  const qFig = D.qs.map((q, i) => (q.f ? i : -1)).filter(i => i >= 0);
  const bonneFigure = f => f.role === 'img' && f.nom.trim().length > 0 && f.titre === f.nom && f.cache === 'true';
  if (nbFigResume || qFig.length) {
    await pm.click('#nav-resume');
    const fr = await examinerFigures(pm, '#resume .pp-fig svg');
    ok(fr.length === nbFigResume && fr.every(bonneFigure), `figures du résumé : ${fr.length}/${nbFigResume}, role=img, nom (alt) non vide, dessin caché aux lecteurs d’écran`);
    if (fr.length) await pm.locator('#resume .pp-fig').first().screenshot({ path: `${captures}/15-figure-resume-390.png` });
    const frMal = fr.filter(f => f.droite > f.W + 1 || f.fs < 13);
    ok(frMal.length === 0, 'mobile 390 px, figures du résumé : dans l’écran, texte ≥ 13 px' + (frMal.length ? ' : ' + frMal.map(f => `« ${f.nom.slice(0, 20)} » ${Math.round(f.droite)} px, ${f.fs.toFixed(1)} px`).join(' | ') : ''));
    const fq = [];
    await pm.click('#nav-qcm');
    for (const i of qFig.slice(0, 6)) {
      await pm.click(`.map button[data-q="${i}"]`);
      fq.push(...(await examinerFigures(pm, '#card .pp-fig svg')).map(f => ({ ...f, i })));
    }
    if (fq.length) await pm.locator('#card').screenshot({ path: `${captures}/16-figure-question-390.png` });
    const sousTitre = qFig.length ? await pm.evaluate(() => !!document.querySelector('#q-titre + .pp-fig')) : true;
    const fqMal = fq.filter(f => !bonneFigure(f) || f.droite > f.W + 1 || f.fs < 13);
    ok(fq.length === Math.min(6, qFig.length) && sousTitre && fqMal.length === 0,
       `figures des questions (${qFig.length}) : sous l’énoncé, nommées, dans l’écran à 390 px, texte ≥ 13 px` + (fqMal.length ? ' : ' + fqMal.map(f => `Q${f.i + 1} ${f.fs.toFixed(1)} px`).join(' | ') : ''));
    await page.click('#nav-resume');
    const cc = await contrastesFigures(page);
    ok(cc.length === 0, 'figures (thème clair) : tracés ≥ 3:1 et textes ≥ 4,5:1 sur leur fond' + (cc.length ? ' : ' + cc.join(' | ') : ''));
    await page.click('#nav-qcm');
  } else ok(true, 'figures : aucune dans ce pack');

  // ===== Accessibilité 1.4 : noms, titres, focus, annonces, touches désactivables =====
  // Nom accessible de chaque option de CHAQUE question : « Réponse k : … » non vide (formules seules comprises :
  // Chromium ne compte pas le MathML dans le nom d'un bouton), sans ✓ ✗ ni numéro de touche.
  await page.click('#nav-qcm');
  const optionsSansNom = [];
  for (let i = 0; i < D.qs.length; i++) {
    await page.click(`.map button[data-q="${i}"]`);
    const noms = [...(await page.locator('#card .opts').ariaSnapshot()).matchAll(/button "((?:[^"\\]|\\.)*)"/g)].map(m => m[1]);
    const n = await page.locator('#card .opt').count();
    if (noms.length !== n || noms.some((t, k) => !new RegExp(`^Réponse ${k + 1} : \\S`).test(t) || /[✓✗]/.test(t))) optionsSansNom.push(`Q${i + 1} : ${noms.join(' | ') || '(aucun nom)'}`);
  }
  ok(optionsSansNom.length === 0, `nom accessible « Réponse k : … » pour les options des ${D.qs.length} questions` + (optionsSansNom.length ? ' : ' + optionsSansNom.slice(0, 3).join(' || ') : ''));
  ok(await page.locator('#card [role=heading][aria-level="2"]#q-titre').count() === 1 && await page.locator('#card .opts[role=group][aria-label]').count() === 1,
     'question : titre de niveau 2 (#q-titre) et groupe de réponses nommé');
  ok(await page.locator('.map button[aria-current="true"]').count() === 1, 'carte des questions : question en cours signalée (aria-current)');
  // Clavier seul sur une question pas encore répondue : Espace coche, Entrée sur Valider → focus sur Suivante (ou la
  // correction) et verdict annoncé ; Entrée sur Suivante → focus sur le titre de la question suivante.
  const dejaRep = await page.evaluate(k => Object.keys(JSON.parse(localStorage.getItem(k)).ans).map(Number), D.key);
  const qk = D.qs.findIndex((q, i) => !dejaRep.includes(i) && i < D.qs.length - 1);
  if (qk >= 0) {
    await page.click(`.map button[data-q="${qk}"]`);
    await page.focus('#card .opt');
    await page.keyboard.press('Space');
    await page.focus('#check');
    await page.keyboard.press('Enter');
    const apresValider = await page.evaluate(() => document.activeElement?.id);
    ok(apresValider === 'next' || apresValider === 'verdict', 'clavier : après « Valider », focus sur « Suivante » (pas perdu) : ' + apresValider);
    ok(/^(Bonne réponse|Mauvaise réponse|Pas tout à fait)/.test(await page.textContent('#x-annonce')), 'verdict annoncé (role=status) : ' + await page.textContent('#x-annonce'));
    await page.focus('#next');
    await page.keyboard.press('Enter');
    ok(await page.evaluate(() => document.activeElement?.id) === 'q-titre', 'clavier : après « Suivante », focus sur le titre de la nouvelle question');
    // Touches 1 à 6 désactivables (WCAG 2.1.4) ; réglage gardé dans « partiel-pret:reglages ».
    const rep2 = await page.evaluate(k => Object.keys(JSON.parse(localStorage.getItem(k)).ans).map(Number), D.key);
    const qt = D.qs.findIndex((q, i) => !rep2.includes(i));
    if (qt >= 0) await page.click(`.map button[data-q="${qt}"]`);
    await page.locator('details.aide summary').click();
    await page.uncheck('#touches');
    await page.evaluate(() => document.activeElement?.blur());
    await page.keyboard.press('1');
    const coche = await page.locator('#card .opt[aria-pressed="true"]').count();
    const reg = await page.evaluate(() => JSON.parse(localStorage.getItem('partiel-pret:reglages')));
    await page.check('#touches');
    await page.evaluate(() => document.activeElement?.blur());
    await page.keyboard.press('1');
    ok(coche === 0 && reg && reg.touches === false && await page.locator('#card .opt[aria-pressed="true"]').count() === 1,
       'touches 1 à 6 désactivables (case « Touches 1 à 6 », réglage enregistré) puis réactivées');
    await page.locator('details.aide summary').click();
  }
  // Résumé : un lien de section met le focus sur le titre de la section.
  await page.click('#nav-resume');
  await page.click('.secnav [data-go]');
  ok(await page.evaluate(() => { const a = document.activeElement; return a?.tagName === 'H2' && !!a.closest('section[id]'); }), 'résumé : lien de section → focus sur son titre');
  // 1.5 : liens écrits dans le résumé : chemins relatifs simples seulement ; « #section » reste dans le résumé.
  const liensResume = await page.$$eval('#resume section a', l => l.map(a => a.getAttribute('href')));
  ok(liensResume.every(h => h !== null && /^[A-Za-z0-9._\/#-]+$/.test(h) && !h.includes('//') && !h.startsWith('/')),
     `résumé : ${liensResume.length} lien(s) écrit(s), tous relatifs simples` + (liensResume.length ? ' : ' + liensResume.slice(0, 3).join(', ') : ''));
  const interne = await page.$$eval('#resume section a[href^="#"]', l => l.map(a => a.getAttribute('href')).find(h => { const e = document.getElementById(h.slice(1)); return e && e.closest('#resume') && e.id !== 'resume'; }));
  if (interne) {
    await page.click(`#resume section a[href="${interne}"]`);
    ok(await page.locator('#v-resume').isVisible() && await page.evaluate(() => { const a = document.activeElement; return !!a && !!a.closest('#resume'); }),
       `résumé : lien interne ${interne} → reste dans le résumé, focus sur la cible`);
  }
  await passageAxe(page, 'résumé');
  await page.click('#nav-qcm');
  await passageAxe(page, 'QCM (question répondue)');
  // Thème sombre : capture + axe (contraste) ; zoom 200 % (640 × 450) et 320 px : aucune vue ne déborde.
  const sombre = await navigateur.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1, offline: horsLigne, colorScheme: 'dark' });
  const pd = await nouvellePage(sombre);
  await pd.click('#card .opt'); await pd.click('#check');
  await pd.screenshot({ path: `${captures}/13-sombre-qcm.png` });
  await passageAxe(pd, 'QCM, thème sombre');
  await pd.click('#nav-resume'); await passageAxe(pd, 'résumé, thème sombre');
  if (nbFigResume) { await pd.locator('#resume .pp-fig').last().screenshot({ path: `${captures}/17-figure-sombre.png` }); const cs = await contrastesFigures(pd); ok(cs.length === 0, 'figures (thème sombre) : tracés ≥ 3:1 et textes ≥ 4,5:1 sur leur fond' + (cs.length ? ' : ' + cs.join(' | ') : '')); }
  await pd.click('#nav-examen'); await passageAxe(pd, 'partiel blanc (réglages), thème sombre');
  for (const [w, h, nom] of [[640, 450, 'zoom 200 %'], [320, 640, '320 px']]) {
    const cz = await navigateur.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, offline: horsLigne });
    const pz = await nouvellePage(cz);
    const larges = [];
    for (const vue of ['qcm', 'resume', 'examen']) { await pz.click('#nav-' + vue); await pz.waitForFunction(v => !document.getElementById('v-' + v).hidden, vue); if (await pz.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)) larges.push(vue); }
    await pz.click('#x-go'); await pz.waitForSelector('#x-reste');
    if (await pz.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)) larges.push('épreuve');
    // Le titre focalisé au début de l'épreuve est à l'écran, sous la barre collante du chrono (WCAG 2.4.11) : en entier
    // s'il tient sous la barre, sinon (énoncé avec un grand tableau) au moins en partie.
    const vis = await pz.evaluate(() => { const t = document.getElementById('x-q-titre').getBoundingClientRect(), b = document.querySelector('.xbar').getBoundingClientRect();
      const tient = t.height <= innerHeight - b.bottom;
      return document.activeElement?.id === 'x-q-titre' && (tient ? t.top >= b.bottom - 1 && t.bottom <= innerHeight + 1 : t.bottom > b.bottom && t.top < innerHeight); });
    ok(vis, `${nom} : début d'épreuve, titre de la question focalisé et visible sous la barre du chrono`);
    if (w === 640) await pz.screenshot({ path: `${captures}/14-zoom-200.png` });
    ok(larges.length === 0, `${nom} : aucune vue ne défile en largeur` + (larges.length ? ' : ' + larges.join(', ') : ''));
    await cz.close();
  }

  // ===== Partiel blanc, horloge accélérée =====
  const ctxC = await navigateur.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1, offline: horsLigne });
  const pc = await nouvellePage(ctxC, p => p.clock.install());
  await pc.evaluate(() => localStorage.setItem('autre-cle', 'à garder'));
  await pc.click('#nav-examen');
  await pc.waitForSelector('#x-go');
  ok((await pc.textContent('#nav-examen')).trim() === EX.nom && (await pc.textContent('#x-titre')).trim() === EX.nom,
     `épreuve chronométrée nommée « ${EX.nom} » (onglet et titre)`);
  const n10 = D.qs.length >= 10 ? 10 : D.qs.length;
  if (await pc.locator(`#examen [data-n="${n10}"]`).count()) await pc.click(`#examen [data-n="${n10}"]`);
  ok(await pc.locator('#examen [data-t="1"][aria-pressed="true"]').count() === 1, 'partiel blanc : 1 min par question par défaut');
  ok(await pc.locator('#examen [data-n]').count() >= 1, 'partiel blanc : choix du nombre de questions (10/20/40)');
  await pc.click('#x-go');
  ok(await pc.evaluate(() => document.activeElement?.id) === 'x-q-titre', 'partiel blanc : au début, focus sur le titre de la question 1');
  ok(await pc.locator('[role=timer] .sr').count() === 1 && (await pc.textContent('#x-annonce')).startsWith(EX.commence + ' : '), 'partiel blanc : minuteur nommé « Temps restant », début annoncé');
  const N = await pc.locator('#x-map button').count();
  ok(N === n10, `partiel blanc : ${n10} questions tirées (${N})`);
  const reste0 = await pc.textContent('#x-reste');
  ok(reste0 === `${String(n10).padStart(2, '0')}:00` || reste0 === `${String(n10 - 1).padStart(2, '0')}:59`, 'compte à rebours démarré : ' + reste0);
  const tirage = [];
  for (let k = 0; k < N; k++) { tirage.push(+(await pc.getAttribute('#x-card', 'data-i'))); if (k < N - 1) await pc.click('#x-next'); }
  ok(new Set(tirage).size === N, 'partiel blanc : aucune question en double');
  const niveauxTires = new Set(tirage.map(i => D.qs[i].l)), niveauxPack = new Set(D.qs.map(q => q.l));
  ok(niveauxTires.size === Math.min(niveauxPack.size, N), `partiel blanc : tous les niveaux représentés (${niveauxTires.size}/${niveauxPack.size})`);
  if (GR) {
    const groupesTires = new Set(tirage.map(i => D.qs[i].g));
    ok(groupesTires.size === Math.min(GR.length, N), `partiel blanc : tous les groupes représentés (${groupesTires.size}/${GR.length})`);
  }
  await pc.click('#x-map [data-xp="0"]');
  await xrepondre(pc, true);
  ok(await pc.locator('#examen .verdict').count() === 0, 'partiel blanc : aucune correction pendant l’épreuve');
  await pc.click('#x-next');
  await xrepondre(pc, false);
  await pc.click('#x-next');
  await pc.evaluate(() => document.activeElement?.blur());
  await pc.keyboard.press('1');
  ok(await pc.locator('#x-card .opt[aria-pressed="true"]').count() === 1, 'partiel blanc : touche 1 coche une réponse');
  await pc.keyboard.press('1'); // décoche (multi) ou laisse cochée (unique) : on ne compte pas cette question
  const q3 = +(await pc.getAttribute('#x-card', 'data-i'));
  const cle = D.key, avant = await pc.evaluate(k => localStorage.getItem(k), cle);
  await pc.clock.fastForward(Math.floor(n10 * 60000 / 2));
  await pc.waitForTimeout(400);
  const resteMi = await pc.textContent('#x-reste');
  ok(resteMi.startsWith(String(Math.floor(n10 / 2) - 1).padStart(2, '0')) || resteMi.startsWith(String(Math.floor(n10 / 2)).padStart(2, '0')), 'mi-temps (horloge accélérée) : ' + resteMi);
  ok((await pc.textContent('#nav-examen')).includes(':'), 'onglet « Partiel blanc » affiche le temps restant');
  await pc.screenshot({ path: `${captures}/6-chrono-en-cours.png` });
  await passageAxe(pc, 'partiel blanc en cours');
  await pc.reload({ waitUntil: 'networkidle' });
  await pc.click('#nav-examen');
  await pc.waitForSelector('#x-reste');
  ok((await pc.textContent('#x-reste')) === resteMi || (await pc.textContent('#x-reste')) < resteMi,
     'rechargement : épreuve reprise avec le même temps limite (' + await pc.textContent('#x-reste') + ')');
  ok(await pc.locator('#x-map button.fait').count() >= 2, 'rechargement : réponses cochées conservées');
  await pc.clock.fastForward(Math.ceil(n10 * 60000 / 2) + 2000);
  await pc.waitForTimeout(500);
  ok(await pc.locator('#x-note').count() === 1, 'fin du temps : copie ramassée automatiquement');
  ok(await pc.locator('#examen [data-xo]').count() === 0 && await pc.locator('#examen .opt:not([disabled])').count() === 0,
     'fin du temps : réponses verrouillées (aucune option cliquable)');
  const note = await pc.textContent('#x-note');
  const attendus = [1, 2].map(ok => String(Math.round(ok / N * 200) / 10).replace('.', ','));
  ok(attendus.some(a => note.startsWith(a)), `note /20 : ${note} (attendu ${attendus.join(' ou ')} selon la 3e question)`);
  ok((await pc.textContent('#x-temps')) === `${n10} min 00 s`, 'temps passé = durée totale : ' + await pc.textContent('#x-temps'));
  const nbErr = await pc.locator('.xerr').count();
  ok(nbErr >= N - 2 && nbErr <= N - 1, `liste des erreurs : ${nbErr} (dont questions sans réponse)`);
  ok(await pc.locator('.xerr .verdict').count() === nbErr && await pc.locator('.xerr [data-voir]').count() === nbErr,
     'chaque erreur a son explication et un renvoi vers le QCM');
  ok((await pc.textContent('#x-titre')).trim() === EX.resultat, `résultat titré « ${EX.resultat} »`);
  ok(GR ? await pc.locator('#x-h-gr').count() === 1 && await pc.locator('#x-h-lv').count() === 1
          && await pc.locator('.xres + .done .row').count() === new Set(tirage.map(i => D.qs[i].g)).size + new Set(tirage.map(i => D.qs[i].l)).size
        : await pc.locator('#x-h-gr').count() === 0,
     GR ? 'résultat : score par thème ET par niveau' : 'résultat : score par niveau (pack sans groupe, inchangé)');
  await pc.screenshot({ path: `${captures}/7-chrono-resultat.png`, fullPage: false });
  await passageAxe(pc, 'résultat du partiel blanc');
  const h1 = await pc.evaluate(k => JSON.parse(localStorage.getItem(k + ':partiels')), cle);
  ok(Array.isArray(h1) && h1.length === 1 && h1[0].cause === 'temps', 'historique : 1 essai enregistré (clé ' + cle + ':partiels)');
  ok(await pc.evaluate(k => localStorage.getItem(k + ':chrono'), cle) === null, 'épreuve en cours effacée à la fin');
  const sx = await pc.evaluate(k => JSON.parse(localStorage.getItem(k + ':suivi')), cle);
  ok(sx && sx.q[tirage[0]].o === 1 && sx.q[tirage[0]].r === 1 && sx.q[tirage[1]].o === 0 && Object.keys(sx.q).length >= 2 && Object.keys(sx.q).length <= 3,
     `suivi : les questions répondues du partiel blanc enregistrées (clé ${cle}:suivi), sans réponse ignorées (${Object.keys(sx ? sx.q : {}).length})`);
  ok(await pc.evaluate(k => localStorage.getItem(k), cle) === avant && await pc.evaluate(() => localStorage.getItem('autre-cle')) === 'à garder',
     'localStorage : progression du QCM et clé étrangère intactes');
  const voir = +(await pc.getAttribute('.xerr [data-voir]', 'data-voir'));
  await pc.click('.xerr [data-voir]');
  ok(await pc.evaluate(() => location.hash) === '#qcm' && +(await pc.getAttribute('.map button.cur', 'data-q')) === voir,
     'renvoi : la question ratée s’ouvre dans le QCM');
  // 11 essais rendus tout de suite : l'historique garde les 10 derniers.
  await pc.click('#nav-examen');
  for (let k = 0; k < 11; k++) {
    await pc.click('#x-new'); await pc.click('#x-go'); await pc.click('#x-rendre'); await pc.click('#x-rendre');
  }
  const h2 = await pc.evaluate(k => JSON.parse(localStorage.getItem(k + ':partiels')), cle);
  ok(h2.length === 10 && h2[0].cause === 'rendu', `historique limité aux 10 derniers essais (${h2.length})`);
  ok(await pc.locator('.xhist tbody tr').count() === 10, 'historique affiché : 10 lignes');
  // Mobile : épreuve en cours en 390 px
  const pmc = await nouvellePage(mobile, p => p.clock.install());
  await pmc.click('#nav-examen'); await pmc.click('#x-go'); await pmc.waitForSelector('#x-reste');
  const dx = await debordements(pmc);
  ok(dx.length === 0, 'mobile 390 px, épreuve en cours : rien ne déborde' + (dx.length ? ' : ' + dx.join(' | ') : ''));
  await pmc.screenshot({ path: `${captures}/8-mobile-chrono.png` });
  await pmc.clock.fastForward(60 * 60000); await pmc.waitForTimeout(400);
  const dr = await debordements(pmc);
  ok(dr.length === 0, 'mobile 390 px, résultat : rien ne déborde' + (dr.length ? ' : ' + dr.join(' | ') : ''));

  // ===== Suivi (révision espacée) et onglet « À revoir aujourd'hui », horloge avancée de plusieurs jours =====
  const ctxS = await navigateur.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1, offline: horsLigne });
  const t0 = new Date('2027-01-10T10:00:00').getTime(), JOUR = 86400000;
  const ps = await nouvellePage(ctxS, p => p.clock.install({ time: t0 }));
  await ps.evaluate(() => localStorage.setItem('partiel-pret:index', JSON.stringify({ v: 1, packs: { 'autre:pack': { titre: 'Autre', n: 3, chemin: '/ailleurs.html' } } })));
  await ps.reload({ waitUntil: 'networkidle' });
  const idx = await ps.evaluate(() => JSON.parse(localStorage.getItem('partiel-pret:index')));
  ok(idx.packs['autre:pack'] && idx.packs[D.key] && idx.packs[D.key].n === D.qs.length && idx.packs[D.key].chemin.endsWith('.html'),
     'index commun « partiel-pret:index » : pack ajouté, autre pack gardé');
  const qa = await repondre(ps, true); await ps.click('#next'); const qb = await repondre(ps, false);
  let sv = await ps.evaluate(k => JSON.parse(localStorage.getItem(k + ':suivi')), D.key);
  ok(sv.q[qa].n === 1 && sv.q[qa].r === 1 && sv.q[qa].b === 2 && sv.q[qb].b === 1 && sv.q[qb].r === 0 && sv.q[qa].d >= t0 && sv.q[qa].d < t0 + 60000,
     'suivi : essais, réussites, date du jour, boîte 2 si juste, boîte 1 si faux');
  ok((await ps.textContent('#nav-revoir')).trim() === 'À revoir aujourd’hui', 'jour même : rien à revoir');
  const ps1 = await nouvellePage(ctxS, p => p.clock.install({ time: t0 + JOUR }));
  ok((await ps1.textContent('#nav-revoir')).includes('· 1'), 'lendemain : 1 question à revoir (l’erreur) : ' + await ps1.textContent('#nav-revoir'));
  await ps1.click('#nav-revoir');
  await ps1.waitForFunction(() => /À revoir aujourd’hui :/.test(document.querySelector('#card .meta')?.textContent || ''));
  ok((await ps1.locator('#card .meta').innerText()).includes('1 sur 1') && await ps1.locator('.map button').count() === 1 && +(await ps1.getAttribute('.map button', 'data-q')) === qb,
     'onglet « À revoir aujourd’hui » : seule la question due, reposée');
  await ps1.screenshot({ path: `${captures}/12-a-revoir.png` });
  await passageAxe(ps1, 'à revoir aujourd’hui');
  await repondre(ps1, true);
  sv = await ps1.evaluate(k => JSON.parse(localStorage.getItem(k + ':suivi')), D.key);
  ok(sv.q[qb].n === 2 && sv.q[qb].r === 1 && sv.q[qb].b === 2 && (await ps1.textContent('#card')).includes('Séance terminée'), 'séance : réponse juste → boîte 2, séance terminée');
  const ps4 = await nouvellePage(ctxS, p => p.clock.install({ time: t0 + 4 * JOUR }));
  ok((await ps4.textContent('#nav-revoir')).includes('· 2'), '4 jours plus tard : les 2 questions à revoir : ' + await ps4.textContent('#nav-revoir'));
  await ps4.goto(pathToFileURL(fichier).href + '#revoir', { waitUntil: 'networkidle' });
  ok(await ps4.locator('.map button').count() === 2 && await ps4.getAttribute('#nav-revoir', 'aria-current') === 'page', 'lien direct page.html#revoir : séance ouverte');
  const dv = await debordements(ps4);
  ok(dv.length === 0, 'séance de révision : rien ne déborde' + (dv.length ? ' : ' + dv.join(' | ') : ''));

  // ===== Version imprimable =====
  await page.click('#nav-qcm');
  await page.evaluate(() => { window.__imp = 0; window.print = () => { window.__imp++; }; });
  await page.click('#imprimer');
  ok(await page.evaluate(() => window.__imp) === 1, 'bouton « Imprimer / PDF » appelle window.print()');
  await page.waitForFunction(() => document.getElementById('impression').dataset.rendu === '1');
  await page.emulateMedia({ media: 'print' });
  ok(await page.locator('#v-resume').isVisible() && await page.locator('#impression').isVisible(), 'impression : résumé puis questions visibles (même depuis l’onglet QCM)');
  ok(await page.locator('nav').isHidden() && await page.locator('#v-qcm').isHidden() && await page.locator('#v-examen').isHidden(), 'impression : navigation et QCM interactif masqués');
  ok(await page.locator('.imp-q').count() === D.qs.length && await page.locator('.imp-c').count() === D.qs.length, `impression : ${D.qs.length} questions numérotées + ${D.qs.length} corrections`);
  ok(await page.$eval('.imp-corrige', e => getComputedStyle(e).breakBefore) === 'page', 'impression : le corrigé commence sur une nouvelle page');
  if (nbFigResume || qFig.length) ok(await page.locator('#impression .imp-q .pp-fig svg[role=img]').count() === qFig.length && await page.locator('#v-resume .pp-fig svg').count() === nbFigResume
     && await page.$$eval('#v-resume .pp-fig svg, #impression .pp-fig svg', l => l.every(s => s.getBoundingClientRect().width > 100)),
     `impression : figures (vectorielles) du résumé (${nbFigResume}) et des questions (${qFig.length}) imprimées`);
  const avecFormules = D.qs.some(q => /\$/.test(q.q + q.o.join('') + q.e));
  ok(!avecFormules || await page.locator('#impression .katex').count() > 0, `impression : formules KaTeX rendues (${await page.locator('#impression .katex').count()})`);
  ok(await page.locator('#impression .katex-error').count() === 0, 'impression : aucune formule en erreur');
  const premierCorrige = await page.$eval('.imp-q', e => e.textContent);
  ok(!premierCorrige.includes(D.qs[0].e.replace(/<[^>]+>/g, '').slice(0, 25)) || D.qs[0].e.length < 10, 'impression : pas de réponse ni d’explication dans les questions');
  await page.screenshot({ path: `${captures}/9-impression-ecran.png`, fullPage: false });
  const pdf = `${captures}/impression.pdf`;
  await page.pdf({ path: pdf, format: 'A4', printBackground: true });
  const octets = readFileSync(pdf).toString('latin1');
  const nbPages = (octets.match(/\/Type\s*\/Page[^s]/g) || []).length;
  ok(nbPages >= 2, `PDF : ${nbPages} pages (${Math.round(octets.length / 1024)} Ko) → ${pdf}`);
  await page.emulateMedia({ media: 'screen' });
  if (spawnSync('pdftoppm', ['-v']).status === 0) {
    spawnSync('pdftoppm', ['-png', '-r', '60', '-f', '1', '-l', '1', pdf, `${captures}/10-pdf-page`]);
    spawnSync('pdftoppm', ['-png', '-r', '60', '-f', nbPages, '-l', nbPages, pdf, `${captures}/11-pdf-derniere`]);
  }

  if (horsLigne) ok(requetesReseau.length === 0, 'hors ligne : aucune requête réseau tentée' +
     (requetesReseau.length ? ' : ' + requetesReseau.join(' ') : ''));
  // CSP : aucun script inline refusé (empreintes sha256 justes) ; KaTeX chargé.
  ok(!erreursConsole.some(e => /Content Security Policy/i.test(e)), 'CSP : aucun script refusé');
  ok(await page.evaluate(() => typeof katex === 'object'), 'KaTeX chargé malgré la CSP stricte');
  ok(erreursConsole.length === 0, 'aucune erreur console' + (erreursConsole.length ? ' : ' + erreursConsole.join(' | ') : ''));
} finally {
  await navigateur.close();
}

const echecs = verifs.filter(([v]) => !v).length;
for (const [v, m] of verifs) console.log(`${v ? 'OK  ' : 'KO  '} ${m}`);
if (!AXE) console.log('axe-core absent : passage axe sauté (AXE_CORE=/chemin/node_modules/axe-core/axe.min.js pour l’activer).');
console.log(`\n${verifs.length - echecs}/${verifs.length} vérifications réussies. Captures : ${captures}`);
process.exit(echecs ? 1 : 0);
