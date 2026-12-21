// Bouton « شارك » : partage du téléphone, sinon copie du lien (comme les autres sites clicvia).
(function () {
  var b = document.querySelector(".partager:not(.theme-btn)");
  if (!b) return;
  b.addEventListener("click", function () {
    var d = { title: document.title, url: location.href.split("#")[0] };
    if (navigator.share) { navigator.share(d).catch(function () {}); return; }
    if (navigator.clipboard) navigator.clipboard.writeText(d.url).then(function () { b.title = "نُسخ الرابط"; b.classList.add("copie"); });
  });
})();
