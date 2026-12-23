// Favoris, reprise de la dernière scène lue et recherche des scènes (demande d'Ahmed, 21/12/2026 :
// « pourquoi je ne trouve pas la sauvegarde des scènes favorites, la dernière scène lue, et un moyen facile de rechercher »).
// Tout reste sur l'appareil (localStorage, aucun cookie, rien d'envoyé) ; mêmes favoris dans les 3 langues (identifiant de scène).
(function () {
  var L = document.documentElement.lang || "ar";
  var T = {
    ar: { fav: "أضف إلى المفضّلة", favOui: "في المفضّلة (اضغط للحذف)", reprendre: "تابع من حيث توقفت", mesFav: "مشاهدي المفضّلة",
          chercher: "ابحث عن مشهد: مكان، شخص، كلمة…", rien: "لا يوجد مشهد بهذه الكلمة.", effacer: "مسح" },
    en: { fav: "Add to favourites", favOui: "In your favourites (tap to remove)", reprendre: "Continue where you stopped", mesFav: "My favourite scenes",
          chercher: "Search a scene: place, person, word…", rien: "No scene with this word.", effacer: "Clear" },
    fr: { fav: "Ajouter aux favoris", favOui: "Dans tes favoris (touche pour retirer)", reprendre: "Reprendre où tu t’es arrêté", mesFav: "Mes scènes favorites",
          chercher: "Chercher une scène : lieu, personne, mot…", rien: "Aucune scène avec ce mot.", effacer: "Effacer" }
  }[L] || {};
  function lire(k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } }
  function ecrire(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function idDe(href) { var m = /\/(?:mashhad|scene)\/([^/]+)\/?$/.exec(href || ""); return m ? m[1] : null; }
  var ETOILE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.8l-5.2 2.8 1-5.8-4.3-4.1 5.9-.9z"/></svg>';

  // ---------- page d'une scène : on retient la scène, bouton étoile sous le titre (23/12/2026 : bouton « écouter » retiré) ----------
  function scene() {
    var id = idDe(location.pathname), place = document.querySelector("p.outils-scene");
    if (!id || !place) return;
    ecrire("prophete-derniere", { id: id, t: Date.now() });
    if (place.querySelector(".fav-btn")) return;
    var b = document.createElement("button");
    b.type = "button"; b.className = "fav-btn"; b.innerHTML = ETOILE; b.setAttribute("data-goatcounter-click", "bouton/favori");
    function etat() {
      var oui = lire("prophete-favoris", []).indexOf(id) >= 0;
      b.setAttribute("aria-pressed", oui); b.setAttribute("aria-label", oui ? T.favOui : T.fav); b.title = oui ? T.favOui : T.fav;
    }
    b.addEventListener("click", function () {
      var f = lire("prophete-favoris", []), k = f.indexOf(id);
      if (k >= 0) f.splice(k, 1); else f.unshift(id);
      ecrire("prophete-favoris", f); etat();
    });
    etat(); place.appendChild(b);
  }

  // ---------- accueil : reprise, favoris, recherche ----------
  function accueil() {
    var cartes = [].slice.call(document.querySelectorAll("a.ds-carte.scene"));
    if (!cartes.length) return;
    var parId = {};
    cartes.forEach(function (a) { parId[idDe(a.getAttribute("href"))] = a; });
    var liste = cartes[0].closest("section");
    var tete = liste.querySelector(".a-savoir") || liste.firstChild;

    // 1. reprendre la dernière scène lue (bouton dans le haut de page, sous la phrase)
    var d = lire("prophete-derniere", null), carte = d && parId[d.id];
    var portes = document.querySelector(".haut .choix-titre");
    if (carte && portes) {
      var r = document.createElement("a");
      r.className = "ds-btn reprendre"; r.href = carte.getAttribute("href"); r.setAttribute("data-goatcounter-click", "lien-site/reprendre");
      r.textContent = T.reprendre + (L === "fr" ? " : " : ": ") + carte.querySelector("strong").textContent + (L === "ar" ? " ←" : " →");
      portes.parentNode.insertBefore(r, portes);
    }

    // 2. mes favoris (copie des cartes, dans l'ordre où on les a ajoutés)
    var favs = lire("prophete-favoris", []).filter(function (id) { return parId[id]; });
    if (favs.length) {
      var s = document.createElement("div"); s.className = "mes-favoris";
      s.innerHTML = "<h2>" + T.mesFav + "</h2>";
      var ol = document.createElement("ol"); ol.className = "scenes";
      favs.forEach(function (id) { var li = document.createElement("li"); li.appendChild(parId[id].cloneNode(true)); ol.appendChild(li); });
      s.appendChild(ol); liste.insertBefore(s, tete.nextSibling);
    }

    // 3. recherche : filtre les cartes pendant qu'on tape (sans voyelles, أ إ آ = ا, ة = ه, ى = ي ; é = e)
    function norm(t) {
      return (t || "").toLowerCase().normalize("NFD").replace(/[̀-ًͯ-ْٰـ]/g, "")
        .replace(/[أإآٱ]/g, "ا").replace(/ة/g, "ه").replace(/ى/g, "ي").replace(/[’'`ʿ]/g, "");
    }
    var boite = document.createElement("div"); boite.className = "recherche"; boite.setAttribute("role", "search");
    boite.innerHTML = '<input type="search" enterkeyhint="search" autocomplete="off" aria-label="' + T.chercher + '" placeholder="' + T.chercher + '">' +
      '<p class="rien" role="status" hidden>' + T.rien + "</p>";
    var champ = boite.querySelector("input"), rien = boite.querySelector(".rien");
    liste.insertBefore(boite, (liste.querySelector(".mes-favoris") || tete).nextSibling);
    var items = [].slice.call(liste.querySelectorAll(".scenes > li")).filter(function (li) { return !li.closest(".mes-favoris"); });
    var textes = items.map(function (li) { return norm(li.textContent); });
    var compte = false;
    champ.addEventListener("input", function () {
      var mots = norm(champ.value).split(/\s+/).filter(Boolean), n = 0;
      items.forEach(function (li, k) {
        var ok = mots.every(function (m) { return textes[k].indexOf(m) >= 0; });
        li.hidden = !ok; if (ok) n++;
      });
      // titres de thème ou de chapitre sans scène visible : cachés ; grands titres cachés pendant une recherche
      [].slice.call(liste.querySelectorAll("h3.chap-titre")).forEach(function (h) {
        var ol = h.nextElementSibling; h.hidden = !!mots.length && !(ol && ol.querySelector("li:not([hidden])"));
        if (ol) ol.hidden = h.hidden;
      });
      [].slice.call(liste.querySelectorAll("h2#yawm, h2#kubra, .ajout")).forEach(function (h) { h.hidden = !!mots.length; });
      var fav = liste.querySelector(".mes-favoris"); if (fav) fav.hidden = !!mots.length;
      rien.hidden = !mots.length || n > 0;
      if (!compte && mots.length) { compte = true; try { window.goatcounter && window.goatcounter.count({ path: "bouton/recherche", event: true }); } catch (e) {} }
    });
  }

  scene(); accueil();
  // l'écoute continue charge la scène suivante DANS la page : on la retient aussi
  var main = document.getElementById("contenu");
  if (main && main.parentNode) new MutationObserver(function () { scene(); }).observe(main.parentNode, { childList: true });
})();
