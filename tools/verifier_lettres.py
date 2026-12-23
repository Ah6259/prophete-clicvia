"""Vérification LETTRE PAR LETTRE, voyelles et ponctuation comprises, de chaque parole / qawl / verset affiché (Ahmed, 23/12/2026 :
« des connaisseurs du hadith : une faute de frappe, une virgule ou une voyelle peut changer le sens ; c'est dangereux de publier ce
que le Prophète ﷺ n'a pas dit »).

verifier_sources.py comparait les MOTS sans voyelles dans 3 copies. Ici, le texte AFFICHÉ (source A, fawazahmed0, voyellé) est comparé
caractère par caractère au même passage dans la source B (texte de sunnah.com, voyellé) : lettres, voyelles (harakat), shadda, sukun,
ponctuation. Seuls les espaces en trop sont ignorés. La source C (Open-Hadith-Data) n'a pas de voyelles : elle reste vérifiée par
verifier_sources.py (mots).

Résultat : donnees/verification_lettres.json (lu par construire.py : une parole qui diffère est refusée) et
relecture/relecture-hadiths.html : la feuille de relecture pour le connaisseur (toutes les paroles, différences surlignées).
Usage : python tools/verifier_lettres.py [dossier des sources téléchargées par verifier_sources.py]
"""
import difflib, html, json, re, sys, unicodedata
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from construire import extraire  # noqa: E402  (même découpe que l'affichage)
from verifier_sources import SOURCES, cle, norm  # noqa: E402
import urllib.request  # noqa: E402

ESP = re.compile(r"\s+")


def charger(dossier):
    dossier.mkdir(parents=True, exist_ok=True)
    out = {}
    for k in ("A", "B"):
        _, _, url, f = SOURCES[k]
        p = dossier / f
        if not p.exists():
            urllib.request.urlretrieve(url, p)
        d = json.loads(p.read_text(encoding="utf-8"))["hadiths"]
        out[k] = {str(e["hadithnumber"]): e["text"] for e in d} if k == "A" else {str(e.get("idInBook")): e.get("arabic", "") for e in d}
    return out


def ecarts(a, b):
    """Liste des différences caractère par caractère (contexte de 12 caractères)"""
    s = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return [{"A": a[max(0, i1 - 12):i2 + 12], "B": b[max(0, j1 - 12):j2 + 12], "quoi": op}
            for op, i1, i2, j1, j2 in s.get_opcodes() if op != "equal"]


def main(dossier):
    scenes = json.loads((RACINE / "donnees/scenes.json").read_text(encoding="utf-8"))["scenes"]
    affiche = json.loads((RACINE / "donnees/hadiths.json").read_text(encoding="utf-8"))["hadiths"]
    src = charger(Path(dossier))
    NB = {k: norm(v) for k, v in src["B"].items()}
    res, lignes, nb_diff, nb_absent = {}, [], 0, 0
    for s in scenes:
        for b in s["blocs"]:
            if b["type"] == "recit":
                continue
            n = str(b["hadith"])
            ta = extraire(affiche[n]["texte"], b["cherche"]) if n in affiche else None
            # B : le même passage cherché dans TOUT le livre (numérotation de B parfois décalée), numéro attendu d'abord
            c = norm(b["cherche"])
            cands = sorted((k for k, v in src["B"].items() if c in NB[k]), key=lambda k: k != n)
            tb = next((x for x in (extraire(src["B"][k], b["cherche"]) for k in cands) if x), None)
            # NFC : même signes écrits dans un autre ordre (shadda puis kasra / kasra puis shadda) = même texte
            ta_n, tb_n = (unicodedata.normalize("NFC", ESP.sub(" ", x or "").strip()) for x in (ta, tb))
            if not ta or not tb:
                etat, d = "absent", []
                nb_absent += 1
            elif ta_n == tb_n:
                etat, d = "identique", []
            else:
                etat, d = "different", ecarts(ta_n, tb_n)
                nb_diff += 1
            res[cle(b)] = {"scene": s["id"], "hadith": b["hadith"], "type": b["type"], "etat": etat, "ecarts": d}
            lignes.append((s, b, ta_n, tb_n, etat, d))
    (RACINE / "donnees/verification_lettres.json").write_text(json.dumps(
        {"_lisez": "Fabriqué par tools/verifier_lettres.py : texte affiché (A, fawazahmed0) comparé caractère par caractère, voyelles et "
                   "ponctuation comprises, au texte de sunnah.com (B). Ne pas modifier à la main.", "textes": res},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    # feuille de relecture pour le connaisseur
    E = html.escape
    tr = []
    for i, (s, b, ta, tb, etat, d) in enumerate(lignes, 1):
        qui = {"parole": "قال رسول الله ﷺ", "verset": "آية", "qawl": b.get("qui", "")}[b["type"]]
        diff = "".join(f'<div class="d">A: {E(x["A"])}<br>B: {E(x["B"])}</div>' for x in d)
        tr.append(f'<tr class="{etat}"><td>{i}</td><td>{E(s["titre"])}</td><td>{E(qui)}</td><td class="t">{E(ta)}{diff}</td>'
                  f'<td><a href="https://sunnah.com/bukhari:{b["hadith"]}">البخاري {b["hadith"]}</a></td>'
                  f'<td>{"✓ مطابق" if etat == "identique" else ("⚠ يختلف" if etat == "different" else "⚠ غير موجود")}</td><td class="c">☐ صحيح<br>☐ يُصحَّح</td></tr>')
    (RACINE / "relecture").mkdir(exist_ok=True)
    (RACINE / "relecture/relecture-hadiths.html").write_text(
        '<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow"><meta name="viewport" content="width=device-width,initial-scale=1"><title>مراجعة نصوص الأحاديث — كأنك معه</title><style>'
        'body{font:17px/1.9 "Amiri","Traditional Arabic",serif;margin:24px}table{border-collapse:collapse;width:100%}td,th{border:1px solid #999;'
        'padding:6px;vertical-align:top}.t{font-size:20px}.different{background:#fff3cd}.absent{background:#f8d7da}.d{font-size:14px;color:#8a4b00;'
        'margin-top:6px;border-top:1px dashed #c90}.c{white-space:nowrap}@media print{tr{break-inside:avoid}}</style></head><body>'
        '<h1>مراجعة نصوص الأحاديث المنقولة في موقع «كأنك معه»</h1>'
        '<p>كل سطر: النص كما يظهر في الموقع (بالتشكيل)، ورقم الحديث في صحيح البخاري (ترقيم sunnah.com). المطلوب: مقابلته حرفًا بحرف، '
        'بالتشكيل وعلامات الترقيم، بطبعة موثوقة من صحيح البخاري، ووضع علامة «صحيح» أو «يُصحَّح» مع التصحيح.</p>'
        f'<p>عدد النصوص: {len(lignes)} · مطابق لنص sunnah.com حرفًا بحرف: {len(lignes) - nb_diff - nb_absent} · يختلف: {nb_diff} · غير موجود: {nb_absent}</p>'
        '<table><tr><th>#</th><th>المشهد</th><th>القائل</th><th>النص المعروض</th><th>المصدر</th><th>المقارنة الآلية</th><th>المراجِع</th></tr>'
        + "".join(tr) + "</table></body></html>\n", encoding="utf-8", newline="\n")
    print(f"{len(lignes)} textes : identiques à sunnah.com lettre par lettre {len(lignes) - nb_diff - nb_absent}, différents {nb_diff}, absents {nb_absent}")
    return 1 if nb_diff or nb_absent else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else RACINE.parent / "sources-bukhari"))
