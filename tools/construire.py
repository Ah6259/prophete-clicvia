"""Construit le site prophete.clicvia.com (arabe) à partir de donnees/scenes.json et donnees/hadiths.json.

Règle du site : AUCUNE parole écrite à la main. Chaque bloc parole/qawl/verset donne un extrait SANS voyelles ('cherche') ;
il est retrouvé mot pour mot dans le hadith indiqué et affiché avec le texte exact de la source (voyelles comprises).
Introuvable = la construction s'arrête (code 1).
Usage (§ 96 : jamais dans le dossier du dépôt) : python tools/construire.py --sortie <dossier hors dépôt>
"""
import argparse, hashlib, os, html, json, re, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from langues import TXT, CHEMINS, NOMS_LANGUES, alts as _alts  # noqa: E402

# 23/12/2026 (Ahmed : « enlève français et anglais, car je n'ai personne qui peut les vérifier ») : ARABE SEULEMENT ; les traductions
# (donnees/fr.json, en.json) ne sont plus construites ni publiées tant qu'un connaisseur ne les a pas vérifiées.
TXT = {}
CHEMINS = {"ar": CHEMINS["ar"]}


def alts(*a):
    return {l: c for l, c in _alts(*a).items() if l in CHEMINS}

RACINE = Path(__file__).resolve().parent.parent
DOMAINE = "https://prophete.clicvia.com"
DATE_DEFAUT = "2026-12-21"   # date d'une scène sans « maj » (mettre « maj » dans scenes.json quand une scène change)
NOM = "كأنك معه"
COURRIEL = "prophete@clicvia.com"
SANS = re.compile("[ً-ْٰـ‎‏{}\"]")   # voyelles, tatweel, marques de sens, accolades, guillemets
E = html.escape


# ---------- recherche exacte d'un extrait dans un hadith ----------
def compter(n, acc, gen, pluriel):
    """Nombre + mot arabe accordé : 3-10 pluriel, 11-99 singulier accusatif, sinon singulier génitif (100, 200…)."""
    r = n % 100
    return f"{n} " + (pluriel if 3 <= r <= 10 else acc if r >= 11 else gen)


def normaliser(t):
    """Texte sans voyelles + table des positions d'origine (espaces regroupés)."""
    sortie, pos = [], []
    for i, c in enumerate(t):
        if SANS.match(c):
            continue
        if c.isspace():
            if sortie and sortie[-1] == " ":
                continue
            c = " "
        sortie.append(c); pos.append(i)
    return "".join(sortie), pos


def extraire(texte, cherche):
    n, pos = normaliser(texte)
    c, _ = normaliser(cherche)
    c = c.strip()
    i = n.find(c)
    if i < 0:
        return None
    debut, fin = pos[i], pos[i + len(c) - 1] + 1
    while fin < len(texte) and SANS.match(texte[fin]) and texte[fin] not in '"{}':
        fin += 1  # voyelles de la dernière lettre
    return re.sub(r"\s+", " ", re.sub("[‎‏\"{}]", "", texte[debut:fin])).strip()


def texte_complet(t):
    """Texte complet lisible : marques de sens retirées, guillemets droits -> « » alternés."""
    morceaux = re.sub("[‎‏]", "", t).split('"')
    sortie = [morceaux[0]]
    for k, m in enumerate(morceaux[1:]):
        sortie.append(" «" if k % 2 == 0 else "» ")
        sortie.append(m.strip())
    return re.sub(r"\s+", " ", "".join(sortie)).strip()


# ---------- illustrations (SVG dessiné, jamais d'image générée ; le Prophète ﷺ = cercle de lumière) ----------
CIELS = {"nuit": ("#0B1530", "#24345F", "#060B18"), "aube": ("#2A2F5C", "#E9A77A", "#1B1730"),
         "jour": ("#7FB6DE", "#F1E3C2", "#5B4630"), "crepuscule": ("#33264A", "#E58A4E", "#21162B")}


def lumiere(x, y, r=26):
    return (f'<circle cx="{x}" cy="{y}" r="{r*2.6:.0f}" fill="url(#halo)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#lum)"/>')


