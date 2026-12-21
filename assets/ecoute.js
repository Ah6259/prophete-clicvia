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
    if (!S || !voix) { if (msg) msg.hidden = false; return suivant(); }
    if (!morceaux.length) morceaux = couper(e.dataset.lire);
    if (m >= morceaux.length) return suivant();
    var u = new SpeechSynthesisUtterance(morceaux[m++]);
    u.lang = voix.lang; u.voice = voix; u.rate = 0.85; u.pitch = 1;
    u.onend = function () { setTimeout(jouer, 250); }; u.onerror = function () { setTimeout(jouer, 250); };
    S.speak(u);
  }
  b.addEventListener("click", function () {
    if (actif) { actif = false; if (S) S.cancel(); audio.pause(); if (m) m--; }
    else { actif = true; jouer(); }
    etiquette(); marquer();
  });
  b.hidden = false; etiquette();
})();
