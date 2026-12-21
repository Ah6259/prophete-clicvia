"""Construit le site prophete.clicvia.com (arabe) à partir de donnees/scenes.json et donnees/hadiths.json.

Règle du site : AUCUNE parole écrite à la main. Chaque bloc parole/qawl/verset donne un extrait SANS voyelles ('cherche') ;
il est retrouvé mot pour mot dans le hadith indiqué et affiché avec le texte exact de la source (voyelles comprises).
Introuvable = la construction s'arrête (code 1).
Usage (§ 96 : jamais dans le dossier du dépôt) : python tools/construire.py --sortie <dossier hors dépôt>
"""
import argparse, hashlib, os, html, json, re, shutil, sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOMAINE = "https://prophete.clicvia.com"
NOM = "كأنك معه"
COURRIEL = "prophete@clicvia.com"
SANS = re.compile("[ً-ْٰـ‎‏{}\"]")   # voyelles, tatweel, marques de sens, accolades, guillemets
E = html.escape


# ---------- recherche exacte d'un extrait dans un hadith ----------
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


def illustration(ciel, terrain, petit=False):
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
    if ciel == "nuit":
        for k in range(40):
            x, y = (k * 197) % 800, (k * 71) % 150
            d.append(f'<circle cx="{x}" cy="{y}" r="{1 + k % 3 * .5}" fill="#fff" opacity="{.35 + (k % 4) * .15:.2f}"/>')
        d.append('<circle cx="660" cy="60" r="20" fill="#F4F1E1" opacity=".9"/>')
    elif ciel in ("jour", "aube", "crepuscule"):
        y = {"jour": 55, "aube": 230, "crepuscule": 215}[ciel]
        d.append(f'<circle cx="140" cy="{y}" r="34" fill="#FFF4D6" opacity=".8"/>')
    if terrain == "montagne":
        d.append(f'<path d="M0 300 L0 230 L160 150 L300 60 L420 120 L520 90 L800 240 L800 300Z" fill="{sol}"/>'
                 '<path d="M270 175 q30 -34 60 0 v24 h-60z" fill="#000" opacity=".55"/>')
        d.append(lumiere(300, 182, 16))
    elif terrain == "ville":
        d.append(f'<path d="M0 300 V250 h60 v-30 h50 v40 h40 v-55 h70 v45 h60 v-25 h80 v35 h50 v-50 h90 v40 h70 v-20 h60 v30 h70 V300Z" fill="{sol}"/>')
        d.append(lumiere(400, 232, 18))
    elif terrain == "kaaba":
        d.append(f'<path d="M0 300 V255 Q400 235 800 255 V300Z" fill="{sol}"/>'
                 '<path d="M330 252 V170 L410 155 L470 172 V250 L410 262Z" fill="#111"/>'
                 '<path d="M330 186 L410 171 L470 188 V195 L410 178 L330 193Z" fill="#C9A227"/>'
                 '<path d="M410 155 V262" stroke="#000" stroke-width="2"/>')
        d.append(lumiere(560, 232, 18))
    elif terrain == "desert":
        d.append(f'<path d="M0 300 V220 Q150 180 300 215 T600 205 T800 215 V300Z" fill="{sol}" opacity=".75"/>'
                 f'<path d="M0 300 V250 Q200 220 400 250 T800 245 V300Z" fill="{sol}"/>')
        d.append(lumiere(430, 228, 18))
    elif terrain == "palmiers":
        d.append(f'<path d="M0 300 V245 Q400 225 800 245 V300Z" fill="{sol}"/>')
        for x, h in ((90, 120), (170, 95), (620, 130), (700, 100)):
            top = 245 - h
            d.append(f'<path d="M{x} 248 Q{x+6} {top+50} {x+2} {top}" stroke="{sol}" stroke-width="7" fill="none"/>'
                     f'<path d="M{x+2} {top} q-40 5 -55 30 M{x+2} {top} q40 5 55 30 M{x+2} {top} q-25 -20 -50 -10 M{x+2} {top} q25 -20 50 -10" '
                     f'stroke="{sol}" stroke-width="6" fill="none" stroke-linecap="round"/>')
        d.append('<rect x="340" y="205" width="120" height="40" fill="#6B5537" opacity=".9"/>')
        d.append(lumiere(400, 230, 18))
    elif terrain == "interieur":   # pièce : mur de terre, fenêtre en arc sur le ciel, lampe, natte
        d.append('<path d="M0 0H800V300H0Z M560 70 v110 h110 v-110 a55 55 0 0 0 -110 0Z" fill="#5A4329" fill-rule="evenodd"/>'
                 '<rect x="0" y="250" width="800" height="50" fill="#3E2E1C"/><rect x="180" y="238" width="300" height="16" rx="4" fill="#8A6A3C"/>'
                 '<circle cx="110" cy="120" r="34" fill="#FFD27A" opacity=".18"/><path d="M100 132h20l-4 14h-12z" fill="#2B1F12"/>'
                 '<path d="M110 118c6 6 4 12 0 14c-4-2-6-8 0-14z" fill="#FFC95C"/>')
        d.append(lumiere(330, 210, 20))
    elif terrain == "mosquee":    # piliers en troncs de palmier, toit de palmes
        d.append(f'<rect x="0" y="0" width="800" height="46" fill="{sol}"/>')
        for x in (70, 230, 390, 550, 710):
            d.append(f'<rect x="{x}" y="46" width="22" height="214" fill="{sol}"/>')
        d.append(f'<rect x="0" y="258" width="800" height="42" fill="{sol}" opacity=".9"/>')
        d.append(lumiere(470, 222, 18))
    d.append("</svg>")
    return "".join(d)