def illustration(ciel, terrain, petit=False, avec=True):
    lum = lumiere if avec else (lambda *a, **k: "")   # après sa mort ﷺ : pas de cercle de lumière
    haut, bas, sol = CIELS[ciel]
    d = [f'<svg class="art" viewBox="0 0 800 300" preserveAspectRatio="xMidYMid slice" role="img" '
         f'aria-label="مشهد مرسوم؛ الدائرة المضيئة ترمز إلى موضع النبي ﷺ">',
         '<defs><linearGradient id="ciel" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="{haut}"/><stop offset="1" stop-color="{bas}"/></linearGradient>'
         '<radialGradient id="lum"><stop offset="0" stop-color="#FFFDF5"/><stop offset=".55" stop-color="#FFE9A8"/>'
         '<stop offset="1" stop-color="#F2B33D" stop-opacity=".85"/></radialGradient>'
         '<radialGradient id="halo"><stop offset="0" stop-color="#FFE9A8" stop-opacity=".55"/>'
         '<stop offset="1" stop-color="#FFE9A8" stop-opacity="0"/></radialGradient></defs>',
         '<rect width="800" height="300" fill="url(#ciel)"/>']
    sous_toit = terrain in ("mosquee", "interieur")
    if ciel == "nuit":
        for k in range(40):
            x, y = (k * 197) % 800, (k * 71) % 150
            d.append(f'<circle cx="{x}" cy="{y}" r="{1 + k % 3 * .5}" fill="#fff" opacity="{.35 + (k % 4) * .15:.2f}"/>')
        if not sous_toit:
            d.append('<circle cx="660" cy="60" r="34" fill="#FFF6DC" opacity=".12"/><circle cx="660" cy="60" r="20" fill="#FFF6DC"/>')
    elif ciel in ("jour", "aube", "crepuscule") and not sous_toit:
        y = {"jour": 55, "aube": 230, "crepuscule": 215}[ciel]
        coul = {"jour": "#FFD45E", "aube": "#FFC27A", "crepuscule": "#FF9F5A"}[ciel]
        d.append(f'<circle cx="140" cy="{y}" r="56" fill="{coul}" opacity=".18"/><circle cx="140" cy="{y}" r="30" fill="{coul}"/>')
    if terrain == "montagne":
        d.append(f'<path d="M0 300 L0 230 L160 150 L300 60 L420 120 L520 90 L800 240 L800 300Z" fill="{sol}"/>'
                 '<path d="M270 175 q30 -34 60 0 v24 h-60z" fill="#000" opacity=".55"/>')
        d.append(lum(300, 182, 16))
    elif terrain == "ville":   # maisons de terre à toits plats : parapets, portes en arc, fenêtres (allumées la nuit), palmiers
        fen = "#FFC96B" if ciel == "nuit" else "#2B1E12"
        maisons = ((0, 200, 120), (115, 175, 95), (205, 215, 130), (330, 190, 110), (480, 205, 120), (595, 180, 100), (690, 200, 110))
        for x, y, w in maisons:
            d.append(f'<rect x="{x}" y="{y}" width="{w}" height="{300 - y}" fill="{sol}"/>'
                     f'<path d="M{x} {y} h{w}" stroke="#000" stroke-opacity=".25" stroke-width="5"/>'
                     f'<rect x="{x + w * .2:.0f}" y="{y + 22}" width="12" height="14" rx="2" fill="{fen}"/>'
                     f'<rect x="{x + w * .65:.0f}" y="{y + 22}" width="12" height="14" rx="2" fill="{fen}"/>'
                     f'<path d="M{x + w * .42:.0f} 300 v-30 a10 10 0 0 1 20 0 v30z" fill="#1E140B"/>')
        d.append(f'<path d="M455 300 q6 -60 -2 -110" stroke="{sol}" stroke-width="8" fill="none"/>'
                 f'<path d="M453 190 q-34 4 -46 26 M453 190 q34 4 46 26 M453 190 q-24 -18 -44 -10 M453 190 q24 -18 44 -10" stroke="{sol}" stroke-width="6" fill="none" stroke-linecap="round"/>'
                 '<rect x="0" y="288" width="800" height="12" fill="#000" opacity=".25"/>')
        d.append(lum(400, 262, 18))
    elif terrain == "kaaba":
        d.append(f'<path d="M0 300 V255 Q400 235 800 255 V300Z" fill="{sol}"/>'
                 '<path d="M330 252 V170 L410 155 L470 172 V250 L410 262Z" fill="#111"/>'
                 '<path d="M330 186 L410 171 L470 188 V195 L410 178 L330 193Z" fill="#C9A227"/>'
                 '<path d="M410 155 V262" stroke="#000" stroke-width="2"/>')
        d.append(lum(560, 232, 18))
    elif terrain == "desert":   # dunes en trois couches, petite caravane au loin, rochers
        d.append(f'<path d="M0 300 V205 Q140 170 290 200 T600 190 T800 200 V300Z" fill="{sol}" opacity=".55"/>'
                 f'<path d="M0 300 V228 Q170 200 360 226 T800 222 V300Z" fill="{sol}" opacity=".8"/>'
                 f'<path d="M0 300 V252 Q220 226 420 252 T800 246 V300Z" fill="{sol}"/>')
        chameau = ('<path d="M{x} 206 q2 -10 9 -10 q4 -8 9 0 q3 -6 8 -2 l4 -8 q3 -2 4 2 l-3 10 q-2 6 -6 8 v10 h-2 v-9 h-14 v9 h-2 v-10 q-5 -2 -7 0z" '
                   'fill="#1A120A" opacity=".8"/>')
        d.append("".join(chameau.format(x=x) for x in (560, 600, 640)))
        d.append(f'<ellipse cx="160" cy="262" rx="28" ry="10" fill="#000" opacity=".25"/><ellipse cx="700" cy="270" rx="18" ry="7" fill="#000" opacity=".25"/>')
        d.append(lum(430, 236, 18))
    elif terrain == "palmiers":   # palmeraie : troncs annelés, palmes pleines, puits de pierre
        d.append(f'<path d="M0 300 V245 Q400 225 800 245 V300Z" fill="{sol}"/>')
        for x, h, s in ((60, 135, 1), (150, 100, -1), (250, 120, 1), (560, 140, -1), (650, 105, 1), (740, 125, -1)):
            top = 245 - h
            d.append(f'<path d="M{x} 248 Q{x + 8 * s} {top + 50} {x + 3 * s} {top}" stroke="{sol}" stroke-width="8" fill="none"/>'
                     + "".join(f'<path d="M{x - 4} {y} h8" stroke="#000" stroke-opacity=".25" stroke-width="2"/>' for y in range(top + 20, 245, 14))
                     + "".join(f'<path d="M{x + 3 * s} {top} q{dx} {dy} {dx * 1.6:.0f} {dy * 2 + 26}" stroke="{sol}" stroke-width="7" fill="none" stroke-linecap="round"/>'
                               for dx, dy in ((-34, 2), (34, 2), (-24, -14), (24, -14), (-10, -16), (10, -16))))
        d.append('<ellipse cx="400" cy="246" rx="46" ry="9" fill="#6E6152"/><rect x="354" y="214" width="92" height="32" fill="#8C7D69"/>'
                 + "".join(f'<path d="M354 {y} h92" stroke="#5E5244" stroke-width="2"/>' for y in (224, 235)) +
                 '<ellipse cx="400" cy="214" rx="46" ry="9" fill="#9E8F7A"/><ellipse cx="400" cy="214" rx="34" ry="6" fill="#1E1A14"/>'
                 '<path d="M362 214 V176 M438 214 V176 M356 176 H444" stroke="#4A3A26" stroke-width="5"/>')
        d.append(lum(470, 232, 18))
    elif terrain == "interieur":   # pièce en terre : poutres de palmier, fenêtre en arc (cadre, barreaux, ciel dehors), niche à lampe, natte
        dehors = {"nuit": '<path d="M648 92a14 14 0 1 0 10 24a11 11 0 1 1 -10 -24z" fill="#F6EBC8"/>'
                          '<circle cx="585" cy="88" r="1.6" fill="#fff"/><circle cx="604" cy="112" r="1.2" fill="#fff"/><circle cx="660" cy="150" r="1.3" fill="#fff"/>',
                  "jour": '<circle cx="650" cy="100" r="16" fill="#FFE7A3"/>',
                  "aube": '<circle cx="640" cy="178" r="18" fill="#FFD7A0"/>',
                  "crepuscule": '<circle cx="600" cy="176" r="18" fill="#FFB26B"/>'}[ciel]
        jour_clair = ciel in ("jour", "aube")
        d.append('<defs><linearGradient id="mur" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6E5234"/><stop offset="1" stop-color="#4B3723"/></linearGradient>'
                 '<radialGradient id="lampe"><stop offset="0" stop-color="#FFD27A" stop-opacity=".55"/><stop offset="1" stop-color="#FFD27A" stop-opacity="0"/></radialGradient>'
                 '<clipPath id="baie"><path d="M565 196V112a55 55 0 0 1 110 0V196Z"/></clipPath></defs>')
        # dehors (dans la baie) : ciel du moment, astre, palmier
        d.append('<g clip-path="url(#baie)">' + dehors +
                 '<path d="M612 200 q4 -40 -2 -70" stroke="#1E1710" stroke-width="5" fill="none"/>'
                 '<path d="M610 130 q-26 2 -36 20 M610 130 q26 2 36 20 M610 130 q-18 -14 -34 -8 M610 130 q18 -14 34 -8" stroke="#1E1710" stroke-width="4" fill="none" stroke-linecap="round"/></g>')
        # mur percé de la baie, poutres, niche et lampe
        d.append('<path d="M0 0H800V300H0Z M565 196V112a55 55 0 0 1 110 0V196Z" fill="url(#mur)" fill-rule="evenodd"/>'
                 '<ellipse cx="250" cy="90" rx="120" ry="40" fill="#fff" opacity=".035"/><ellipse cx="470" cy="160" rx="90" ry="30" fill="#000" opacity=".05"/>'
                 '<rect x="0" y="0" width="800" height="16" fill="#2E2115"/>'
                 + "".join(f'<circle cx="{x}" cy="22" r="7" fill="#3A2A1A"/>' for x in range(40, 800, 90)) +
                 '<path d="M565 196V112a55 55 0 0 1 110 0V196" fill="none" stroke="#2B1D10" stroke-width="9"/>'
                 '<path d="M601 70V196M639 70V196M565 140H675" stroke="#2B1D10" stroke-width="3.5" clip-path="url(#baie)"/>'
                 '<rect x="552" y="194" width="136" height="11" rx="2" fill="#86643A"/>'
                 '<path d="M78 176V112a32 32 0 0 1 64 0V176Z" fill="#33251A"/><circle cx="110" cy="138" r="46" fill="url(#lampe)"/>'
                 '<path d="M94 166h32l-5 10h-22z M98 160h24v6h-24z" fill="#B9874C"/><path d="M122 162q10 -2 12 -8" stroke="#B9874C" stroke-width="3" fill="none"/>'
                 '<path d="M110 140c7 7 5 15 0 18c-5 -3 -7 -11 0 -18z" fill="#FFC95C"/>')
        if jour_clair:   # rayon de jour qui entre par la fenêtre
            d.append('<path d="M570 196 L690 196 L560 262 L380 262Z" fill="#FFF3D0" opacity=".10"/>')
        # sol, banquette basse, natte tressée
        d.append('<rect x="0" y="250" width="800" height="50" fill="#3A2B1B"/>'
                 '<rect x="0" y="222" width="150" height="30" rx="4" fill="#5E4428"/><rect x="0" y="216" width="150" height="10" rx="4" fill="#8C6A3E"/>'
                 '<path d="M190 252 L560 252 L600 296 L150 296Z" fill="#A5844F"/>'
                 + "".join(f'<path d="M{190 - k * 4} {256 + k * 4} H{560 + k * 4}" stroke="#6E5530" stroke-width="1" opacity=".45"/>' for k in range(10)) +
                 '<path d="M190 252 L150 296 M560 252 L600 296" stroke="#6E5530" stroke-width="2"/>')
        d.append(lum(370, 206, 20))
    elif terrain == "mosquee":    # mosquée du Prophète ﷺ : toit de palmes, piliers en troncs, minbar à 3 marches, sol de cailloux
        d.append('<rect x="0" y="130" width="800" height="132" fill="#7A6043"/>'
                 + "".join(f'<path d="M0 {y} H800" stroke="#5E4830" stroke-width="1.5"/>' for y in range(146, 262, 16))
                 + "".join(f'<path d="M{x + (y // 16 % 2) * 20} {y} v16" stroke="#5E4830" stroke-width="1.5"/>' for y in range(130, 258, 16) for x in range(0, 800, 40)))
        d.append('<rect x="0" y="0" width="800" height="44" fill="#4A3A22"/>'
                 + "".join(f'<path d="M{x} 44 q8 14 0 26 M{x + 10} 44 q-6 12 2 22" stroke="#6B5530" stroke-width="3" fill="none"/>' for x in range(0, 800, 26)))
        for x in (60, 220, 380, 540, 700):
            d.append(f'<rect x="{x}" y="44" width="24" height="216" fill="#5A4428"/>'
                     + "".join(f'<path d="M{x} {y} h24" stroke="#3E2E1A" stroke-width="2"/>' for y in range(64, 260, 22)))
        d.append('<path d="M130 262V220h22v14h22v14h22v14Z" fill="#7A5A34"/><path d="M130 220h22" stroke="#4A3620" stroke-width="3"/>')
        d.append('<rect x="0" y="258" width="800" height="42" fill="#B99A6A"/>'
                 + "".join(f'<circle cx="{(k * 53) % 800}" cy="{266 + (k * 7) % 30}" r="{1.5 + k % 3}" fill="#8C7048" opacity=".6"/>' for k in range(60)))
        d.append(lum(470, 222, 18))
    d.append("</svg>")
    return "".join(d)


