// Vérification de bout en bout d'une page générée, dans Chromium (Playwright).
// Usage : node outils/verifier_page.mjs exemples/demo.html captures/ [hors-ligne]
// « hors-ligne » : toute requête réseau est bloquée (vérifie le mode autonome, sans CDN).
// Répond à 3 questions (juste, faux, juste), vérifie score, mode erreurs, sauvegarde locale,
// clavier, onglet Résumé, rendu KaTeX, absence d'erreur console ; prend des captures.
import { createRequire } from 'node:module';
import { readFileSync, mkdirSync } from 'node:fs';
import { resolve } from 'node:path';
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

const verifs = [];
const ok = (cond, msg) => { verifs.push([!!cond, msg]); if (!cond) console.error('ÉCHEC : ' + msg); };

const proxy = process.env.HTTPS_PROXY && !horsLigne ? { server: process.env.HTTPS_PROXY } : undefined;
const navigateur = await chromium.launch({ proxy });
const erreursConsole = [];
const requetesReseau = [];

async function nouvellePage(contexte) {
  const page = await contexte.newPage();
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

try {
  const contexte = await navigateur.newContext({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 1, offline: horsLigne });
  let page = await nouvellePage(contexte);

  ok(await page.locator('#card .katex').count() > 0 || await page.locator('#card .qtext').count() > 0, 'carte de question affichée');
  ok(await page.locator('.map button').count() === D.qs.length, `carte des questions : ${D.qs.length} boutons`);

  await repondre(page, true);
  ok(await page.locator('.verdict.ok').count() === 1, 'Q1 juste → verdict « Bonne réponse »');
  ok((await score(page)).startsWith('1/ 1 justes'), 'score 1/1 après Q1 : ' + await score(page));
  await page.click('#next');
  await repondre(page, false);
  ok(await page.locator('.verdict.ko').count() === 1, 'Q2 fausse → verdict « Mauvaise réponse »');
  ok(await page.locator('.verdict small').innerText().then(t => t.startsWith(D.src)), 'la correction cite sa source');
  await page.screenshot({ path: `${captures}/1-qcm-correction.png` });
  await page.click('#next');
  await repondre(page, true);
  const s3 = await score(page);
  ok(s3.startsWith('2/ 3 justes'), 'score 2/3 après 3 réponses : ' + s3);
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
  ok((await score(page)).startsWith('2/ 3 justes'), 'progression conservée après rechargement');

  // Clavier : touche 1 puis Entrée sur une question non répondue.
  const libre = D.qs.findIndex((q, i) => i > 3 && !q.m);
  await page.click(`.map button[data-q="${libre}"]`);
  await page.evaluate(() => document.activeElement?.blur());
  await page.keyboard.press('1');
  await page.keyboard.press('Enter');
  ok((await score(page)).includes('/ 4 justes'), 'clavier : 1 puis Entrée valide une 4e réponse');

  // Onglet Résumé + KaTeX
  await page.click('#nav-resume');
  await page.waitForTimeout(200);
  ok(await page.locator('#v-resume').isVisible(), 'onglet Résumé visible');
  ok(await page.locator('#v-qcm').isHidden(), 'QCM masqué pendant le résumé');
  const nbKatex = await page.locator('#resume .katex').count();
  ok(nbKatex > 20, `KaTeX rendu dans le résumé (${nbKatex} formules)`);
  ok(await page.locator('.katex-error').count() === 0, 'aucune formule en erreur (.katex-error)');
  const dollars = await page.$eval('#resume', e => [...e.querySelectorAll('p,li,td')].filter(n => /\$/.test(n.textContent)).length);
  ok(dollars === 0, 'aucun $ brut restant dans le résumé');
  await page.screenshot({ path: `${captures}/3-resume.png` });
  await page.locator('#r-lire').scrollIntoViewIfNeeded();
  await page.screenshot({ path: `${captures}/4-resume-formules.png` });

  // Mobile
  const mobile = await navigateur.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, offline: horsLigne });
  const pm = await nouvellePage(mobile);
  await pm.screenshot({ path: `${captures}/5-mobile-qcm.png`, fullPage: false });
  const deborde = await pm.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1);
  ok(!deborde, 'mobile : pas de défilement horizontal');

  if (horsLigne) ok(requetesReseau.length === 0, 'hors ligne : aucune requête réseau tentée' +
     (requetesReseau.length ? ' : ' + requetesReseau.join(' ') : ''));
  ok(erreursConsole.length === 0, 'aucune erreur console' + (erreursConsole.length ? ' : ' + erreursConsole.join(' | ') : ''));
} finally {
  await navigateur.close();
}

const echecs = verifs.filter(([v]) => !v).length;
for (const [v, m] of verifs) console.log(`${v ? 'OK  ' : 'KO  '} ${m}`);
console.log(`\n${verifs.length - echecs}/${verifs.length} vérifications réussies. Captures : ${captures}`);
process.exit(echecs ? 1 : 0);
