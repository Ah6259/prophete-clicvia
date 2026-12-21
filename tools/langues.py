"""Textes des versions traduites de prophete.clicvia.com (anglais 21/12/2026, français 21/12/2026).

Une langue = une entrée de TXT + un fichier donnees/<langue>.json (scènes, versets, chapitres, thèmes).
Règle d'Ahmed : jamais un hadith ni un verset traduit par Claude. Hadiths : extraits exacts d'une traduction publiée ;
versets : traduction officielle de QuranEnc. Le texte arabe (vérifié dans 3 copies) est toujours affiché dessous.
"""
COURRIEL = "prophete@clicvia.com"

# adresses de chaque sorte de page, par langue (« {} » = identifiant de la scène)
CHEMINS = {
    "ar": {"accueil": "/", "scene": "/mashhad/{}/", "manhaj": "/manhaj/", "khososiya": "/khososiya/", "shorout": "/shorout/"},
    "en": {"accueil": "/en/", "scene": "/en/scene/{}/", "manhaj": "/en/method/", "khososiya": "/en/privacy/", "shorout": "/en/terms/"},
    "fr": {"accueil": "/fr/", "scene": "/fr/scene/{}/", "manhaj": "/fr/methode/", "khososiya": "/fr/confidentialite/", "shorout": "/fr/conditions/"},
}
NOMS_LANGUES = {"ar": "العربية", "en": "English", "fr": "Français"}


def alts(cle, sid=None):
    """Adresses de la même page dans toutes les langues."""
    return {l: (c[cle].format(sid) if sid else c[cle]) for l, c in CHEMINS.items()}