# ---------- gabarit ----------
# textes de l'en-tête et du pied de page, par langue (§ 73 : une page = une langue ; § 73.6 hreflang entre les versions)
UI = {
    "ar": {"dir": "rtl", "locale": "ar_AR", "saut": "تخطَّ إلى المحتوى", "nom": NOM, "accueil": "/", "menu": "القائمة",
           "liens": '<a href="/#mashahid">المشاهد</a><a href="/manhaj/">المنهج</a>', "theme": "الوضع الداكن", "partager": "شارك هذه الصفحة",
           "partager_t": "شارك",
           "pied": """<p>كل كلام النبي ﷺ في هذا الموقع منقول حرفيًا من صحيح البخاري، مع رقم الحديث ورابط إليه. النص السردي من كتابة الموقع لتقريب المشهد.</p>
<p><a href="/manhaj/">المنهج</a> · <a href="/khososiya/">الخصوصية</a> · <a href="/shorout/">شروط الاستعمال</a> · <!--email_off--><a href="mailto:{c}">رأيك</a><!--/email_off--></p>
<p>موقع من <a href="https://clicvia.com/ar/" data-goatcounter-click="lien-site/portail">Clicvia</a></p>"""},
}
for _l, _x in TXT.items():
    UI[_l] = {k: _x[k] for k in ("nom", "dir", "locale", "saut", "menu", "liens", "theme", "partager", "partager_t", "pied")}
    UI[_l]["accueil"] = CHEMINS[_l]["accueil"]


def page(titre, description, chemin, corps, empreinte, index=True, og="accueil", jsonld=None, lang="ar", alts_=None):
    """alts_ = {langue: adresse} de la même page dans chaque langue (absente : le lien de langue mène à l'accueil de cette langue)."""
    u = UI[lang]
    alts_ = alts_ or {lang: chemin}
    if lang != "ar" and len(titre) > 60:   # liens_langues.py : titre ≤ 60 caractères (70 en arabe)
        titre = titre.split(" — ")[0]
    url = DOMAINE + chemin
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    lien_langue = "".join(f'<a class="langue" href="{alts_.get(l, CHEMINS[l]["accueil"])}" lang="{l}" hreflang="{l}" '
                          f'data-goatcounter-click="langue/{l}">{NOMS_LANGUES[l]}</a>' for l in CHEMINS if l != lang)
    hl = "".join(f'<link rel="alternate" hreflang="{l}" href="{DOMAINE + c}">' for l, c in alts_.items())
    hl += f'<link rel="alternate" hreflang="x-default" href="{DOMAINE + alts_.get("ar", chemin)}">'
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{u['dir']}" data-theme-defaut="dark">
<head>
<meta charset="utf-8">
<meta http-equiv="content-language" content="{lang}">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(titre)}</title>
<meta name="description" content="{E(description)}">
<link rel="canonical" href="{url}">
{'' if index else '<meta name="robots" content="noindex">'}
<meta property="og:title" content="{E(titre)}">
<meta property="og:description" content="{E(description)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{u['locale']}">
<meta property="og:type" content="website">
<meta property="og:image" content="{DOMAINE}/assets/og/{og}.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{hl}
{ld}
<meta name="color-scheme" content="light dark">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' https://gc.zgo.at; connect-src 'self' https://prix-eaux-tunisie.goatcounter.com; media-src 'self'; img-src 'self' data: https://prix-eaux-tunisie.goatcounter.com; style-src 'self'; font-src 'self'; base-uri 'self'; form-action 'self'">
<link rel="icon" href="/assets/icone.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/clicvia-ds/clicvia-ds.css?v={empreinte['ds']}">
<link rel="stylesheet" href="/assets/site.css?v={empreinte['site']}">
<script src="/assets/theme.js?v={empreinte['theme']}"></script>
</head>
<body>
<a class="saut" href="#contenu">{u['saut']}</a>
<header class="ds-entete"><div class="ds-entete-in">
<a class="ds-logo logo" href="{u['accueil']}" translate="no"><span class="point" aria-hidden="true"></span>{u['nom']}</a>
<nav class="menu" aria-label="{u['menu']}">{u['liens']}{lien_langue}
<button class="theme-btn partager" type="button" hidden aria-label="{u['theme']}" data-goatcounter-click="bouton/theme"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="lune" d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9z"/><g class="soleil"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></g></svg></button><button class="partager" type="button" aria-label="{u['partager']}" title="{u['partager_t']}" data-goatcounter-click="bouton/partager"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg></button></nav>
</div></header>
<main id="contenu">
{corps}
</main>
<footer class="ds-pied"><div class="ds-pied-in">
{u['pied'].replace('{c}', COURRIEL)}
</div></footer>
<script src="/assets/partage.js?v={empreinte['partage']}" defer></script>
<script src="/assets/memoire.js?v={empreinte['memoire']}" defer></script>
<script src="/assets/stats.js?v=1"></script>
<script data-goatcounter="https://prix-eaux-tunisie.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
"""


def dire(t):
    """Texte prononcé par la voix de l'appareil : ﷺ dit en toutes lettres, guillemets et signes retirés."""
    return re.sub(r"\s+", " ", re.sub("[«»﴿﴾*]", "", t.replace("ﷺ", " صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ"))).strip()


HARAKAT = re.compile("[\u064B-\u0652\u0670]")
# 23/12/2026 (Ahmed, PROPHETE.VERIF) : une parole n'est publiée que si elle est (1) dans les 3 copies de Bukhari (verification.json,
# jamais 2 sur 3 même avec une variante écrite : « si moins de 3 copies, tu n'aurais pas dû l'utiliser ») et (2) vérifiée lettre par
# lettre avec voyelles contre sunnah.com (verification_lettres.json) ; voyelles différentes = affichée SANS voyelles (rien d'incertain).
VERIF3, LETTRES = {}, {}


