// Images de partage 1200 × 630 (og:image) : le dessin SVG de chaque scène + son titre (jamais d'image générée, jamais de visage).
// Sur le PC, après une construction hors dépôt :  node tools/og.mjs <dossier construit> <chemin de playwright-core>
// Écrit assets/og/<id>.png (+ accueil.png) dans le dépôt ; à relancer quand une scène est ajoutée (le test du site vérifie qu'elles existent).
import { createRequire } from "module";
import { readFileSync, mkdirSync, readdirSync, existsSync } from "fs";
import { join, dirname } from "path";
import { fileURLToPath, pathToFileURL } from "url";

const [, , construit, pw] = process.argv;
const { chromium } = createRequire(import.meta.url)(pw);
const RACINE = join(dirname(fileURLToPath(import.meta.url)), "..");
const sortie = join(RACINE, "assets/og");
mkdirSync(sortie, { recursive: true });
const police = pathToFileURL(join(RACINE, "assets/clicvia-ds/fonts/noto-kufi-arabic.woff2")).href;
const carte = (svg, titre, sous) => `<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>
@font-face{font-family:K;src:url(${police}) format("woff2");font-weight:400 700}
body{margin:0;width:1200px;height:630px;position:relative;overflow:hidden;font-family:K,sans-serif;color:#fff;background:#0B1530}
.art{position:absolute;inset:0}.art svg{width:100%;height:100%}
.voile{position:absolute;inset:0;background:linear-gradient(to top,rgba(5,10,20,.9) 0,rgba(5,10,20,.55) 22%,rgba(5,10,20,0) 40%)}
.txt{position:absolute;inset-inline:64px;bottom:52px}
h1{margin:0;font-size:68px;line-height:1.35;text-shadow:0 2px 12px rgba(0,0,0,.6)}
p{margin:14px 0 0;font-size:30px;color:#FFE9A8}</style></head><body>
<div class="art">${svg}</div><div class="voile"></div><div class="txt"><h1>${titre}</h1><p>${sous}</p></div></body></html>`;

const b = await chromium.launch({ channel: "chrome" });
const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
const pages = [["accueil", join(construit, "index.html")],
  ...readdirSync(join(construit, "mashhad")).map(id => [id, join(construit, "mashhad", id, "index.html")])];
for (const [id, f] of pages) {
  if (!existsSync(f)) continue;
  const h = readFileSync(f, "utf8");
  const svg = (/<svg class="art"[\s\S]*?<\/svg>/.exec(h) || [""])[0];
  const titre = id === "accueil" ? "كأنك معه<br>سيرة النبي ﷺ" : (/<h1[^>]*>([\s\S]*?)<\/h1>/.exec(h) || [, ""])[1];
  const sous = id === "accueil" ? "مشهدًا مشهدًا، من صحيح البخاري · prophete.clicvia.com" : "كأنك معه · من صحيح البخاري · prophete.clicvia.com";
  await p.setContent(carte(svg, titre, sous)); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: join(sortie, id + ".png") });
  console.log("og", id);
}
await b.close();
