/* Menu recolhível — Bom Dia, Dev */
(function () {
  "use strict";

  var botao = document.getElementById("menu-toggle");
  var sidebar = document.getElementById("sidebar");
  var overlay = document.getElementById("sidebar-overlay");

  if (!botao || !sidebar || !overlay) return;

  function abrir() {
    sidebar.classList.add("sidebar--aberta");
    overlay.classList.add("sidebar-overlay--visivel");
    botao.setAttribute("aria-expanded", "true");
    sidebar.querySelector("a")?.focus();
  }

  function fechar() {
    sidebar.classList.remove("sidebar--aberta");
    overlay.classList.remove("sidebar-overlay--visivel");
    botao.setAttribute("aria-expanded", "false");
    botao.focus();
  }

  botao.addEventListener("click", function () {
    var aberto = sidebar.classList.contains("sidebar--aberta");
    if (aberto) {
      fechar();
    } else {
      abrir();
    }
  });

  overlay.addEventListener("click", fechar);

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && sidebar.classList.contains("sidebar--aberta")) {
      fechar();
    }
  });
})();
