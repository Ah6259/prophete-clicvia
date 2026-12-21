"""Test du site construit (python tools/test_site.py <dossier construit>). Code de sortie 1 = défaut.

Vérifie : chaque parole/qawl/verset retrouvé mot pour mot (re-construction), chaque renvoi #hN a son texte complet,
liens internes valides (« / » final, § 72), accueil ≤ 300 Ko (§ 58), H1 de l'accueil ≤ 8 mots en 2 lignes (§ 93),
aucune image (<img>) : rien qui représente le Prophète ﷺ, seulement les dessins SVG avec le cercle de lumière.
"""
import json, re, sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "tools"))
from construire import extraire  # noqa: E402


def main(sortie):
    defauts = []
    scenes = json.loads((RACINE / "donnees/scenes.json").read_text(encoding="utf-8"))
    hadiths = json.loads((RACINE / "donnees/hadiths.json").read_text(encoding="utf-8"))["hadiths"]
    ids = set()
    for s in scenes["scenes"]:
        if s["id"] in ids:
            defauts.append(f"scène en double : {s['id']}")
        ids.add(s["id"])
        for b in s["blocs"]:
            if b["type"] == "recit":
                continue
            if b["hadith"] not in s["hadiths"]:
                defauts.append(f"{s['id']} : hadith {b['hadith']} cité mais absent de la liste « hadiths » (pas de texte complet)")
            if not extraire(hadiths[str(b["hadith"])]["texte"], b["cherche"]):
                defauts.append(f"{s['id']} : introuvable dans Bukhari {b['hadith']} : {b['cherche']}")
    # § vérification dans 3 copies de Bukhari (tools/verifier_sources.py, demande d'Ahmed 21/12/2026)
    import hashlib
    verif = json.loads((RACINE / "donnees/verification.json").read_text(encoding="utf-8"))["paroles"]
    for s in scenes["scenes"]:
        for b in s["blocs"]:
            if b["type"] == "recit":
                continue
            v = verif.get(hashlib.sha1(f'{b["hadith"]}|{b["cherche"]}'.encode("utf-8")).hexdigest()[:12])
            if not v:
                defauts.append(f"{s['id']} : texte pas encore vérifié dans les 3 sources (python tools/verifier_sources.py) : {b['cherche'][:40]}")
            elif v["nb"] < 3 and not (v["nb"] >= 2 and b.get("variante")):
                defauts.append(f"{s['id']} : trouvé dans {v['nb']}/3 sources seulement : {b['cherche'][:40]}")
    # version anglaise : chaque citation vérifiée dans les copies Muhsin Khan (tools/verifier_en.py), une page = une langue (§ 73)
    from verifier_en import cle as cle_en
    ven = json.loads((RACINE / "donnees/verification_en.json").read_text(encoding="utf-8"))["citations"]
    en = json.loads((RACINE / "donnees/en.json").read_text(encoding="utf-8"))
    for s in scenes["scenes"]:
        e = en["scenes"].get(s["id"])
        if not e or len(e["blocs"]) != len(s["blocs"]):
            defauts.append(f"{s['id']} : version anglaise absente ou blocs non alignés"); continue
        for ar, b in zip(s["blocs"], e["blocs"]):
            if ar["type"] in ("parole", "qawl"):
                v = ven.get(cle_en(ar["hadith"], b["en"]))
                if not v or not v["A"] or (v["nb"] < 2 and not b.get("variante")):
                    defauts.append(f"{s['id']} : citation anglaise non vérifiée (python tools/verifier_en.py) : {b['en'][:40]}")
        f = sortie / "en/scene" / s["id"] / "index.html"
        if not f.exists() or '<html lang="en" dir="ltr"' not in f.read_text(encoding="utf-8")[:200]:
            defauts.append(f"{s['id']} : page anglaise absente ou pas en anglais")
        elif f'hreflang="ar" href="https://prophete.clicvia.com/mashhad/{s["id"]}/"' not in f.read_text(encoding="utf-8"):
            defauts.append(f"{s['id']} : page anglaise sans lien hreflang vers l'arabe (§ 73.6)")
    from verifier_fr import cle as cle_fr
    vfr = json.loads((RACINE / "donnees/verification_fr.json").read_text(encoding="utf-8"))["citations"]
    fr = json.loads((RACINE / "donnees/fr.json").read_text(encoding="utf-8"))
    for s in scenes["scenes"]:
        e = fr["scenes"].get(s["id"])
        if not e or len(e["blocs"]) != len(s["blocs"]):
            defauts.append(f"{s['id']} : version française absente ou blocs non alignés"); continue
        for ar, b in zip(s["blocs"], e["blocs"]):
            if ar["type"] in ("parole", "qawl") and not (vfr.get(cle_fr(ar["hadith"], b["fr"])) or {}).get("ok"):
                defauts.append(f"{s['id']} : citation française non vérifiée (python tools/verifier_fr.py) : {b['fr'][:40]}")
        f = sortie / "fr/scene" / s["id"] / "index.html"
        if not f.exists() or '<html lang="fr" dir="ltr"' not in f.read_text(encoding="utf-8")[:200]:
            defauts.append(f"{s['id']} : page française absente ou pas en français")
    # 21/12/2026 (Ahmed) : récit vocalisé pour la voix ; mêmes lettres que le texte affiché, assez de voyelles
    voy = json.loads((RACINE / "donnees/voyelles.json").read_text(encoding="utf-8"))
    har = re.compile("[ً-ْٰ]")
    for s in scenes["scenes"]:
        v = voy.get(s["id"], {})
        textes = [(k, s[k], v.get(k)) for k in ("titre", "resume", "lecon", "suite") if s.get(k)]
        textes += [(f"bloc {i}", b["texte"], v.get("blocs", {}).get(str(i))) for i, b in enumerate(s["blocs"]) if b["type"] == "recit"]
        for k, t, tv in textes:
            if not tv or har.sub("", tv) != har.sub("", t):
                defauts.append(f"{s['id']} : {k} sans voyelles pour la voix ou lettres différentes (donnees/voyelles.json)")
            elif len(har.findall(tv)) < 0.5 * len(re.findall("[ء-ي]", t)):
                defauts.append(f"{s['id']} : {k} trop peu vocalisé pour la voix")
    pages =list(sortie.rglob("*.html"))
    for p in pages:
        t = p.read_text(encoding="utf-8")
        if "/assets/stats.js" not in t or "gc.zgo.at/count.js" not in t:
            defauts.append(f"{p.relative_to(sortie)} : compteur GoatCounter absent (§ 54)")
        if "<img" in t:
            defauts.append(f"{p.relative_to(sortie)} : balise <img> interdite (aucune représentation)")
        for lien in re.findall(r'href="(/[^"#?]*)', t):
            if lien.startswith("/assets/"):
                cible = sortie / lien.lstrip("/")
            else:
                if not lien.endswith("/"):
                    defauts.append(f"{p.relative_to(sortie)} : lien sans « / » final {lien}")
                cible = sortie / lien.strip("/") / "index.html" if lien != "/" else sortie / "index.html"
            if not cible.exists():
                defauts.append(f"{p.relative_to(sortie)} : lien cassé {lien}")
        for ancre in re.findall(r'href="#(h\d+)"', t):
            if f'id="{ancre}"' not in t:
                defauts.append(f"{p.relative_to(sortie)} : renvoi #{ancre} sans texte complet")
    acc = (sortie / "index.html").read_text(encoding="utf-8")
    if len(acc.encode()) > 300_000:
        defauts.append("accueil > 300 Ko")
    h1 = re.search(r"<h1>(.*?)</h1>", acc).group(1)
    if h1.count("<br>") != 1 or len(re.sub("<br>", " ", h1).split()) > 8:
        defauts.append(f"H1 de l'accueil (§ 93) : {h1}")
    print(f"{len(pages)} pages, {len(scenes['scenes'])} scènes ; DÉFAUTS {len(defauts)}")
    for d in defauts:
        print(" -", d)
    return 1 if defauts else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
