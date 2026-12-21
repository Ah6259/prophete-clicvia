// Bouton « شارك » : partage du téléphone, sinon copie du lien (comme les autres sites clicvia).
(function () {
  var b = document.querySelector(".partager:not(.theme-btn)");
  if (!b) return;
  b.addEventListener("click", function () {
    var d = { title: document.title, url: location.href.split("#")[0] };
    if (navigator.share) { navigator.share(d).catch(function () {}); return; }
    if (navigator.clipboard) navigator.clipboard.writeText(d.url).then(function () { b.title = { en: "Link copied", fr: "Lien copié" }[document.documentElement.lang] || "نُسخ الرابط"; b.classList.add("copie"); });
  });
})();
// Bouton « ↑ الأعلى » (Ahmed 21/12/2026 : revenir vite en haut quand on est au milieu des scènes) : visible après avoir descendu.
(function () {
  var b = document.createElement("button");
  var h = { en: "Back to top", fr: "Revenir en haut" }[document.documentElement.lang] || "العودة إلى أعلى الصفحة";
  b.type = "button"; b.className = "vers-haut"; b.hidden = true; b.textContent = "↑"; b.setAttribute("aria-label", h); b.title = h; b.setAttribute("data-goatcounter-click", "bouton/haut");
  document.body.appendChild(b);
  var calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
  b.addEventListener("click", function () { window.scrollTo({ top: 0, behavior: calme ? "auto" : "smooth" }); });
  var vu = false;
  window.addEventListener("scroll", function () {
    var v = window.scrollY > 700; if (v !== vu) { vu = v; b.hidden = !v; }
  }, { passive: true });
})();
