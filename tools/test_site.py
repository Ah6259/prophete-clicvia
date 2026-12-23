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
            elif v["nb"] < 3:   # 23/12/2026 (Ahmed) : jamais publié s'il n'est pas dans les 3 copies, même avec une variante
                defauts.append(f"{s['id']} : trouvé dans {v['nb']}/3 sources seulement : {b['cherche'][:40]}")
    # 23/12/2026 (Ahmed, PROPHETE.VERIF) : chaque texte vérifié LETTRE PAR LETTRE avec voyelles (tools/verifier_lettres.py) ;
    # voyelles différentes de sunnah.com = affiché sans voyelles
    vl = json.loads((RACINE / "donnees/verification_lettres.json").read_text(encoding="utf-8"))["textes"]
    for s in scenes["scenes"]:
        for b in s["blocs"]:
            if b["type"] != "recit" and hashlib.sha1(f'{b["hadith"]}|{b["cherche"]}'.encode("utf-8")).hexdigest()[:12] not in vl:
                defauts.append(f"{s['id']} : pas vérifié lettre par lettre (python tools/verifier_lettres.py) : {b['cherche'][:40]}")
    # 23/12/2026 (Ahmed) : ARABE SEULEMENT (français et anglais retirés : personne pour les vérifier) ; plus aucun son (voix, récitation)
    for dossier in ("en", "fr"):
        if (sortie / dossier).exists():
            defauts.append(f"/{dossier}/ construit : le site est en arabe seulement tant que les traductions ne sont pas vérifiées")
    pages =list(sortie.rglob("*.html"))
    for p in pages:
        t = p.read_text(encoding="utf-8")
        if "/assets/stats.js" not in t or "gc.zgo.at/count.js" not in t:
            defauts.append(f"{p.relative_to(sortie)} : compteur GoatCounter absent (§ 54)")
        if "data-lire" in t or "ecoute" in t or "everyayah" in t or "<audio" in t:
            defauts.append(f"{p.relative_to(sortie)} : son (voix ou récitation) présent : retiré le 23/12/2026")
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
