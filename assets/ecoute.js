// Lecture à voix haute d'une scène (enfants qui ne savent pas lire, adultes qui écoutent) — demande d'Ahmed, 21/12/2026.
// Récit, paroles et leçon : voix arabe de l'appareil (speechSynthesis), lente et calme. Versets du Coran : JAMAIS une voix de
// synthèse, toujours la récitation de Mishary Alafasy (everyayah.com, data-ayat="SSSAAA ..."). L'élément lu est surligné.
// Écoute continue (Ahmed, 21/12/2026 : « qu'il ne s'ennuie pas et veuille continuer à vivre avec lui ») : à la fin d'une scène,
// la phrase « المشهد التالي » est lue, puis la scène suivante est chargée DANS la même page et l'écoute continue
// (écran éteint ou à vélo : rien à toucher). Le bouton « إيقاف مؤقت » arrête tout.
(function () {
  var b = document.getElementById("ecouter");
  if (!b) return;
  var LANGUE = document.documentElement.lang, EN = LANGUE !== "ar", FR = LANGUE === "fr";   // pages /en/ et /fr/ : voix et textes de la page
  var LG = new RegExp("^" + LANGUE, "i"), DEF = { ar: "ar-SA", en: "en-US", fr: "fr-FR" }[LANGUE] || LANGUE;
  var S = window.speechSynthesis, elts = [];
  var audio = new Audio(), i = 0, morceaux = [], m = 0, actif = false, voix = null, calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var msg = null;
  function choisir() {
    var v = S ? S.getVoices() : [];
    voix = v.filter(function (x) { return LG.test(x.lang) && /natural|online|neural|google/i.test(x.name); })[0] ||
           v.filter(function (x) { return LG.test(x.lang); })[0] || null;
  }
  if (S) { choisir(); S.onvoiceschanged = choisir; }
  // Pas de voix arabe sur l'appareil (demande d'Ahmed, 21/12/2026) : on explique comment l'installer, selon l'appareil
  var ua = navigator.userAgent, aideVue = false;
  function aide(panne) {
    var t;
    var GV = '<a href="https://play.google.com/store/apps/details?id=com.google.android.tts" rel="noopener" translate="no">Speech Services by Google</a>';
    if (EN) {
      msg.innerHTML = FR ? "<strong>" + (panne ? "La voix de l’appareil n’a pas pu lire la scène." : "Pas de voix française sur cet appareil.") + "</strong> Installe-en une dans les réglages « synthèse vocale » de ton appareil (sur Android : l’application " + GV + "), puis recharge la page." +
        " Ou appuie encore sur « Écouter » pour entendre seulement la récitation des versets." : "<strong>" + (panne ? "The device voice could not read the scene." : "No English voice on this device.") + "</strong> Install one in your device's text-to-speech settings (on Android: the " + GV + " app), then reload the page." +
        " Or press “Listen” again to hear only the recitation of the verses.";
      msg.hidden = false; aideVue = true; return;
    }
    // 21/12/2026 (Ahmed : « ce lien ne fonctionne pas sur téléphone ») : Chrome Android refuse d'ouvrir les réglages depuis une page ;
    // on donne le chemin par la RECHERCHE des réglages + un lien normal vers l'application de voix de Google (Play Store).
    // Noms anglais en translate="no" : la traduction automatique du téléphone changeait « محرّك Google » en « Google Drive ».
    if (/Android/i.test(ua)) t = "على أندرويد: ١) ثبّت أو حدّث تطبيق " + GV + ". ٢) افتح الإعدادات واكتب في البحث: <span translate=\"no\">Text-to-speech</span> (تحويل النص إلى كلام). " +
      "٣) اختر المحرّك <span translate=\"no\">Speech Services by Google</span>، ثم ⚙ ← تثبيت بيانات الصوت ← العربية.";
    else if (/iPhone|iPad|iPod/i.test(ua)) t = "على آيفون أو آيباد: الإعدادات ← تسهيلات الاستخدام ← المحتوى المنطوق ← الأصوات ← العربية ← نزّل صوتًا.";
    else if (/Windows/i.test(ua)) t = "على ويندوز: الإعدادات ← الوقت واللغة ← الكلام ← إضافة أصوات ← العربية." +
      ' <a href="ms-settings:speech">افتح إعدادات الكلام</a>. أو افتح هذا الموقع في متصفح Microsoft Edge: فيه أصوات عربية جاهزة.';
    else if (/Mac/i.test(ua)) t = "على ماك: إعدادات النظام ← تسهيلات الاستخدام ← المحتوى المنطوق ← صوت النظام ← إدارة الأصوات ← العربية.";
    else t = "ثبّت صوتًا عربيًا من إعدادات «تحويل النص إلى كلام» في جهازك.";
    msg.innerHTML = (panne ? "<strong>لم يستطع صوت الجهاز أن يقرأ المشهد.</strong> قد يكون الصوت العربي غير مُنزَّل بالكامل. " : "<strong>لا يوجد صوت عربي على هذا الجهاز.</strong> ") + t +
      "<br>بعد التثبيت، أعد تحميل الصفحة. أو اضغط «استمع» مرة أخرى لتسمع تلاوة الآيات فقط.";
    msg.hidden = false; aideVue = true;
  }
  // petit bouton rond « haut-parleur » (Ahmed 21/12 : comme sur les autres sites, pas un grand bouton)
  var HP = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9H4z"/><path d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12"/></svg>';
  var PAUSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14M16 5v14"/></svg>';
  function etiquette() {
    var t = FR ? (actif ? "Pause" : (entame ? "Continuer l’écoute" : "Écouter la scène")) :
            EN ? (actif ? "Pause" : (entame ? "Continue listening" : "Listen to the scene")) :
                 (actif ? "إيقاف مؤقت" : (entame ? "تابع الاستماع" : "استمع إلى المشهد"));
    // 21/12/2026 (Ahmed : « comment arrêter le son au milieu de la scène, le bouton est difficile à trouver ») :
    // pendant l'écoute (et en pause au milieu), le bouton devient une grande pastille fixée en bas de l'écran, avec son nom écrit
    var milieu = actif || entame;
    b.classList.toggle("flottant", milieu);
    b.innerHTML = (actif ? PAUSE : HP) + (milieu ? "<span>" + t + "</span>" : "");
    b.setAttribute("aria-label", t); b.title = t; b.setAttribute("aria-pressed", actif);
  }
  function marquer() {
    elts.forEach(function (e, k) { e.classList.toggle("lu", k === i && actif); });
    if (actif && elts[i]) elts[i].scrollIntoView({ block: "center", behavior: calme ? "auto" : "smooth" });
  }
  function couper(t) {   // phrases courtes : certains navigateurs coupent une lecture de plus de ~15 s
    return t.split(/(?<=[.؟!:،?;])\s+/).reduce(function (a, p) {
      if (a.length && (a[a.length - 1] + " " + p).length < 180) a[a.length - 1] += " " + p; else a.push(p); return a;
    }, []);
  }
  function suivant() { i++; m = 0; morceaux = []; jouer(); }
  function jouer() {
    if (!actif) return;
    if (i >= elts.length) {
      var n = document.querySelector(EN ? 'a.prochain[href^="/' + LANGUE + '/scene/"]' : 'a.prochain[href^="/mashhad/"]');
      if (n && parle) return charger(n.getAttribute("href"));   // enchaînement seulement si la voix a VRAIMENT parlé dans cette scène
      actif = false; entame = false; i = 0; etiquette(); marquer(); return;
    }
    var e = elts[i]; marquer();
    if (e.dataset.ayat) {   // versets : récitation, un fichier par verset
      if (!morceaux.length) morceaux = e.dataset.ayat.split(" ");
      if (m >= morceaux.length) return suivant();
      audio.src = "https://everyayah.com/data/Alafasy_128kbps/" + morceaux[m++] + ".mp3";
      audio.onended = jouer; audio.onerror = jouer; audio.play().catch(function () { suivant(); });
      return;
    }
    if (!S || (!voix && S.getVoices().length)) return suivant();   // aucune voix dans la langue (liste VIDE = Samsung : on essaie quand même) : seulement les versets (après l'aide, voir le clic)
    if (!morceaux.length) morceaux = couper(e.dataset.lire);
    if (m >= morceaux.length) return suivant();
    // 21/12/2026 (Ahmed, téléphone : « il saute à la fin de la page sans rien écouter ») : une voix qui échoue sans bruit
    // (erreur, fin immédiate, ou rien du tout) ne fait plus défiler la scène : un essai sans voix imposée, puis arrêt + aide.
    var u = new SpeechSynthesisUtterance(morceaux[m++]), j = ++jeton, parti = false, fini = false;
    // 21/12/2026 (Ahmed, Samsung Internet : voix arabe installée mais liste des voix vide) : on essaie quand même avec la langue seule
    u.lang = voix ? voix.lang : DEF; if (voix && !sansVoix) u.voice = voix; u.rate = 0.85; u.pitch = 1;
    function echec() { if (fini || j !== jeton) return; fini = true; clearTimeout(garde); rate(); }
    u.onstart = function () { if (j !== jeton) return; parti = true; parle = true; echecs = 0; clearTimeout(garde); };
    u.onend = function () { if (fini || j !== jeton) return; if (!parti) return echec(); fini = true; setTimeout(jouer, 250); };
    u.onerror = function (ev) { if (ev && (ev.error === "interrupted" || ev.error === "canceled") && !actif) return; echec(); };
    var garde = setTimeout(function () { if (!parti) { try { S.cancel(); } catch (x) {} echec(); } }, 6000);
    S.speak(u);
  }
  var entame = false, jeton = 0, echecs = 0, parle = false, sansVoix = false;
  function rate() {   // la voix n'a pas parlé : on reprend le même morceau une fois, sans imposer la voix ; sinon on s'arrête
    if (!actif) return;
    m--; echecs++;
    if (echecs === 1 && voix) { sansVoix = true; setTimeout(jouer, 300); return; }
    actif = false; entame = false; etiquette(); marquer(); aide(true);
  }
  function charger(url) {   // scène suivante sans quitter la page : la lecture continue
    fetch(url).then(function (r) { if (!r.ok) throw r.status; return r.text(); }).then(function (html) {
      var doc = new DOMParser().parseFromString(html, "text/html"), nouveau = doc.getElementById("contenu");
      if (!nouveau) throw 0;
      document.getElementById("contenu").replaceWith(nouveau); document.title = doc.title;
      history.pushState({}, "", url); window.scrollTo(0, 0);
      try { if (window.goatcounter && window.goatcounter.count) window.goatcounter.count({ path: "/prophete-clicvia" + url }); } catch (e) {}
      monter(true);
    }).catch(function () { location.href = url; });
  }
  window.addEventListener("popstate", function () { location.reload(); });
  function clic() {
    if (actif) { actif = false; if (S) S.cancel(); audio.pause(); if (m) m--; }
    else {
      if (S) choisir();
      if ((!S || (!voix && S.getVoices().length)) && !aideVue) { aide(); return; }   // des voix, mais aucune dans la langue : l'aide (PC Chrome : pas d'arabe)   // navigateur sans lecture vocale : l'aide, rien ne démarre (liste des voix vide = on essaie quand même)
      actif = true; entame = true; jouer();
    }
    etiquette(); marquer();
  }
  function monter(continuer) {
    b = document.getElementById("ecouter"); msg = document.getElementById("ecouter-msg");
    if (!b) { actif = false; return; }
    elts = [].slice.call(document.querySelectorAll("[data-lire],[data-ayat]")); i = 0; m = 0; morceaux = []; parle = false; echecs = 0;
    b.addEventListener("click", clic); b.hidden = false; etiquette();
    if (continuer && actif) jouer();
  }
  monter(false);
})();
