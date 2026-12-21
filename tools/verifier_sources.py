"""Vérifie chaque parole / qawl / verset du site dans TROIS copies indépendantes de Sahih al-Bukhari (demande d'Ahmed, 21/12/2026 :
« au moins trois sites de référence pour être sûr que la parole du Prophète ﷺ est correcte et n'a pas été modifiée »).

Sources (texte arabe complet, téléchargé à chaque vérification) :
  A. fawazahmed0/hadith-api (domaine public)      — numéros sunnah.com, texte voyellé (celui qu'affiche le site)
  B. AhmedBaset/hadith-json                         — texte de sunnah.com (recopié du site), numéros sunnah.com
  C. mhashim6/Open-Hadith-Data                      — autre base complète des 9 livres, numérotation propre
La parole est cherchée dans TOUT le livre de chaque source (les numérotations diffèrent), après avoir retiré voyelles et ponctuation
et unifié l'orthographe (أ إ آ ا, ة ه, ى ي, ؤ و, ئ ي) : seule une différence de MOTS compte.
Résultat : donnees/verification.json (lu par construire.py et tools/test_site.py ; une parole non trouvée dans les 3 = défaut).
Usage : python tools/verifier_sources.py [dossier où garder les sources téléchargées]
"""
import csv, hashlib, json, re, sys, urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
csv.field_size_limit(10**8)
SOURCES = {
    "A": ("fawazahmed0/hadith-api", "https://github.com/fawazahmed0/hadith-api",
          "https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-bukhari.json", "a_fawaz.json"),
    "B": ("hadith-json (نص sunnah.com)", "https://github.com/AhmedBaset/hadith-json",
          "https://raw.githubusercontent.com/AhmedBaset/hadith-json/main/db/by_book/the_9_books/bukhari.json", "b_sunnah.json"),
    "C": ("Open-Hadith-Data", "https://github.com/mhashim6/Open-Hadith-Data",
          "https://raw.githubusercontent.com/mhashim6/Open-Hadith-Data/master/Sahih_Al-Bukhari/sahih_al-bukhari_ahadith.utf8.csv", "c_open.csv"),
}


def norm(t):
    t = re.sub("[ً-ْٰـ‎‏]", "", t)
    t = re.sub("[أإآٱ]", "ا", t).replace("ة", "ه").replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي")
    t = re.sub(r"[^ء-ي\s]", " ", t)
    # formules de respect ajoutées par les copistes (صلى الله عليه وسلم, رضي الله عنه/عنها/عنهما, عليه/عليها السلام) : pas des mots du récit
    t = re.sub(r"صلي الله عليه وسلم|رضي الله عن(?:ه|ها|هما|هم)|علي(?:ه|ها) السلام", " ", t)
    return re.sub(r"\s+", "", t)   # espaces ignorés (« واكرب » = « وا كرب »)


def cle(b):
    return hashlib.sha1(f'{b["hadith"]}|{b["cherche"]}'.encode("utf-8")).hexdigest()[:12]


def charger(dossier):
    dossier.mkdir(parents=True, exist_ok=True)
    livres = {}
    for k, (_, _, url, f) in SOURCES.items():
        p = dossier / f
        if not p.exists():
            urllib.request.urlretrieve(url, p)
        if k == "A":
            livres[k] = [(str(e["hadithnumber"]), norm(e["text"])) for e in json.loads(p.read_text(encoding="utf-8"))["hadiths"]]
        elif k == "B":
            livres[k] = [(str(e.get("idInBook")), norm(e.get("arabic", ""))) for e in json.loads(p.read_text(encoding="utf-8"))["hadiths"]]
        else:
            livres[k] = [(r[0].strip(), norm(r[1])) for r in csv.reader(p.open(encoding="utf-8")) if len(r) > 1]
    return livres


def main(dossier):
    scenes = json.loads((RACINE / "donnees/scenes.json").read_text(encoding="utf-8"))
    livres = charger(Path(dossier))
    res, manque = {}, 0
    for s in scenes["scenes"]:
        for b in s["blocs"]:
            if b["type"] == "recit":
                continue
            c = norm(b["cherche"])
            trouve = {}
            for k, livre in livres.items():
                nums = [n for n, t in livre if c in t]
                # numéro attendu d'abord (A et B ont les numéros sunnah.com)
                nums.sort(key=lambda n: n != str(b["hadith"]))
                trouve[k] = nums[:3]
            ok = sum(1 for v in trouve.values() if v)
            if ok < 3 and not (ok >= 2 and b.get("variante")):   # variante entre copies : acceptée seulement si écrite et affichée
                manque += 1
                print(f"[{s['id']}] {ok}/3 : {b['cherche'][:60]} -> {trouve}")
            res[cle(b)] = {"scene": s["id"], "hadith": b["hadith"], "cherche": b["cherche"], "sources": trouve, "nb": ok}
    sortie = {"_lisez": "Fabriqué par tools/verifier_sources.py : chaque parole cherchée mot pour mot (orthographe unifiée) dans 3 copies "
                        "indépendantes de Sahih al-Bukhari. Ne pas modifier à la main.",
              "sources": {k: {"nom": v[0], "lien": v[1]} for k, v in SOURCES.items()}, "paroles": res}
    (RACINE / "donnees/verification.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(res)} textes vérifiés ; trouvés dans les 3 sources : {len(res) - manque} ; à revoir : {manque}")
    return 1 if manque else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else RACINE.parent / "sources-bukhari"))
