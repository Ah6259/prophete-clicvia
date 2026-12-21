/* Bouton mode sombre / clair (commun Clicvia). Sans cookie : choix gardé dans localStorage.
   Fonctionne avec n'importe quelle feuille de style : il réécrit les règles @media (prefers-color-scheme: …)
   au lieu de dupliquer les couleurs. Bouton attendu : <button class="theme-btn">. */
(function () {
  var K = "clicvia-theme", ORIG = [], OUI = "(min-width:0px)", NON = "(min-width:99999em)";
  var RE = /\(\s*prefers-color-scheme\s*:\s*(dark|light)\s*\)/g;
  function collecter(regles) {
    for (var i = 0; i < regles.length; i++) {
      var r = regles[i];
      if (r.media && r.media.mediaText && r.media.mediaText.indexOf("prefers-color-scheme") >= 0) ORIG.push([r, r.media.mediaText]);
      if (r.cssRules) collecter(r.cssRules);
    }
  }
  function lister() {
    if (ORIG.length) return;
    for (var i = 0; i < document.styleSheets.length; i++) {
      try { collecter(document.styleSheets[i].cssRules); } catch (e) { /* feuille d'un autre domaine */ }
    }
  }
  // 21/12/2026 (Ahmed) : un site peut choisir son mode quand le visiteur n'a rien choisi : <html data-theme-defaut="dark"> (prophete)
  var DEFAUT = document.documentElement.getAttribute("data-theme-defaut");
  function lire() { try { return localStorage.getItem(K) || DEFAUT; } catch (e) { return DEFAUT; } }
  function appliquer(m) {
    lister();
    ORIG.forEach(function (x) {
      x[0].media.mediaText = m ? x[1].replace(RE, function (_, s) { return s === m ? OUI : NON; }) : x[1];
    });
    document.documentElement.style.colorScheme = m || "";
    document.documentElement.setAttribute("data-theme", m || "auto");
  }
  function actuel() { return lire() || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"); }
  function etiquette(b) {
    var sombre = actuel() === "dark";
    b.setAttribute("aria-pressed", sombre ? "true" : "false");
    var T = { en: ["Light mode", "Dark mode"], fr: ["Mode clair", "Mode sombre"] }[document.documentElement.lang] || ["الوضع الفاتح", "الوضع الداكن"];
    b.setAttribute("aria-label", sombre ? T[0] : T[1]);
    b.title = b.getAttribute("aria-label");
  }
  var m = lire(); if (m) appliquer(m);
  function brancher() {
    var b = document.querySelector(".theme-btn"); if (!b) return;
    b.hidden = false; etiquette(b);
    b.addEventListener("click", function () {
      var n = actuel() === "dark" ? "light" : "dark";
      try { localStorage.setItem(K, n); } catch (e) {}
      appliquer(n); etiquette(b);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", brancher); else brancher();
})();