TXT = {
    "en": {
        "nom": "As If With Him", "dir": "ltr", "locale": "en_US", "saut": "Skip to content", "menu": "Menu",
        "liens": '<a href="/en/#scenes">Scenes</a><a href="/en/method/">Method</a>', "theme": "Dark mode",
        "partager": "Share this page", "partager_t": "Share", "guil": ("“", "”"), "ancre": "scenes",
        "pied": """<p>Every word of the Prophet ﷺ on this site is quoted from Sahih al-Bukhari, with the hadith number and a link to it. English hadith text: the translation of Dr. Muhammad Muhsin Khan, as on sunnah.com. Meanings of the verses: Saheeh International, from QuranEnc.com. The narration is written by the site to bring each scene closer.</p>
<p><a href="/en/method/">Method</a> · <a href="/en/privacy/">Privacy</a> · <a href="/en/terms/">Terms of use</a> · <!--email_off--><a href="mailto:{c}">Your feedback</a><!--/email_off--></p>
<p>A site by <a href="https://clicvia.com/en/" data-goatcounter-click="lien-site/portail">Clicvia</a></p>""",
        "saw": ", peace be upon him,", "il_a_dit": "The Messenger of Allah ﷺ said", "sens": "Meaning: Saheeh International (QuranEnc)",
        "parcours": {"kubra": ("The great moments of his life ﷺ", "From the cave of Hira to the farewell, in order"),
                     "yawm": ("His day ﷺ in detail", "A whole day with him: at home, in the mosque, in the market, with the sick… to live like him")},
        "suivant": "Next scene:", "fin": "This path ends here.", "continuer": "Continue with:", "fl": "→", "fl_prec": "←",
        "nav": "Scenes", "toutes": "All scenes of this path", "scene_n": "Scene {} of {}",
        "lecon_t": "What this scene teaches you", "lecon_note": "This paragraph is written by the site; it is not part of the hadith.",
        "ecouter": "Listen to the scene", "art": "A drawn scene; the circle of light shows where the Prophet ﷺ is",
        "titre_suffixe": "", "desc_suffixe": " A scene from the life of the Prophet ﷺ, from Sahih al-Bukhari.",
        "h1": "As if with him<br>The Prophet’s life ﷺ",
        "phrase": "Live his life ﷺ scene by scene, every word he said from Sahih al-Bukhari.",
        "choix": "Where do you want to start?", "n_scenes": "{} scenes", "raccourci": "How this site is written",
        "legende": "In every scene, the circle of light shows where the Prophet ﷺ is. We never depict him, out of respect.",
        "intro_yawm": "A whole day with him ﷺ, from dawn to night: how he lived, so we can live like him.",
        "ajout": "New scenes are added regularly.",
        "titre_acc": "As If With Him — the Prophet’s life ﷺ, from Bukhari",
        "desc_acc": "Live the life of the Prophet ﷺ as if you saw him: scenes from his life, every word he said quoted from Sahih al-Bukhari.",
        "fixes": {
            "manhaj": ("Method", "How this site is written: the Prophet’s words ﷺ quoted from Sahih al-Bukhari, the narration by the site, no depiction of him.", """<h1>How this site is written</h1>
<p>1. <strong>We never write the words of the Prophet ﷺ ourselves.</strong> Every quote under “The Messenger of Allah ﷺ said” is taken from Sahih al-Bukhari. The Arabic original is always shown under the English, word for word, with the hadith number.</p>
<p>2. <strong>The English hadith text</strong> is the translation of Dr. Muhammad Muhsin Khan, as published on <a href="https://sunnah.com/bukhari" rel="noopener">sunnah.com</a>. Before a scene is published, the site’s program looks for each English quote in three copies of this translation (<a href="https://github.com/fawazahmed0/hadith-api" rel="noopener">fawazahmed0/hadith-api</a>, <a href="https://github.com/AhmedBaset/hadith-json" rel="noopener">hadith-json</a> and the <a href="https://www.npmjs.com/package/sunnah" rel="noopener">sunnah</a> package). If one copy differs by a word, the difference is shown under the quote.</p>
<p>3. <strong>The verses of the Quran</strong> are shown in Arabic. Their meaning in English is the Saheeh International translation, copied from <a href="https://quranenc.com/en/browse/english_saheeh" rel="noopener">QuranEnc.com</a>. We never translate a verse ourselves.</p>
<p>4. <strong>The narration</strong> (the place, the time, what “you see”) is written by the site, to bring the scene closer. It stays within what the hadith says.</p>
<p>5. <strong>We never depict the Prophet ﷺ</strong>, neither his face nor his body. His place in the scene is a circle of light, only as a symbol.</p>
<p>6. <strong>Numbers</strong> are the hadith numbers of sunnah.com; each one is a link to the full text. <strong>Dates</strong> are approximate, to help put the scenes in order.</p>
<p>If you see a mistake, write to us: <!--email_off--><a href="mailto:{c}">{c}</a><!--/email_off--></p>"""),
            "khososiya": ("Privacy", "Privacy policy of As If With Him: no account, no cookies, and only an anonymous count of visits.", """<h1>Privacy</h1>
<p>We do not ask you for any information, and we do not use cookies.</p>
<p>We count visits anonymously (GoatCounter), without tracking you and without keeping your address.</p>
<p>If you write to us by e-mail, we use your message only to answer you, we give it to no one, and we delete it when it is no longer needed.</p>
<p>The “Listen” button uses your own device’s voice, so the text is not sent to any service. The recitation of the verses comes from everyayah.com, only when you press the button.</p>
<p>No ads, nothing sold, and your visit is never linked to an account or a name.</p>"""),
            "shorout": ("Terms of use", "Terms of use of As If With Him: a free site, hadith texts from Sahih al-Bukhari, scenes may be shared with the source.", """<h1>Terms of use</h1>
<p>The site is free. The Arabic hadith texts are from Sahih al-Bukhari. The English hadith text is the translation of Dr. Muhammad Muhsin Khan (sunnah.com); the meanings of the verses are from Saheeh International (QuranEnc.com). The narration and drawings are the site’s own work, and you may share them with the source.</p>
<p>This site does not replace the books of the Sira and the scholars; always go back to the text of the hadith under each scene.</p>
<p>The drawings are symbolic: they do not depict the Prophet ﷺ or any companion; the circle of light only marks his place in the scene.</p>
<p>The recited verses are by Sheikh Mishary Alafasy, from everyayah.com. If you find a mistake in a text or a number, tell us and we will fix it quickly.</p>"""),
        },
        "llms": "Hadith quotes: Muhsin Khan translation (sunnah.com), checked in 3 copies; verse meanings: Saheeh International (QuranEnc).",
    },
    "fr": {
        "nom": "Comme avec lui", "dir": "ltr", "locale": "fr_FR", "saut": "Aller au contenu", "menu": "Menu",
        "liens": '<a href="/fr/#scenes">Scènes</a><a href="/fr/methode/">Méthode</a>', "theme": "Mode sombre",
        "partager": "Partager cette page", "partager_t": "Partager", "guil": ("« ", " »"), "ancre": "scenes",
        "pied": """<p>Chaque parole du Prophète ﷺ sur ce site vient de Sahih al-Bukhari, avec le numéro du hadith et un lien vers lui. Le texte arabe, vérifié mot pour mot dans trois copies, fait foi. Traduction française des hadiths : <strong>non officielle</strong> (recueil fawazahmed0, traducteur inconnu), donnée pour aider à comprendre. Sens des versets : traduction de Rachid Maach, QuranEnc.com. Le récit est écrit par le site pour rapprocher chaque scène.</p>
<p><a href="/fr/methode/">Méthode</a> · <a href="/fr/confidentialite/">Confidentialité</a> · <a href="/fr/conditions/">Conditions d’utilisation</a> · <!--email_off--><a href="mailto:{c}">Votre avis</a><!--/email_off--></p>
<p>Un site de <a href="https://clicvia.com/" data-goatcounter-click="lien-site/portail">Clicvia</a></p>""",
        "saw": ", paix et bénédictions sur lui,", "il_a_dit": "Le Messager d’Allah ﷺ a dit", "sens": "Sens : Rachid Maach (QuranEnc)",
        "parcours": {"kubra": ("Les grands moments de sa vie ﷺ", "De la grotte de Hira à l’adieu, dans l’ordre"),
                     "yawm": ("Sa journée ﷺ en détail", "Une journée entière avec lui : chez lui, à la mosquée, au marché, chez le malade… pour vivre comme lui")},
        "suivant": "Scène suivante :", "fin": "Ce chemin s’arrête ici.", "continuer": "Continuer avec :", "fl": "→", "fl_prec": "←",
        "nav": "Scènes", "toutes": "Toutes les scènes de ce chemin", "scene_n": "Scène {} sur {}",
        "lecon_t": "Ce que t’apprend cette scène", "lecon_note": "Ce paragraphe est écrit par le site ; il ne fait pas partie du hadith.",
        "ecouter": "Écouter la scène", "art": "Scène dessinée ; le cercle de lumière montre la place du Prophète ﷺ",
        "titre_suffixe": "", "desc_suffixe": " Une scène de la vie du Prophète ﷺ, d’après Sahih al-Bukhari.",
        "h1": "Comme avec lui<br>La vie du Prophète ﷺ",
        "phrase": "Vis sa vie ﷺ scène par scène, chaque parole tirée de Sahih al-Bukhari.",
        "choix": "Par où veux-tu commencer ?", "n_scenes": "{} scènes", "raccourci": "Comment ce site est écrit",
        "legende": "Dans chaque scène, le cercle de lumière montre la place du Prophète ﷺ. Nous ne le représentons jamais, par respect.",
        "intro_yawm": "Une journée entière avec lui ﷺ, de l’aube à la nuit : comment il vivait, pour vivre comme lui.",
        "ajout": "De nouvelles scènes sont ajoutées régulièrement.",
        "titre_acc": "Comme avec lui — la vie du Prophète ﷺ, d’après Bukhari",
        "desc_acc": "Vis la vie du Prophète ﷺ comme si tu le voyais : des scènes de sa vie, chaque parole tirée de Sahih al-Bukhari.",
        "fixes": {
            "manhaj": ("Méthode", "Comment ce site est écrit : les paroles du Prophète ﷺ tirées de Sahih al-Bukhari, le récit écrit par le site, aucune image de lui.", """<h1>Comment ce site est écrit</h1>
<p>1. <strong>Nous n’écrivons jamais nous-mêmes les paroles du Prophète ﷺ.</strong> Chaque citation sous « Le Messager d’Allah ﷺ a dit » vient de Sahih al-Bukhari. Le texte arabe original est toujours affiché sous le français, mot pour mot, avec le numéro du hadith.</p>
<p>2. <strong>Le texte arabe fait foi.</strong> Avant de publier une scène, le programme du site cherche chaque parole arabe dans trois copies complètes et indépendantes de Sahih al-Bukhari. Si une copie diffère d’un mot, la différence est écrite sous le texte.</p>
<p>3. <strong>La traduction française des hadiths n’est pas officielle.</strong> Il n’existe pas, à notre connaissance, de traduction française complète de Bukhari publiée librement et révisée. Nous recopions, sans changer un mot, la traduction française du recueil <a href="https://github.com/fawazahmed0/hadith-api" rel="noopener">fawazahmed0/hadith-api</a> (traducteur inconnu), pour aider à comprendre. Le programme vérifie que chaque extrait s’y trouve tel quel. En cas de doute, c’est le texte arabe qui compte.</p>
<p>4. <strong>Les versets du Coran</strong> sont affichés en arabe. Leur sens en français est la traduction de Rachid Maach, copiée de <a href="https://quranenc.com/fr/browse/french_rashid" rel="noopener">QuranEnc.com</a> (traductions révisées). Nous ne traduisons jamais un verset nous-mêmes.</p>
<p>5. <strong>Le récit</strong> (le lieu, le moment, ce que « tu vois ») est écrit par le site pour rapprocher la scène. Il reste dans les limites de ce que dit le hadith.</p>
<p>6. <strong>Nous ne représentons jamais le Prophète ﷺ</strong>, ni son visage ni son corps. Sa place dans la scène est un cercle de lumière, seulement comme symbole.</p>
<p>7. <strong>Les numéros</strong> sont ceux des hadiths sur sunnah.com ; chacun est un lien vers le texte complet. <strong>Les dates</strong> sont approximatives, pour aider à mettre les scènes dans l’ordre.</p>
<p>Si tu vois une erreur, écris-nous : <!--email_off--><a href="mailto:{c}">{c}</a><!--/email_off--></p>"""),
            "khososiya": ("Confidentialité", "Confidentialité de Comme avec lui : pas de compte, pas de cookies, seulement un comptage anonyme des visites.", """<h1>Confidentialité</h1>
<p>Nous ne te demandons aucune information et nous n’utilisons pas de cookies.</p>
<p>Nous comptons les visites de façon anonyme (GoatCounter), sans te suivre et sans garder ton adresse.</p>
<p>Si tu nous écris par e-mail, ton message sert seulement à te répondre ; nous ne le donnons à personne et nous le supprimons quand il n’est plus utile.</p>
<p>Le bouton « Écouter » utilise la voix de ton propre appareil : le texte n’est envoyé à aucun service. La récitation des versets vient d’everyayah.com, seulement quand tu appuies sur le bouton.</p>
<p>Pas de publicité, rien n’est vendu, et ta visite n’est jamais liée à un compte ou à un nom.</p>"""),
            "shorout": ("Conditions d’utilisation", "Conditions d’utilisation de Comme avec lui : site gratuit, hadiths de Sahih al-Bukhari, scènes à partager avec la source.", """<h1>Conditions d’utilisation</h1>
<p>Le site est gratuit. Les textes arabes des hadiths viennent de Sahih al-Bukhari. La traduction française des hadiths n’est pas officielle (recueil fawazahmed0) ; le sens des versets vient de la traduction de Rachid Maach (QuranEnc.com). Le récit et les dessins sont l’œuvre du site : tu peux les partager en citant la source.</p>
<p>Ce site ne remplace pas les livres de la Sîra ni les savants ; reviens toujours au texte du hadith sous chaque scène.</p>
<p>Les dessins sont symboliques : ils ne représentent ni le Prophète ﷺ ni aucun compagnon ; le cercle de lumière marque seulement sa place dans la scène.</p>
<p>Les versets récités sont lus par le cheikh Mishary Alafasy (everyayah.com). Si tu trouves une erreur dans un texte ou un numéro, dis-le-nous et nous la corrigerons vite.</p>"""),
        },
        "llms": "Paroles : traduction française NON officielle (fawazahmed0, traducteur inconnu), texte arabe vérifié dans 3 copies affiché dessous ; versets : Rachid Maach (QuranEnc).",
    },
}
