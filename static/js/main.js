// Menu burger (téléphone et tablette)
var burger = document.getElementById("burger");
var menu = document.getElementById("menu");

if (burger && menu) {
  burger.addEventListener("click", function () {
    var ouvert = menu.classList.toggle("ouvert");
    burger.setAttribute("aria-expanded", ouvert ? "true" : "false");
  });
}

// Filtre des projets
var boutons = document.querySelectorAll(".filtre");
var projets = document.querySelectorAll(".projet");

for (var i = 0; i < boutons.length; i++) {
  boutons[i].addEventListener("click", function () {
    var choix = this.getAttribute("data-filtre");

    for (var j = 0; j < boutons.length; j++) {
      boutons[j].classList.remove("actif");
    }
    this.classList.add("actif");

    for (var k = 0; k < projets.length; k++) {
      var categorie = projets[k].getAttribute("data-category");
      projets[k].hidden = !(choix === "all" || choix === categorie);
    }
  });
}

// Contact : on descend sur le message de confirmation ou d'erreur
var message = document.querySelector(".formulaire .message");
if (message) {
  message.scrollIntoView({ block: "center" });
}

// Galerie d'un projet
var fenetre = document.getElementById("lightbox");

if (fenetre) {
  var miniatures = document.querySelectorAll(".miniature");
  var grandeImage = document.getElementById("lightbox-img");
  var legende = document.getElementById("lightbox-caption");
  var numero = 0;

  function afficher(n) {
    numero = (n + miniatures.length) % miniatures.length;
    var m = miniatures[numero];
    grandeImage.src = m.getAttribute("data-full");
    grandeImage.alt = m.getAttribute("data-alt");
    legende.textContent = m.getAttribute("data-caption") || m.getAttribute("data-alt");
  }

  for (var n = 0; n < miniatures.length; n++) {
    miniatures[n].addEventListener("click", function () {
      afficher(Array.prototype.indexOf.call(miniatures, this));
      fenetre.showModal();
    });
  }

  fenetre.addEventListener("click", function (e) {
    var action = e.target.getAttribute("data-lb");
    if (action === "prev") { afficher(numero - 1); }
    if (action === "next") { afficher(numero + 1); }
    if (action === "close" || e.target === fenetre) { fenetre.close(); }
  });
}
