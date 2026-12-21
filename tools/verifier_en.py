"""Version anglaise : vérifie chaque citation anglaise de donnees/en.json dans TROIS copies de la traduction Muhsin Khan
de Sahih al-Bukhari (même règle que l'arabe, demande d'Ahmed 21/12/2026 : jamais une parole modifiée, 3 sources).

  A. fawazahmed0/hadith-api, eng-bukhari (numéros sunnah.com) : la citation doit être DANS le hadith de même numéro
  B. hadith-json (texte de sunnah.com)            : cherchée dans tout le livre
  C. paquet npm « sunnah » (texte de sunnah.com)  : cherchée dans tout le livre
Comparaison après minuscules, ponctuation retirée. Règle : trouvée dans A ET dans au moins 2 copies sur 3 ;
si une copie diffère d'un mot, le bloc porte « variante » (affichée sous la citation, jamais cachée).
Résultat : donnees/verification_en.json (lu par tools/test_site.py).
Usage : python tools/verifier_en.py [dossier où garder les copies téléchargées]
"""
import gzip, hashlib, json, re, sys, urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SOURCES = {
    "A": ("https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-bukhari.json", "a_eng.json"),
    "B": ("https://raw.githubusercontent.com/AhmedBaset/hadith-json/main/db/by_book/the_9_books/bukhari.json", "b_sunnah.json"),
    "C": ("https://cdn.jsdelivr.net/npm/sunnah@1.5.0/books/sahih-al-bukhari/data/bukhari.json.gz", "c_sunnahnpm.json.gz"),
}


def norm(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", t.lower().replace("`", "").replace("'", ""))).strip()


def cle(hadith, en):
    return hashlib.sha1(f"{hadith}|{en}".encode("utf-8")).hexdigest()[:12]


def charger(dossier):
    dossier.mkdir(parents=True, exist_ok=True)
    for k, (url, nom) in SOURCES.items():
        f = dossier / nom
        if not f.exists():
            print("téléchargement", k, url)
            urllib.request.urlretrieve(url, f)
    a = json.loads((dossier / "a_eng.json").read_text(encoding="utf-8"))
    A = {h["hadithnumber"]: norm(h["text"]) for h in a["hadiths"]}
    lire = lambda d: " | ".join(norm((h.get("english") or {}).get("narrator", "") + " " + (h.get("english") or {}).get("text", ""))
                                for h in d["hadiths"])
    B = lire(json.loads((dossier / "b_sunnah.json").read_text(encoding="utf-8")))
    C = lire(json.load(gzip.open(dossier / "c_sunnahnpm.json.gz", "rt", encoding="utf-8")))
    return A, B, C


def main(dossier):
    A, B, C = charger(dossier)
    scenes = {s["id"]: s for s in json.loads((RACINE / "donnees/scenes.json").read_text(encoding="utf-8"))["scenes"]}
    en = json.loads((RACINE / "donnees/en.json").read_text(encoding="utf-8"))["scenes"]
    res, pb = {}, 0
    for sid, e in en.items():
        for ar, b in zip(scenes[sid]["blocs"], e["blocs"]):
            if ar["type"] in ("recit", "verset"):
                continue
            q = norm(b["en"]); h = ar["hadith"]
            ok = [q in A.get(h, ""), q in B, q in C]
            res[cle(h, b["en"])] = {"hadith": h, "nb": sum(ok), "A": ok[0], "B": ok[1], "C": ok[2]}
            if not ok[0] or (sum(ok) < 2 and not b.get("variante")):
                pb += 1; print(f"{sid} : {h} {ok} : {b['en'][:70]}")
    (RACINE / "donnees/verification_en.json").write_text(json.dumps({"_lisez": "écrit par tools/verifier_en.py", "citations": res},
                                                                    ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(res)} citations anglaises vérifiées ; problèmes {pb}")
    return 1 if pb else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / ".cache/prophete-sources-en"))
