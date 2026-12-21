"""Copie dans donnees/hadiths.json le texte arabe EXACT (avec voyelles) des hadiths de Sahih al-Bukhari cités par donnees/scenes.json.

Source : fawazahmed0/hadith-api (domaine public, « Unlicense »), même numérotation que sunnah.com (bukhari:N).
Usage : python tools/importer_hadiths.py [fichier ara-bukhari.json déjà téléchargé]
"""
import json, sys, urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SOURCE = "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-bukhari.json"


def charger(arg):
    if arg:
        return json.loads(Path(arg).read_text(encoding="utf-8"))
    with urllib.request.urlopen(SOURCE, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    scenes = json.loads((RACINE / "donnees/scenes.json").read_text(encoding="utf-8"))
    voulus = sorted({n for s in scenes["scenes"] for n in s["hadiths"]} |
                    {b["hadith"] for s in scenes["scenes"] for b in s["blocs"] if "hadith" in b})
    d = charger(sys.argv[1] if len(sys.argv) > 1 else None)
    livres = d["metadata"]["sections"]
    tous = {e["hadithnumber"]: e for e in d["hadiths"]}
    sortie = {"_lisez": "Texte arabe exact de Sahih al-Bukhari (fawazahmed0/hadith-api, domaine public), numéros = sunnah.com/bukhari:N. "
                        "Fichier fabriqué par tools/importer_hadiths.py : ne jamais le modifier à la main.",
              "source": SOURCE, "hadiths": {}}
    manque = [n for n in voulus if n not in tous]
    if manque:
        sys.exit(f"Hadiths introuvables dans la source : {manque}")
    for n in voulus:
        e = tous[n]
        ref = e.get("reference") or {}
        sortie["hadiths"][str(n)] = {"texte": e["text"], "livre": ref.get("book"),
                                     "livre_nom": livres.get(str(ref.get("book")), ""), "dans_livre": ref.get("hadith")}
    (RACINE / "donnees/hadiths.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(voulus)} hadiths copiés : {voulus}")


if __name__ == "__main__":
    main()
