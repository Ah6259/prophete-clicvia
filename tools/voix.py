"""Fichier audio MP3 d'une scène, pour écouter écran éteint (à vélo, en voiture) — demande d'Ahmed, 21/12/2026. ESSAI.

Récit, paroles, leçon : voix libre Piper (arabe), lente. Versets : JAMAIS de voix de synthèse, la récitation de Mishary Alafasy
(everyayah.com). Silence court entre les morceaux. Lancé par le robot « essai-voix » (rien à installer sur le PC).
Usage : python tools/voix.py <id de scène> <modèle .onnx> <dossier de sortie>
"""
import json, re, subprocess, sys, urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "tools"))
from construire import extraire, dire  # noqa: E402


def morceaux(s, hadiths):
    yield ("voix", dire(s["titre"]))
    for b in s["blocs"]:
        if b["type"] == "recit":
            yield ("voix", dire(b["texte"]))
            continue
        t = extraire(hadiths[str(b["hadith"])]["texte"], b["cherche"])
        if b["type"] == "verset":
            for a in b["ayat"].split():
                yield ("ayah", a)
        elif b["type"] == "parole":
            yield ("voix", dire("قال رسول الله ﷺ: " + t))
        else:
            yield ("voix", dire(b["qui"] + ": " + t))
    if s.get("lecon"):
        yield ("voix", dire("ما تتعلّمه من هذا المشهد: " + s["lecon"]))


def main(sid, modele, sortie):
    sortie = Path(sortie); sortie.mkdir(parents=True, exist_ok=True)
    scenes = json.loads((RACINE / "donnees/scenes.json").read_text(encoding="utf-8"))
    hadiths = json.loads((RACINE / "donnees/hadiths.json").read_text(encoding="utf-8"))["hadiths"]
    s = next(x for x in scenes["scenes"] if x["id"] == sid)
    tmp = sortie / f"_{sid}"; tmp.mkdir(exist_ok=True)
    liste = []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono", "-t", "0.7", str(tmp / "pause.wav")], check=True)
    for k, (genre, v) in enumerate(morceaux(s, hadiths)):
        f = tmp / f"{k:03d}.wav"
        if genre == "voix":
            subprocess.run(["piper", "--model", modele, "--length_scale", "1.15", "--sentence_silence", "0.45", "--output_file", str(f)],
                           input=v.encode("utf-8"), check=True)
        else:
            mp3 = tmp / f"{v}.mp3"
            urllib.request.urlretrieve(f"https://everyayah.com/data/Alafasy_128kbps/{v}.mp3", mp3)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "22050", "-ac", "1", str(f)], check=True)
        liste += [f, tmp / "pause.wav"]
    (tmp / "liste.txt").write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in liste), encoding="utf-8", newline="\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "liste.txt"),
                    "-af", "loudnorm=I=-18", "-ac", "1", "-b:a", "48k", str(sortie / f"{sid}.mp3")], check=True)
    print(f"{sid}.mp3 : {len(liste) // 2} morceaux")


if __name__ == "__main__":
    main(*sys.argv[1:4])
