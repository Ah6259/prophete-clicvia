// Lecture à voix haute d'une scène (enfants qui ne savent pas lire, adultes qui écoutent) — demande d'Ahmed, 21/12/2026.
// Récit, paroles et leçon : voix arabe de l'appareil (speechSynthesis), lente et calme. Versets du Coran : JAMAIS une voix de
// synthèse, toujours la récitation de Mishary Alafasy (everyayah.com, data-ayat="SSSAAA ..."). L'élément lu est surligné.
(function () {
  var b = document.getElementById("ecouter");
  if (!b) return;
  var S = window.speechSynthesis, elts = [].slice.call(document.querySelectorAll("[data-lire],[data-ayat]"));
  var audio = new Audio(), i = 0, morceaux = [], m = 0, actif = false, voix = null, calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var msg = document.getElementById("ecouter-msg");
  function choisir() {
    var v = S ? S.getVoices() : [];
    voix = v.filter(function (x) { return /^ar/i.test(x.lang) && /natural|online|neural|google/i.test(x.name); })[0] ||
           v.filter(function (x) { return /^ar/i.test(x.lang); })[0] || null;
  }
  if (S) { choisir(); S.onvoiceschanged = choisir; }
  // Pas de voix arabe sur l'appareil (demande d'Ahmed, 21/12/2026) : on explique comment l'installer, selon l'appareil
  var ua = navigator.userAgent, aideVue = false;
  function aide() {
    var t;
    if (/Android/i.test(ua)) t = "على أندرويد: الإعدادات ← النظام (أو الإدارة العامة) ← تحويل النص إلى كلام ← محرّك Google ← تثبيت بيانات الصوت ← العربية." +
      ' <a href="intent:#Intent;action=com.android.settings.TTS_SETTINGS;end">افتح إعدادات الصوت</a>';
    else if (/iPhone|iPad|iPod/i.test(ua)) t = "على آيفون أو آيباد: الإعدادات ← تسهيلات الاستخدام ← المحتوى المنطوق ← الأصوات ← العربية ← نزّل صوتًا.";
    else if (/Windows/i.test(ua)) t = "على ويندوز: الإعدادات ← الوقت واللغة ← الكلام ← إضافة أصوات ← العربية." +
      ' <a href="ms-settings:speech">افتح إعدادات الكلام</a>. أو افتح هذا الموقع في متصفح Microsoft Edge: فيه أصوات عربية جاهزة.';
    else if (/Mac/i.test(ua)) t = "على ماك: إعدادات النظام ← تسهيلات الاستخدام ← المحتوى المنطوق ← صوت النظام ← إدارة الأصوات ← العربية.";
    else t = "ثبّت صوتًا عربيًا من إعدادات «تحويل النص إلى كلام» في جهازك.";
    msg.innerHTML = "<strong>لا يوجد صوت عربي على هذا الجهاز.</strong> " + t +
      "<br>بعد التثبيت، أعد تحميل الصفحة. أو اضغط «استمع» مرة أخرى لتسمع تلاوة الآيات فقط.";
    msg.hidden = false; aideVue = true;
  }
  function etiquette() { b.textContent = actif ? "⏸ إيقاف مؤقت" : (i || m ? "▶ تابع الاستماع" : "▶ استمع إلى المشهد"); b.setAttribute("aria-pressed", actif); }
  function marquer() {
    elts.forEach(function (e, k) { e.classList.toggle("lu", k === i && actif); });
    if (actif && elts[i]) elts[i].scrollIntoView({ block: "center", behavior: calme ? "auto" : "smooth" });
  }
  function couper(t) {   // phrases courtes : certains navigateurs coupent une lecture de plus de ~15 s
    return t.split(/(?<=[.؟!:،])\s+/).reduce(function (a, p) {
      if (a.length && (a[a.length - 1] + " " + p).length < 180) a[a.length - 1] += " " + p; else a.push(p); return a;
    }, []);
  }
  function suivant() { i++; m = 0; morceaux = []; jouer(); }
  function jouer() {
    if (!actif) return;
    if (i >= elts.length) { actif = false; i = 0; etiquette(); marquer(); return; }
    var e = elts[i]; marquer();
    if (e.dataset.ayat) {   // versets : récitation, un fichier par verset
      if (!morceaux.length) morceaux = e.dataset.ayat.split(" ");
      if (m >= morceaux.length) return suivant();
      audio.src = "https://everyayah.com/data/Alafasy_128kbps/" + morceaux[m++] + ".mp3";
      audio.onended = jouer; audio.onerror = jouer; audio.play().catch(function () { suivant(); });
      return;
    }
    if (!S || !voix) return suivant();   // sans voix arabe : seulement les versets (après l'aide, voir le clic)
    if (!morceaux.length) morceaux = couper(e.dataset.lire);
    if (m >= morceaux.length) return suivant();
    var u = new SpeechSynthesisUtterance(morceaux[m++]);
    u.lang = voix.lang; u.voice = voix; u.rate = 0.85; u.pitch = 1;
    u.onend = function () { setTimeout(jouer, 250); }; u.onerror = function () { setTimeout(jouer, 250); };
    S.speak(u);
  }
  b.addEventListener("click", function () {
    if (actif) { actif = false; if (S) S.cancel(); audio.pause(); if (m) m--; }
    else {
      if (S) choisir();
      if ((!S || !voix) && !aideVue) { aide(); return; }   // 1er clic sans voix arabe : l'aide, rien ne démarre
      actif = true; jouer();
    }
    etiquette(); marquer();
  });
  b.hidden = false; etiquette();
})();