def cle_bloc(b):
    return hashlib.sha1(f'{b["hadith"]}|{b["cherche"]}'.encode("utf-8")).hexdigest()[:12]
VOY = {}   # donnees/voyelles.json : récit vocalisé, SEULEMENT pour la voix (21/12/2026, Ahmed) ; l'écran garde le texte d'origine


def voc(sid, champ, t, i=None):
    """Version vocalisée de t pour la voix ; refusée si une seule lettre diffère du texte affiché."""
    v = VOY.get(sid, {}).get(champ)
    if i is not None:
        v = (v or {}).get(str(i))
    if not v:
        raise SystemExit(f"[{sid}] voyelles.json : {champ}{'' if i is None else ' ' + str(i)} sans version vocalisée")
    if HARAKAT.sub("", v) != HARAKAT.sub("", t):
        raise SystemExit(f"[{sid}] voyelles.json : {champ}{'' if i is None else ' ' + str(i)} ne correspond plus au texte affiché")
    return v


def bloc_html(b, hadiths, sid, i=None):
    if b["type"] == "recit":
        return f'<p class="recit">{E(b["texte"])}</p>'
    h = hadiths.get(str(b["hadith"]))
    if not h:
        raise SystemExit(f"[{sid}] hadith {b['hadith']} absent de donnees/hadiths.json : lancer tools/importer_hadiths.py")
    t = extraire(h["texte"], b["cherche"])
    if not t:
        raise SystemExit(f"[{sid}] INTROUVABLE mot pour mot dans Bukhari {b['hadith']} : « {b['cherche']} »")
    v3, vl = VERIF3.get(cle_bloc(b)), LETTRES.get(cle_bloc(b))
    if not v3 or v3.get("nb") != 3:
        raise SystemExit(f"[{sid}] Bukhari {b['hadith']} : pas trouvé dans les 3 copies (tools/verifier_sources.py) : jamais publié")
    if not vl:
        raise SystemExit(f"[{sid}] Bukhari {b['hadith']} : pas vérifié lettre par lettre (tools/verifier_lettres.py)")
    if vl["etat"] != "identique":
        t = HARAKAT.sub("", t)
    # 21/12/2026 (Ahmed) : la référence n'est écrite QU'UNE FOIS, sous la citation ; elle ouvre le texte complet sur sunnah.com
    # (plus de partie « المصدر » en bas de la scène : jamais deux fois la même chose sur un écran)
    lien = (f'<a class="ref" href="https://sunnah.com/bukhari:{b["hadith"]}" rel="noopener" '
            f'data-goatcounter-click="sortie/sunnah-{b["hadith"]}">البخاري {b["hadith"]}</a>')
    if b.get("variante"):   # écart entre les copies de Bukhari (tools/verifier_sources.py) : toujours affiché, jamais caché
        lien += f'<p class="variante">اختلاف بين النسخ: {E(b["variante"])}</p>'
    if b["type"] == "parole":
        return (f'<figure class="parole"><figcaption><span class="point" aria-hidden="true"></span>قال رسول الله ﷺ</figcaption>'
                f'<blockquote class="ds-coran">«{E(t)}»</blockquote>{lien}</figure>')
    if b["type"] == "qawl":
        return (f'<figure class="qawl"><figcaption>{E(b["qui"])}</figcaption>'
                f'<blockquote class="ds-coran">«{E(t)}»</blockquote>{lien}</figure>')
    if b["type"] == "verset":
        if not re.fullmatch(r"\d{6}( \d{6})*", b.get("ayat", "")):
            raise SystemExit(f"[{sid}] verset sans « ayat » (sourate+verset, ex. 096001) : jamais lu par une voix de synthèse")
        return f'<figure class="verset"><blockquote class="ds-coran">﴿{E(t)}﴾</blockquote>{lien}</figure>'
    raise SystemExit(f"[{sid}] type inconnu : {b['type']}")


def dire_tr(t, lang):
    """Texte traduit prononcé par la voix de l'appareil : ﷺ dit en toutes lettres, signes retirés."""
    t = t.replace("(ﷺ)", "ﷺ").replace("ﷺ", TXT[lang]["saw"]).replace("`", "")
    return re.sub(r"\s+", " ", re.sub(r"[«»“”\"*\[\]]", "", t)).replace(" ,", ",").replace(",,", ",").strip()


def montrer_tr(t):
    """Citation affichée : seul le ` (ʿayn de la translittération) devient ʿ ; aucun mot changé."""
    return t.replace("`", "ʿ")


def bloc_tr(lang, ar, b, hadiths, sid, versets):
    x = TXT[lang]; g1, g2 = x["guil"]
    if ar["type"] == "recit":
        if not isinstance(b, str):
            raise SystemExit(f"[{sid}] {lang}.json : récit attendu")
        return f'<p class="recit" data-lire="{E(dire_tr(b, lang))}">{E(b)}</p>'
    n = ar["hadith"]
    t = extraire(hadiths[str(n)]["texte"], ar["cherche"])
    ref = (f'<a class="ref" href="https://sunnah.com/bukhari:{n}" rel="noopener" '
           f'data-goatcounter-click="sortie/sunnah-{n}">Sahih al-Bukhari {n}</a>')
    var_ar = f'<p class="variante" lang="ar" dir="rtl">اختلاف بين النسخ: {E(ar["variante"])}</p>' if ar.get("variante") else ""
    if ar["type"] == "verset":
        sens = versets.get(ar["ayat"])
        if not sens:
            raise SystemExit(f"[{sid}] {lang}.json : sens du verset {ar['ayat']} absent (QuranEnc)")
        return (f'<figure class="verset" data-ayat="{ar["ayat"]}"><blockquote class="ds-coran" lang="ar" dir="rtl">﴿{E(t)}﴾</blockquote>'
                f'<p class="sens">{E(sens)}</p><p class="ref">{x["sens"]} · {ref}</p>{var_ar}</figure>')
    if not isinstance(b, dict) or not b.get(lang):
        raise SystemExit(f"[{sid}] {lang}.json : citation attendue ({ar['type']})")
    var = f'<p class="variante">{E(b["variante"][:1].upper() + b["variante"][1:])}</p>' if b.get("variante") else ""
    orig = f'<p class="orig" lang="ar" dir="rtl">«{E(t)}»</p>'
    cit = f'<blockquote class="cit">{g1}{E(montrer_tr(b[lang]))}{g2}</blockquote>{var}{orig}{var_ar}{ref}</figure>'
    if ar["type"] == "parole":
        return (f'<figure class="parole" data-lire="{E(dire_tr(x["il_a_dit"] + " : " + b[lang], lang))}"><figcaption>'
                f'<span class="point" aria-hidden="true"></span>{x["il_a_dit"]}</figcaption>' + cit)
    if not b.get("qui"):
        raise SystemExit(f"[{sid}] {lang}.json : « qui » manquant pour une parole de compagnon")
    return f'<figure class="qawl" data-lire="{E(dire_tr(b["qui"] + " : " + b[lang], lang))}"><figcaption>{E(b["qui"])}</figcaption>' + cit


VERIF = ('<p class="verif">✓ كل نص منقول في هذا المشهد تحقّقنا منه حرفًا بحرف في ثلاث نسخ مستقلة من صحيح البخاري: '
         '<a href="https://github.com/fawazahmed0/hadith-api" rel="noopener">fawazahmed0</a>، '
         '<a href="https://github.com/AhmedBaset/hadith-json" rel="noopener">نص sunnah.com</a>، '
         '<a href="https://github.com/mhashim6/Open-Hadith-Data" rel="noopener">Open-Hadith-Data</a>. '
         '<a href="/manhaj/">كيف؟</a></p>')