# ---------- gabarit ----------
def page(titre, description, chemin, corps, empreinte, index=True):
    url = DOMAINE + chemin
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(titre)}</title>
<meta name="description" content="{E(description)}">
<link rel="canonical" href="{url}">
{'' if index else '<meta name="robots" content="noindex">'}
<meta property="og:title" content="{E(titre)}">
<meta property="og:description" content="{E(description)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="ar_AR">
<meta name="color-scheme" content="light dark">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' https://gc.zgo.at; connect-src 'self' https://prix-eaux-tunisie.goatcounter.com; img-src 'self' data: https://prix-eaux-tunisie.goatcounter.com; style-src 'self'; font-src 'self'; base-uri 'self'; form-action 'self'">
<link rel="icon" href="/assets/icone.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/clicvia-ds/clicvia-ds.css?v={empreinte['ds']}">
<link rel="stylesheet" href="/assets/site.css?v={empreinte['site']}">
</head>
<body>
<a class="saut" href="#contenu">تخطَّ إلى المحتوى</a>
<header class="ds-entete"><div class="ds-entete-in">
<a class="ds-logo logo" href="/"><span class="point" aria-hidden="true"></span>{NOM}</a>
<nav class="menu" aria-label="القائمة"><a href="/#mashahid">المشاهد</a><a href="/manhaj/">المنهج</a></nav>
</div></header>
<main id="contenu">
{corps}
</main>
<footer class="ds-pied"><div class="ds-pied-in">
<p>كل كلام النبي ﷺ في هذا الموقع منقول حرفيًا من صحيح البخاري، مع رقم الحديث ورابط إليه. النص السردي من كتابة الموقع لتقريب المشهد.</p>
<p><a href="/manhaj/">المنهج</a> · <a href="/khososiya/">الخصوصية</a> · <a href="/shorout/">شروط الاستعمال</a> · <a href="mailto:{COURRIEL}">رأيك</a></p>
</div></footer>
<script src="/assets/stats.js?v=1"></script>
<script data-goatcounter="https://prix-eaux-tunisie.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
"""


def bloc_html(b, hadiths, sid):
    if b["type"] == "recit":
        return f'<p class="recit">{E(b["texte"])}</p>'
    h = hadiths.get(str(b["hadith"]))
    if not h:
        raise SystemExit(f"[{sid}] hadith {b['hadith']} absent de donnees/hadiths.json : lancer tools/importer_hadiths.py")
    t = extraire(h["texte"], b["cherche"])
    if not t:
        raise SystemExit(f"[{sid}] INTROUVABLE mot pour mot dans Bukhari {b['hadith']} : « {b['cherche']} »")
    lien = f'<a class="ref" href="#h{b["hadith"]}">البخاري {b["hadith"]}</a>'
    if b["type"] == "parole":
        return (f'<figure class="parole"><figcaption><span class="point" aria-hidden="true"></span>قال رسول الله ﷺ</figcaption>'
                f'<blockquote class="ds-coran">«{E(t)}»</blockquote>{lien}</figure>')
    if b["type"] == "qawl":
        return (f'<figure class="qawl"><figcaption>{E(b["qui"])}</figcaption>'
                f'<blockquote class="ds-coran">«{E(t)}»</blockquote>{lien}</figure>')
    if b["type"] == "verset":
        return f'<figure class="verset"><blockquote class="ds-coran">﴿{E(t)}﴾</blockquote>{lien}</figure>'
    raise SystemExit(f"[{sid}] type inconnu : {b['type']}")


def construire(sortie):
    scenes = json.loads((RACINE / "donnees/scenes.json").read_text(encoding="utf-8"))
    hadiths = json.loads((RACINE / "donnees/hadiths.json").read_text(encoding="utf-8"))["hadiths"]
    if sortie.exists():
        shutil.rmtree(sortie)
    shutil.copytree(RACINE / "assets", sortie / "assets")
    emp = {"ds": hashlib.sha1((RACINE / "assets/clicvia-ds/clicvia-ds.css").read_bytes()).hexdigest()[:8],
           "site": hashlib.sha1((RACINE / "assets/site.css").read_bytes()).hexdigest()[:8]}
    liste = scenes["scenes"]
    nb_h = len({n for s in liste for n in s["hadiths"]})
    nb_p = sum(1 for s in liste for b in s["blocs"] if b["type"] == "parole")
    urls = ["/"]

    def ecrire(chemin, contenu):
        f = sortie / chemin.strip("/") / "index.html" if chemin != "/404" else sortie / "404.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(contenu, encoding="utf-8", newline="\n")

    # pages des scènes
    for k, s in enumerate(liste):
        chemin = f"/mashhad/{s['id']}/"
        urls.append(chemin)
        blocs = "\n".join(bloc_html(b, hadiths, s["id"]) for b in s["blocs"])
        sources = []
        for n in s["hadiths"]:
            h = hadiths[str(n)]
            sources.append(f'<details class="source" id="h{n}"><summary>صحيح البخاري، حديث رقم {n} — النص الكامل</summary>'
                           f'<p class="ds-coran">{E(texte_complet(h["texte"]))}</p>'
                           f'<p><a href="https://sunnah.com/bukhari:{n}" rel="noopener" data-goatcounter-click="sortie/sunnah-{n}">'
                           f'اقرأه على sunnah.com</a></p></details>')
        prec = liste[k - 1] if k else None
        suiv = liste[k + 1] if k + 1 < len(liste) else None
        nav = '<nav class="suite" aria-label="المشاهد">'
        nav += f'<a href="/mashhad/{prec["id"]}/">→ {E(prec["titre"])}</a>' if prec else "<span></span>"
        nav += f'<a href="/mashhad/{suiv["id"]}/">{E(suiv["titre"])} ←</a>' if suiv else '<a href="/#mashahid">كل المشاهد ←</a>'
        nav += "</nav>"
        chap = next(c for c in scenes["chapitres"] if c["id"] == s["chapitre"])
        lecon = (f'<aside class="lecon"><h2>ما تتعلّمه من هذا المشهد</h2><p>{E(s["lecon"])}</p>'
                 f'<p class="note">هذه الفقرة من كتابة الموقع، وليست من نص الحديث.</p></aside>') if s.get("lecon") else ""
        corps = (f'<div class="scene-art">{illustration(s["ciel"], s["terrain"])}</div>'
                 f'<article class="lecture"><p class="chap">{E(chap["titre"])} · المشهد {k + 1}</p>'
                 f'<h1>{E(s["titre"])}</h1><p class="meta">{E(s["lieu"])} · {E(s["temps"])}</p>'
                 f'<p class="legende"><span class="point" aria-hidden="true"></span>الدائرة المضيئة ترمز إلى موضع النبي ﷺ؛ لا نصوّره احترامًا.</p>'
                 f'{blocs}{lecon}<section class="sources"><h2>المصدر</h2>{"".join(sources)}</section>{nav}</article>')
        ecrire(chemin, page(f'{s["titre"]} — {NOM}، سيرة النبي ﷺ', f'{s["resume"]} مشهد من حياة النبي ﷺ من صحيح البخاري.', chemin, corps, emp))

    # accueil
    cartes = []
    for c in scenes["chapitres"]:
        items = [(k, s) for k, s in enumerate(liste) if s["chapitre"] == c["id"]]
        if not items:
            continue
        cartes.append(f'<h3 class="chap-titre">{E(c["titre"])} <small>{E(c["sous"])}</small></h3><ol class="scenes">')
        for k, s in items:
            cartes.append(f'<li><a class="ds-carte scene" href="/mashhad/{s["id"]}/" data-goatcounter-click="lien-site/mashhad-{s["id"]}">'
                          f'<span class="num">{k + 1}</span><span><strong>{E(s["titre"])}</strong>'
                          f'<span class="lieu">{E(s["lieu"])}</span><span class="res">{E(s["resume"])}</span></span></a></li>')
        cartes.append("</ol>")
    premier = liste[0]
    corps = (f'<section class="haut"><div class="haut-art">{illustration("nuit", "montagne")}</div><div class="haut-txt">'
             f'<h1>كأنك معه<br>سيرة النبي ﷺ</h1>'
             f'<p class="phrase">عِش حياته ﷺ مشهدًا مشهدًا، وكل كلمة قالها من صحيح البخاري.</p>'
             f'<p class="chiffre"><strong>{len(liste)}</strong> مشاهد · <strong>{nb_p}</strong> من كلامه ﷺ · <strong>{nb_h}</strong> حديثًا</p>'
             f'<a class="ds-btn ds-btn--large" href="/mashhad/{premier["id"]}/" data-goatcounter-click="bouton/commencer">ابدأ: {E(premier["titre"])}</a>'
             f'<p class="raccourcis"><a href="#mashahid">كل المشاهد</a><a href="/manhaj/">كيف كُتب هذا الموقع؟</a></p></div></section>'
             f'<section class="lecture" id="mashahid"><h2>المشاهد بالترتيب</h2>{"".join(cartes)}'
             f'<p class="ajout">تُضاف مشاهد جديدة تباعًا، بالترتيب، حتى آخر أيامه ﷺ.</p></section>')
    ecrire("/", page(f"{NOM} — سيرة النبي ﷺ من صحيح البخاري، مشهدًا مشهدًا",
                     "عِش سيرة النبي ﷺ كأنك تراه: مشاهد مرتبة من حياته، وكل كلمة قالها منقولة حرفيًا من صحيح البخاري مع رقم الحديث.", "/", corps, emp))

    # pages fixes
    fixes = {
        "/manhaj/": ("المنهج", "كيف كُتبت مشاهد هذا الموقع.", """<h1>كيف كُتب هذا الموقع؟</h1>
