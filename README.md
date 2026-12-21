# prophete.clicvia.com — كأنك معه

Vie du Prophète ﷺ racontée en scènes, d'après Sahih al-Bukhari (texte arabe, numéros sunnah.com).
- `donnees/scenes.json` : les scènes (récit + extraits SANS voyelles des hadiths) ; `donnees/hadiths.json` : texte exact (fabriqué par `tools/importer_hadiths.py`).
- `tools/construire.py --sortie <dossier>` : retrouve chaque parole mot pour mot, sinon s'arrête ; `tools/test_site.py <dossier>`.
- Robot `publier` : construit, teste et met en ligne à chaque envoi (pages jamais dans git).
- Continuité : sans Claude, ajouter une scène = copier un bloc de `scenes.json`, mettre le n° du hadith et l'extrait, lancer l'import puis envoyer.