def construire(sortie):
    scenes = json.loads((RACINE / "donnees/scenes.json").read_text(encoding="utf-8"))
    hadiths = json.loads((RACINE / "donnees/hadiths.json").read_text(encoding="utf-8"))["hadiths"]
    VERIF3.update(json.loads((RACINE / "donnees/verification.json").read_text(encoding="utf-8"))["paroles"])
    LETTRES.update(json.loads((RACINE / "donnees/verification_lettres.json").read_text(encoding="utf-8"))["textes"])
    if sortie.exists():
        shutil.rmtree(sortie)
    shutil.copytree(RACINE / "assets", sortie / "assets")
    emp = {"ds": hashlib.sha1((RACINE / "assets/clicvia-ds/clicvia-ds.css").read_bytes()).hexdigest()[:8],
           "theme": hashlib.sha1((RACINE / "assets/theme.js").read_bytes()).hexdigest()[:8],
           "partage": hashlib.sha1((RACINE / "assets/partage.js").read_bytes()).hexdigest()[:8],
           "memoire": hashlib.sha1((RACINE / "assets/memoire.js").read_bytes()).hexdigest()[:8],
           "site": hashlib.sha1((RACINE / "assets/site.css").read_bytes()).hexdigest()[:8]}
    liste = scenes["scenes"]
    nb_h = len({n for s in liste for n in s["hadiths"]})
    nb_p = sum(1 for s in liste for b in s["blocs"] if b["type"] == "parole")
    urls = ["/"]
    maj = {}
    PARCOURS = {"kubra": ("المحطات الكبرى في حياته ﷺ", "من غار حراء إلى الوداع، بالترتيب"),
                "yawm": ("يومه ﷺ بالتفصيل", "يوم كامل معه: في بيته، في المسجد، في السوق، عند المريض… لتعيش مثله")}
    par = lambda s: "yawm" if s["chapitre"] == "yawm" else "kubra"
    chemins = {p: [s for s in liste if par(s) == p] for p in PARCOURS}

    def ecrire(chemin, contenu):
        f = sortie / chemin.strip("/") / "index.html" if chemin != "/404" else sortie / "404.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(contenu, encoding="utf-8", newline="\n")

    # pages des scènes
    for k, s in enumerate(liste):
        chemin = f"/mashhad/{s['id']}/"
        urls.append(chemin)
        blocs = "\n".join(bloc_html(b, hadiths, s["id"], i) for i, b in enumerate(s["blocs"]))
        p = par(s); ch = chemins[p]; j = ch.index(s)
        prec = ch[j - 1] if j else None
        suiv = ch[j + 1] if j + 1 < len(ch) else None
        autre = "yawm" if p == "kubra" else "kubra"
        if suiv:
            accroche = s.get("suite") or suiv["resume"]
            teaser = (f'<a class="ds-carte prochain" href="/mashhad/{suiv["id"]}/" data-goatcounter-click="lien-site/suivant-{suiv["id"]}"'
                      f'>'
                      f'<span class="accroche">{E(accroche)}</span>'
                      f'<span class="aller">المشهد التالي: {E(suiv["titre"])} ←</span></a>')
        else:
            teaser = (f'<a class="ds-carte prochain" href="/mashhad/{chemins[autre][0]["id"]}/" data-goatcounter-click="lien-site/parcours-{autre}"'
                      f'>'
                      + (f'<span class="accroche">{E(s["suite"])}</span>' if s.get("suite") else "")
                      + f'<span class="res">انتهى هذا الطريق. {E(PARCOURS[autre][1])}</span>'
                      f'<span class="aller">تابع مع: {E(PARCOURS[autre][0])} ←</span></a>')
        nav = '<nav class="suite" aria-label="المشاهد">'
        nav += f'<a href="/mashhad/{prec["id"]}/">→ {E(prec["titre"])}</a>' if prec else "<span></span>"
        nav += f'<a href="/#{p}">كل مشاهد هذا الطريق</a></nav>'
        chap = next(c for c in scenes["chapitres"] if c["id"] == s["chapitre"])
        lecon = (f'<aside class="lecon"><h2>ما تتعلّمه من هذا المشهد</h2><p>{E(s["lecon"])}</p>'
                 f'<p class="note">هذه الفقرة من كتابة الموقع، وليست من نص الحديث.</p></aside>') if s.get("lecon") else ""
        legende = ('<p class="legende">بعد وفاته ﷺ لا تظهر الدائرة المضيئة في المشهد.</p>' if s.get("sans_lumiere") else
                   '<p class="legende"><span class="point" aria-hidden="true"></span>الدائرة المضيئة ترمز إلى موضع النبي ﷺ؛ لا نصوّره احترامًا.</p>')
        corps = (f'<div class="scene-art">{illustration(s["ciel"], s["terrain"], avec=not s.get("sans_lumiere"))}</div>'
                 f'<article class="lecture"><p class="chap">{E(PARCOURS[p][0])} · {E(chap["titre"])} · المشهد {j + 1} من {len(ch)}</p>'
                 f'<h1>{E(s["titre"])}</h1><p class="meta">{E(s["lieu"])} · {E(s["temps"])}</p>'
                 f'<p class="outils-scene"></p>'
                 f'{blocs}{lecon}{teaser}{nav}</article>')
        maj[chemin] = s.get("maj", DATE_DEFAUT)
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": s["titre"], "inLanguage": "ar", "url": DOMAINE + chemin,
              "description": s["resume"], "image": f"{DOMAINE}/assets/og/{s['id']}.png", "dateModified": maj[chemin],
              "isPartOf": {"@type": "WebSite", "name": NOM, "url": DOMAINE + "/"},
              "publisher": {"@type": "Organization", "name": "Clicvia", "url": "https://clicvia.com/"},
              "citation": [{"@type": "CreativeWork", "name": f"صحيح البخاري {n}", "url": f"https://sunnah.com/bukhari:{n}"} for n in s["hadiths"]]}
        ecrire(chemin, page(f'{s["titre"]} — {NOM}، سيرة النبي ﷺ', f'{s["resume"]} مشهد من حياة النبي ﷺ من صحيح البخاري.', chemin, corps, emp,
                            og=s["id"], jsonld=ld, alts_=alts("scene", s["id"])))

    # accueil
    def carte(s):
        n = chemins[par(s)].index(s) + 1
        return (f'<li><a class="ds-carte scene" href="/mashhad/{s["id"]}/" data-goatcounter-click="lien-site/mashhad-{s["id"]}">'
                f'<span class="num">{n}</span><span><strong>{E(s["titre"])}</strong>'
                f'<span class="lieu">{E(s["lieu"])}</span><span class="res">{E(s["resume"])}</span></span></a></li>')
    sections = {"kubra": [], "yawm": []}
    for c in scenes["chapitres"]:
        items = [s for s in liste if s["chapitre"] == c["id"]]
        if not items:
            continue
        if c.get("themes"):
            for th in c["themes"]:
                its = [s for s in items if s.get("theme") == th["id"]]
                if its:
                    sections["yawm"].append(f'<h3 class="chap-titre">{E(th["titre"])}</h3><ol class="scenes">'
                                            + "".join(carte(s) for s in its) + "</ol>")
        else:
            sections["kubra"].append(f'<h3 class="chap-titre">{E(c["titre"])} <small>{E(c["sous"])}</small></h3><ol class="scenes">'
                                     + "".join(carte(s) for s in items) + "</ol>")
    choix = "".join(
        f'<a class="ds-carte porte" href="#{p}" data-goatcounter-click="bouton/parcours-{p}"><strong>{E(PARCOURS[p][0])}</strong>'
        f'<span class="res">{E(PARCOURS[p][1])}</span><span class="petit">{compter(len(chemins[p]), "مشهدًا", "مشهد", "مشاهد")} ←</span></a>' for p in ("yawm", "kubra"))   # Ahmed 21/12 : la vie de tous les jours EN PREMIER
    cartes = [f'<h2 id="yawm">{E(PARCOURS["yawm"][0])}</h2><p class="ajout">يوم كامل معه ﷺ، من الفجر إلى الليل: كيف كان يعيش، لنعيش مثله.</p>'] + sections["yawm"] + \
             [f'<h2 id="kubra">{E(PARCOURS["kubra"][0])}</h2>'] + sections["kubra"]
    def suffixer(svg, s):   # deux dessins dans la même page : identifiants de dégradés distincts
        for i in ("ciel", "lum", "halo"):
            svg = svg.replace(f'id="{i}"', f'id="{i}{s}"').replace(f"url(#{i})", f"url(#{i}{s})")
        return svg
    def astre(svg, nuit):   # 21/12/2026 (Ahmed) : soleil (clair) / lune (sombre) DANS la partie visible au téléphone (centre du dessin)
        a = ('<circle cx="345" cy="48" r="22" fill="#FFF6DC" opacity=".12"/><circle cx="345" cy="48" r="12" fill="#FFF6DC"/>'
             '<circle cx="351" cy="44" r="10" fill="#0D1834"/>' if nuit else
             '<circle cx="345" cy="48" r="26" fill="#FFD45E" opacity=".25"/><circle cx="345" cy="48" r="14" fill="#FFC93C"/>')
        i = svg.index("/>", svg.index('<rect width="800" height="300"')) + 2
        return svg[:i] + a + svg[i:]
    corps = (f'<section class="haut"><div class="haut-art clair" aria-hidden="true">{astre(suffixer(illustration("jour", "montagne"), "j"), False).replace("#5B4630", "#E4CFA6").replace('fill="#FFF4D6" opacity=".8"', 'fill="#FFD86B"')}</div>'
             f'<div class="haut-art sombre">{astre(suffixer(illustration("nuit", "montagne"), "n"), True)}</div><div class="haut-txt">'
             f'<h1>كأنك معه<br>سيرة النبي ﷺ</h1>'
             f'<p class="phrase">عِش حياته ﷺ مشهدًا مشهدًا، وكل كلمة قالها من صحيح البخاري.</p>'
             f'<p class="choix-titre">من أين تبدأ؟</p><div class="portes">{choix}</div>'
             f'<p class="raccourcis"><a href="/manhaj/">كيف كُتب هذا الموقع؟</a></p></div></section>'
             f'<section class="lecture" id="mashahid"><div class="a-savoir"><p class="legende"><span class="point" aria-hidden="true"></span>'
             f'في كل مشهد، الدائرة المضيئة ترمز إلى موضع النبي ﷺ؛ لا نصوّره احترامًا.</p>'
             f'</div>{"".join(cartes)}'   # 21/12/2026 (Ahmed) : ligne des chiffres et ligne « vérifié dans 3 copies » retirées de l'accueil (expliqué dans /manhaj/)
             f'<p class="ajout">تُضاف مشاهد جديدة تباعًا، بالترتيب.</p>'
             f'<p class="ajout"><a href="/video/" data-goatcounter-click="lien-site/video">▶ فيديو تعريفي بالموقع</a></p></section>')
    ecrire("/", page(f"{NOM} — سيرة النبي ﷺ من صحيح البخاري، مشهدًا مشهدًا",
                     "عِش سيرة النبي ﷺ كأنك تراه: مشاهد مرتبة من حياته، وكل كلمة قالها منقولة حرفيًا من صحيح البخاري مع رقم الحديث.", "/", corps, emp,
                     jsonld={"@context": "https://schema.org", "@type": "WebSite", "name": NOM, "url": DOMAINE + "/", "inLanguage": "ar",
                             "description": "سيرة النبي ﷺ من صحيح البخاري، مشهدًا مشهدًا",
                             "publisher": {"@type": "Organization", "name": "Clicvia", "url": "https://clicvia.com/"}}, alts_=alts("accueil")))

    # pages fixes
    fixes = {
        "/manhaj/": ("المنهج", "كيف كُتبت مشاهد هذا الموقع: كلام النبي ﷺ منقول حرفيًا من صحيح البخاري، والنص السردي من كتابة الموقع، ولا تصوير له ﷺ.", """<h1>كيف كُتب هذا الموقع؟</h1>
<p>١. <strong>كلام النبي ﷺ لا يُكتب بأيدينا.</strong> كل ما يظهر في إطار «قال رسول الله ﷺ» منقول حرفيًا، بالتشكيل، من صحيح الإمام البخاري. برنامج الموقع يبحث عن الجملة في نص الحديث نفسه، وإن لم يجدها حرفًا بحرف لا يُنشر المشهد.</p>
<p>٢. <strong>كلام الصحابة والآيات</strong> منقولة كذلك من نص الحديث، مع رقمه.</p>
<p>٣. <strong>النص السردي</strong> (المكان، الوقت، ما «تراه» أنت) من كتابة الموقع، ليقرّب لك المشهد. يبقى في حدود ما يذكره الحديث، ويظهر بخط مختلف حتى لا يختلط بالرواية.</p>
<p>٤. <strong>لا نصوّر النبي ﷺ</strong>، لا وجهًا ولا جسدًا. موضعه في المشهد دائرة من الضوء، رمزًا فقط.</p>
<p>٥. <strong>ثلاث نسخ للتحقق.</strong> قبل نشر أي مشهد، يبحث برنامج الموقع عن كل جملة منقولة في ثلاث نسخ كاملة ومستقلة من صحيح البخاري:</p>
<ul>
<li><a href="https://github.com/fawazahmed0/hadith-api" rel="noopener">fawazahmed0/hadith-api</a>: النص المشكول الذي يعرضه الموقع، بأرقام sunnah.com.</li>
<li><a href="https://github.com/AhmedBaset/hadith-json" rel="noopener">hadith-json</a>: نص موقع <a href="https://sunnah.com/bukhari" rel="noopener">sunnah.com</a>.</li>
<li><a href="https://github.com/mhashim6/Open-Hadith-Data" rel="noopener">Open-Hadith-Data</a>: قاعدة أخرى كاملة للكتب التسعة.</li>
</ul>
<p>لا يُنشر نص إلا إذا وُجد بكلماته في النسخ الثلاث كلها؛ وما وُجد في نسختين فقط حُذف.</p>
<p>ثم يُقابَل النص المعروض حرفًا بحرف، بالتشكيل وعلامات الترقيم، بنص sunnah.com. إن اختلف التشكيل في حرف واحد، يُعرض النص بلا تشكيل، حتى لا ننسب إلى النبي ﷺ حركةً غير ثابتة.</p>
<p>٦. <strong>الأرقام</strong> هي أرقام الأحاديث كما في sunnah.com، ورقم الحديث تحت كل قول رابطٌ إلى نصه الكامل.</p>
<p>٧. <strong>التواريخ</strong> تقريبية، للمساعدة على ترتيب المشاهد.</p>
<p>إن رأيت خطأ، فاكتب إلينا: <!--email_off--><a href="mailto:""" + COURRIEL + '">' + COURRIEL + "</a><!--/email_off--></p>"),
        "/khososiya/": ("الخصوصية", "سياسة الخصوصية لموقع كأنك معه: لا حساب، لا ملفات تعريف ارتباط، وعدّ مجهول الهوية للزيارات فقط.", """<h1>الخصوصية</h1>
<p>لا نطلب منك أي معلومة، ولا نستعمل ملفات تعريف الارتباط (cookies).</p>
<p>نعدّ الزيارات عدًّا مجهول الهوية (GoatCounter)، دون تتبّعك ودون حفظ عنوانك.</p>
<p>إن كتبت إلينا عبر البريد، نستعمل رسالتك للرد عليك فقط، ولا نعطيها لأحد، ونحذفها حين لا تبقى حاجة إليها.</p>
<p>لا نعرض إعلانات، ولا نبيع أي معلومة، ولا نربط زيارتك بحساب أو باسم. لأي سؤال عن الخصوصية، اكتب إلينا عبر رابط «رأيك» أسفل الصفحة.</p>"""),
        "/shorout/": ("شروط الاستعمال", "شروط استعمال موقع كأنك معه: موقع مجاني، نصوص الأحاديث من صحيح البخاري، ومشاركة المشاهد مسموحة مع ذكر المصدر.", """<h1>شروط الاستعمال</h1>
<p>الموقع مجاني. نصوص الأحاديث من صحيح البخاري (نص عربي في الملك العام). النص السردي والرسوم من عمل الموقع، ويمكنك مشاركتها مع ذكر المصدر.</p>
<p>هذا الموقع لا يُغني عن كتب السيرة وأهل العلم؛ ارجع دائمًا إلى نص الحديث تحت كل مشهد.</p>
<p>الرسوم رمزية: لا تمثّل النبي ﷺ ولا أحدًا من الصحابة، والدائرة المضيئة رمز لموضعه في المشهد فقط.</p>
<p>إن وجدت خطأ في نص أو رقم، فأخبرنا لنصححه سريعًا.</p>"""),
    }
    # page vidéo (§ 37.24) : lancement automatique sans le son ; la vidéo est muette (pas de musique sur ce site)
    fixes["/video/"] = ("فيديو تعريفي", "فيديو قصير يعرّف بموقع كأنك معه: سيرة النبي ﷺ من صحيح البخاري، مشهدًا مشهدًا.",
        '<h1>كأنك معه في ٢٣ ثانية</h1>'
        '<video class="video" src="/assets/video/presentation.mp4" poster="/assets/video/couverture.jpg" autoplay muted loop playsinline controls '
        'width="1080" height="1920"></video>'
        f'<p><a class="ds-btn" href="/" data-goatcounter-click="bouton/video-accueil">ادخل الموقع</a></p>')
    for chemin, (t, desc, contenu) in fixes.items():
        urls.append(chemin); maj[chemin] = DATE_DEFAUT
        ecrire(chemin, page(f"{t} — {NOM}", desc, chemin, f'<article class="lecture">{contenu}</article>', emp,
                            og="accueil", jsonld=({"@context": "https://schema.org", "@type": "VideoObject", "name": f"{NOM} — فيديو تعريفي",
                                                   "description": desc, "thumbnailUrl": DOMAINE + "/assets/video/couverture.jpg",
                                                   "contentUrl": DOMAINE + "/assets/video/presentation.mp4", "uploadDate": "2026-12-21",
                                                   "duration": "PT23S", "inLanguage": "ar"} if chemin == "/video/" else None), alts_=(alts(chemin.strip("/")) if chemin.strip("/") in CHEMINS["ar"] else None)))
    ecrire("/404", page(f"الصفحة غير موجودة — {NOM}", "الصفحة غير موجودة.", "/404.html",
                        '<article class="lecture"><h1>هذه الصفحة غير موجودة</h1><p><a class="ds-btn" href="/#mashahid">كل المشاهد</a></p></article>',
                        emp, index=False))
    # ---------- versions traduites /en/ et /fr/ (Ahmed 21/12/2026 : « alors fais anglais », puis « maintenant fais le français ») ----------
    ARIA_AR = 'aria-label="مشهد مرسوم؛ الدائرة المضيئة ترمز إلى موضع النبي ﷺ"'
    trad = {}
    for L, x in TXT.items():
        D = json.loads((RACINE / f"donnees/{L}.json").read_text(encoding="utf-8")); trad[L] = D
        P = x["parcours"]; C = CHEMINS[L]
        aria = f'aria-label="{E(x["art"])}"'
        for s in liste:
            e = D["scenes"].get(s["id"])
            if not e or len(e["blocs"]) != len(s["blocs"]):
                raise SystemExit(f"[{s['id']}] donnees/{L}.json : scène absente ou blocs non alignés avec scenes.json")
        for s in liste:
            e = D["scenes"][s["id"]]
            chemin = C["scene"].format(s["id"])
            urls.append(chemin)
            blocs = "\n".join(bloc_tr(L, ar, b, hadiths, s["id"], D["versets"]) for ar, b in zip(s["blocs"], e["blocs"]))
            p = par(s); ch = chemins[p]; j = ch.index(s)
            prec = ch[j - 1] if j else None
            suiv = ch[j + 1] if j + 1 < len(ch) else None
            autre = "yawm" if p == "kubra" else "kubra"
            if suiv:
                es = D["scenes"][suiv["id"]]
                accroche = e.get("suite") or es["resume"]
                teaser = (f'<a class="ds-carte prochain" href="{C["scene"].format(suiv["id"])}" data-goatcounter-click="lien-site/suivant-{suiv["id"]}"'
                          f' data-lire="{E(dire_tr(accroche + " " + x["suivant"] + " " + es["titre"], L))}">'
                          f'<span class="accroche">{E(accroche)}</span>'
                          f'<span class="aller">{x["suivant"]} {E(es["titre"])} {x["fl"]}</span></a>')
            else:
                teaser = (f'<a class="ds-carte prochain" href="{C["scene"].format(chemins[autre][0]["id"])}" data-goatcounter-click="lien-site/parcours-{autre}"'
                          f' data-lire="{E(dire_tr((e.get("suite") or "") + " " + P[autre][0], L))}">'
                          + (f'<span class="accroche">{E(e["suite"])}</span>' if e.get("suite") else "")
                          + f'<span class="res">{x["fin"]} {E(P[autre][1])}</span>'
                          f'<span class="aller">{x["continuer"]} {E(P[autre][0])} {x["fl"]}</span></a>')
            nav = f'<nav class="suite" aria-label="{x["nav"]}">'
            nav += f'<a href="{C["scene"].format(prec["id"])}">{x["fl_prec"]} {E(D["scenes"][prec["id"]]["titre"])}</a>' if prec else "<span></span>"
            nav += f'<a href="{C["accueil"]}#{p}">{x["toutes"]}</a></nav>'
            chap = D["chapitres"][s["chapitre"]][0]
            lecon = (f'<aside class="lecon" data-lire="{E(dire_tr(x["lecon_t"] + " : " + e["lecon"], L))}"><h2>{x["lecon_t"]}</h2><p>{E(e["lecon"])}</p>'
                     f'<p class="note">{x["lecon_note"]}</p></aside>') if e.get("lecon") else ""
            corps = (f'<div class="scene-art">{illustration(s["ciel"], s["terrain"], avec=not s.get("sans_lumiere")).replace(ARIA_AR, aria)}</div>'
                     f'<article class="lecture"><p class="chap">{E(P[p][0])} · {E(chap)} · {x["scene_n"].format(j + 1, len(ch))}</p>'
                     f'<h1 data-lire="{E(dire_tr(e["titre"], L))}">{E(e["titre"])}</h1><p class="meta">{E(e["lieu"])} · {E(e["temps"])}</p>'
                     f'<p class="ecoute"><button id="ecouter" class="ecoute-btn" type="button" hidden aria-label="{x["ecouter"]}" title="{x["ecouter"]}" data-goatcounter-click="bouton/ecouter"></button>'
                     f'</p><p id="ecouter-msg" class="ecoute-aide" role="status" hidden></p>'
                     f'{blocs}{lecon}{teaser}{nav}</article>')
            maj[chemin] = s.get("maj", DATE_DEFAUT)
            ld = {"@context": "https://schema.org", "@type": "Article", "headline": e["titre"], "inLanguage": L, "url": DOMAINE + chemin,
                  "description": e["resume"], "image": f"{DOMAINE}/assets/og/{s['id']}.png", "dateModified": maj[chemin],
                  "isPartOf": {"@type": "WebSite", "name": x["nom"], "url": DOMAINE + C["accueil"]},
                  "publisher": {"@type": "Organization", "name": "Clicvia", "url": "https://clicvia.com/"},
                  "citation": [{"@type": "CreativeWork", "name": f"Sahih al-Bukhari {n}", "url": f"https://sunnah.com/bukhari:{n}"} for n in s["hadiths"]]}
            ecrire(chemin, page(f'{e["titre"]} — {x["nom"]}', e["resume"] + x["desc_suffixe"] if len(e["resume"] + x["desc_suffixe"]) <= 155 else e["resume"],
                                chemin, corps, emp, og=s["id"], jsonld=ld, lang=L, alts_=alts("scene", s["id"])))

        def carte_tr(s):
            n = chemins[par(s)].index(s) + 1; e = D["scenes"][s["id"]]
            return (f'<li><a class="ds-carte scene" href="{C["scene"].format(s["id"])}" data-goatcounter-click="lien-site/mashhad-{s["id"]}">'
                    f'<span class="num">{n}</span><span><strong>{E(e["titre"])}</strong>'
                    f'<span class="lieu">{E(e["lieu"])}</span><span class="res">{E(e["resume"])}</span></span></a></li>')
        sec = {"kubra": [], "yawm": []}
        for c in scenes["chapitres"]:
            items = [s for s in liste if s["chapitre"] == c["id"]]
            if not items:
                continue
            if c.get("themes"):
                for th in c["themes"]:
                    its = [s for s in items if s.get("theme") == th["id"]]
                    if its:
                        sec["yawm"].append(f'<h3 class="chap-titre">{E(D["themes"][th["id"]])}</h3><ol class="scenes">' + "".join(carte_tr(s) for s in its) + "</ol>")
            else:
                ct, cs = D["chapitres"][c["id"]]
                sec["kubra"].append(f'<h3 class="chap-titre">{E(ct)} <small>{E(cs)}</small></h3><ol class="scenes">' + "".join(carte_tr(s) for s in items) + "</ol>")
        choix = "".join(
            f'<a class="ds-carte porte" href="#{p}" data-goatcounter-click="bouton/parcours-{p}"><strong>{E(P[p][0])}</strong>'
            f'<span class="res">{E(P[p][1])}</span><span class="petit">{x["n_scenes"].format(len(chemins[p]))} {x["fl"]}</span></a>' for p in ("yawm", "kubra"))
        corps = (f'<section class="haut"><div class="haut-art clair" aria-hidden="true">{astre(suffixer(illustration("jour", "montagne"), "j"), False).replace("#5B4630", "#E4CFA6").replace('fill="#FFF4D6" opacity=".8"', 'fill="#FFD86B"').replace(ARIA_AR, aria)}</div>'
                 f'<div class="haut-art sombre">{astre(suffixer(illustration("nuit", "montagne"), "n"), True).replace(ARIA_AR, aria)}</div><div class="haut-txt">'
                 f'<h1>{x["h1"]}</h1><p class="phrase">{x["phrase"]}</p>'
                 f'<p class="choix-titre">{x["choix"]}</p><div class="portes">{choix}</div>'
                 f'<p class="raccourcis"><a href="{C["manhaj"]}">{x["raccourci"]}</a></p></div></section>'
                 f'<section class="lecture" id="{x["ancre"]}"><div class="a-savoir"><p class="legende"><span class="point" aria-hidden="true"></span>'
                 f'{x["legende"]}</p></div>'
                 f'<h2 id="yawm">{E(P["yawm"][0])}</h2><p class="ajout">{x["intro_yawm"]}</p>'
                 + "".join(sec["yawm"]) + f'<h2 id="kubra">{E(P["kubra"][0])}</h2>' + "".join(sec["kubra"])
                 + f'<p class="ajout">{x["ajout"]}</p></section>')
        urls.append(C["accueil"]); maj[C["accueil"]] = DATE_DEFAUT
        ecrire(C["accueil"], page(x["titre_acc"], x["desc_acc"], C["accueil"], corps, emp, lang=L, alts_=alts("accueil"),
                                  jsonld={"@context": "https://schema.org", "@type": "WebSite", "name": x["nom"], "url": DOMAINE + C["accueil"], "inLanguage": L,
                                          "description": x["desc_acc"], "publisher": {"@type": "Organization", "name": "Clicvia", "url": "https://clicvia.com/"}}))
        for cle_f, (ti, desc, contenu) in x["fixes"].items():
            chemin = C[cle_f]
            urls.append(chemin); maj[chemin] = DATE_DEFAUT
            ecrire(chemin, page(f"{ti} — {x['nom']}", desc, chemin, f'<article class="lecture">{contenu.replace("{c}", COURRIEL)}</article>', emp,
                                lang=L, alts_=alts(cle_f)))

    def alternates(u):   # liens entre langues dans le plan du site (liens_langues.py, point e)
        for cle_a in ("accueil", "manhaj", "khososiya", "shorout"):
            a = alts(cle_a)
            if u in a.values():
                return a
        m = re.fullmatch(r"/(?:mashhad|en/scene|fr/scene)/([^/]+)/", u)
        return alts("scene", m.group(1)) if m else None
    def bloc_url(u):
        a = alternates(u)
        x = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{DOMAINE}{c}"/>' for l, c in a.items()) + \
            f'<xhtml:link rel="alternate" hreflang="x-default" href="{DOMAINE}{a["ar"]}"/>' if a else ""
        return f"<url><loc>{DOMAINE}{u}</loc><lastmod>{maj.get(u) or max(maj.values())}</lastmod>{x}</url>\n"
    (sortie / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
                                        + "".join(bloc_url(u) for u in urls) + "</urlset>\n", encoding="utf-8", newline="\n")
    (sortie / "robots.txt").write_text((RACINE / "assets/robots-commun.txt").read_text(encoding="utf-8").rstrip() + f"\n\nSitemap: {DOMAINE}/sitemap.xml\n",
                                       encoding="utf-8", newline="\n")
    llms = [f"# {NOM} — سيرة النبي ﷺ من صحيح البخاري", "",
            "> مشاهد مرتبة من حياة النبي ﷺ، يعيشها القارئ كأنه حاضر. كل كلام النبي ﷺ منقول حرفيًا من صحيح البخاري مع رقم الحديث ورابط sunnah.com.", "",
            f"Site indépendant publié par Clicvia (https://clicvia.com/). Adresse : {DOMAINE}/ . Langue : arabe seulement.", "", "## المشاهد"]
    llms += [f"- [{s['titre']}]({DOMAINE}/mashhad/{s['id']}/) : {s['resume']} (البخاري {'، '.join(map(str, s['hadiths']))})" for s in liste]
    for L, x in TXT.items():
        D = trad[L]
        llms += ["", f"## {NOMS_LANGUES[L]} ({DOMAINE}{CHEMINS[L]['accueil']})", "", x["llms"], ""]
        llms += [f"- [{D['scenes'][s['id']]['titre']}]({DOMAINE}{CHEMINS[L]['scene'].format(s['id'])}) : {D['scenes'][s['id']]['resume']} (Bukhari {', '.join(map(str, s['hadiths']))})" for s in liste]
    (sortie / "llms.txt").write_text("\n".join(llms) + "\n", encoding="utf-8", newline="\n")
    cle = "377f054ba9c5ed40d6796adc8d87d1e8"   # clé IndexNow commune (publique), comme tous les sites clicvia
    (sortie / f"{cle}.txt").write_text(cle + "\n", encoding="utf-8", newline="\n")
    (sortie / "CNAME").write_text("prophete.clicvia.com\n", encoding="utf-8", newline="\n")
    print(f"OK : {len(liste)} scènes, {nb_p} paroles du Prophète ﷺ vérifiées mot pour mot, {len(urls)} pages -> {sortie}")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--sortie", required=True)
    s = Path(a.parse_args().sortie).resolve()
    if (RACINE in s.parents or s == RACINE) and not os.environ.get("GITHUB_ACTIONS"):   # le robot, lui, construit dans sa copie
        sys.exit("§ 96 : jamais construire dans le dossier du dépôt ; donner un dossier hors dépôt.")
    construire(s)
