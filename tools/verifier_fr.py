"""Version française : vérifie que chaque citation française de donnees/fr.json est un extrait EXACT de la traduction française
de Sahih al-Bukhari du recueil fawazahmed0 (fra-bukhari, même numéro de hadith). Cette traduction est NON officielle
(traducteur inconnu) et n'existe qu'en une copie : le site l'écrit en bas de chaque page et dans /fr/methode/ ;
le texte arabe, vérifié dans 3 copies (tools/verifier_sources.py), est toujours affiché sous le français.
Résultat : donnees/verification_fr.json (lu par tools/test_site.py).
Usage : python tools/verifier_fr.py [dossier où garder la copie téléchargée]
"""
import hashlib, json, re, sys, urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
URL = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/fra-bukhari.json"


def norm(t):
    return re.sub(r"\s+", " ", re.sub(r"[\W_]+", " ", t.lower().replace("’", "'").replace("‘", "'"))).strip()


def cle(hadith, fr):
    return hashlib.sha1(f"{hadith}|{fr}".encode("utf-8")).hexdigest()[:12]


def main(dossier):
    dossier.mkdir(parents=True, exist_ok=True)
    f = dossier / "fra-bukhari.json"
    if not f.exists():
        print("téléchargement", URL); urllib.request.urlretrieve(URL, f)
    FR = {h["hadithnumber"]: norm(h["text"]) for h in json.loads(f.read_text(encoding="utf-8"))["hadiths"]}
    scenes = {s["id"]: s for s in json.loads((RACINE / "donnees/scenes.json").read_text(encoding="utf-8"))["scenes"]}
    fr = json.loads((RACINE / "donnees/fr.json").read_text(encoding="utf-8"))["scenes"]
    res, pb = {}, 0
    for sid, e in fr.items():
        for ar, b in zip(scenes[sid]["blocs"], e["blocs"]):
            if ar["type"] in ("recit", "verset"):
                continue
            ok = norm(b["fr"]) in FR.get(ar["hadith"], "")
            res[cle(ar["hadith"], b["fr"])] = {"hadith": ar["hadith"], "ok": ok}
            if not ok:
                pb += 1; print(f"{sid} : {ar['hadith']} introuvable : {b['fr'][:70]}")
    (RACINE / "donnees/verification_fr.json").write_text(json.dumps({"_lisez": "écrit par tools/verifier_fr.py", "citations": res},
                                                                    ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(res)} citations françaises vérifiées ; problèmes {pb}")
    return 1 if pb else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / ".cache/prophete-sources-fr"))