<p>١. <strong>كلام النبي ﷺ لا يُكتب بأيدينا.</strong> كل ما يظهر في إطار «قال رسول الله ﷺ» منقول حرفيًا، بالتشكيل، من صحيح الإمام البخاري. برنامج الموقع يبحث عن الجملة في نص الحديث نفسه، وإن لم يجدها حرفًا بحرف لا يُنشر المشهد.</p>
<p>٢. <strong>كلام الصحابة والآيات</strong> منقولة كذلك من نص الحديث، مع رقمه.</p>
<p>٣. <strong>النص السردي</strong> (المكان، الوقت، ما «تراه» أنت) من كتابة الموقع، ليقرّب لك المشهد. يبقى في حدود ما يذكره الحديث، ويظهر بخط مختلف حتى لا يختلط بالرواية.</p>
<p>٤. <strong>لا نصوّر النبي ﷺ</strong>، لا وجهًا ولا جسدًا. موضعه في المشهد دائرة من الضوء، رمزًا فقط.</p>
<p>٥. <strong>الأرقام</strong> هي أرقام الأحاديث كما في sunnah.com، وتحت كل مشهد النص الكامل للحديث ورابط إليه.</p>
<p>٦. <strong>التواريخ</strong> تقريبية، للمساعدة على ترتيب المشاهد.</p>
<p>إن رأيت خطأ، فاكتب إلينا: <a href="mailto:""" + COURRIEL + '">' + COURRIEL + "</a></p>"),
        "/khososiya/": ("الخصوصية", "سياسة الخصوصية.", """<h1>الخصوصية</h1>
<p>لا نطلب منك أي معلومة، ولا نستعمل ملفات تعريف الارتباط (cookies).</p>
<p>نعدّ الزيارات عدًّا مجهول الهوية (GoatCounter)، دون تتبّعك ودون حفظ عنوانك.</p>
<p>إن كتبت إلينا عبر البريد، نستعمل رسالتك للرد عليك فقط.</p>"""),
        "/shorout/": ("شروط الاستعمال", "شروط استعمال الموقع.", """<h1>شروط الاستعمال</h1>
<p>الموقع مجاني. نصوص الأحاديث من صحيح البخاري (نص عربي في الملك العام). النص السردي والرسوم من عمل الموقع، ويمكنك مشاركتها مع ذكر المصدر.</p>
<p>هذا الموقع لا يُغني عن كتب السيرة وأهل العلم؛ ارجع دائمًا إلى نص الحديث تحت كل مشهد.</p>"""),
    }
    for chemin, (t, desc, contenu) in fixes.items():
        urls.append(chemin)
        ecrire(chemin, page(f"{t} — {NOM}", desc, chemin, f'<article class="lecture">{contenu}</article>', emp))
    ecrire("/404", page(f"الصفحة غير موجودة — {NOM}", "الصفحة غير موجودة.", "/404.html",
                        '<article class="lecture"><h1>هذه الصفحة غير موجودة</h1><p><a class="ds-btn" href="/#mashahid">كل المشاهد</a></p></article>',
                        emp, index=False))
    (sortie / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                        + "".join(f"<url><loc>{DOMAINE}{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8", newline="\n")
    (sortie / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAINE}/sitemap.xml\n", encoding="utf-8", newline="\n")
    (sortie / "CNAME").write_text("prophete.clicvia.com\n", encoding="utf-8", newline="\n")
    print(f"OK : {len(liste)} scènes, {nb_p} paroles du Prophète ﷺ vérifiées mot pour mot, {len(urls)} pages -> {sortie}")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--sortie", required=True)
    s = Path(a.parse_args().sortie).resolve()
    if (RACINE in s.parents or s == RACINE) and not os.environ.get("GITHUB_ACTIONS"):   # le robot, lui, construit dans sa copie
        sys.exit("§ 96 : jamais construire dans le dossier du dépôt ; donner un dossier hors dépôt.")
    construire(s)
