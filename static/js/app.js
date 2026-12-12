/* Studia - small progressive enhancements. The site works without this file. */
(function () {
  "use strict";

  function dismissToast(toast) {
    toast.classList.add("is-leaving");
    window.setTimeout(function () { toast.remove(); }, 220);
  }

  document.querySelectorAll(".toast").forEach(function (toast) {
    var close = toast.querySelector(".toast-close");
    if (close) {
      close.addEventListener("click", function () { dismissToast(toast); });
    }
    window.setTimeout(function () { dismissToast(toast); }, 6500);
  });

  var navToggle = document.querySelector("[data-nav-toggle]");
  var nav = document.getElementById("primary-nav");
  if (navToggle && nav) {
    navToggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  var typeInputs = Array.prototype.slice.call(document.querySelectorAll("[data-type-toggle]"));
  var panels = Array.prototype.slice.call(document.querySelectorAll("[data-panel]"));
  function syncType() {
    var selected = "text_note";
    typeInputs.forEach(function (input) { if (input.checked) { selected = input.value; } });
    panels.forEach(function (panel) {
      panel.classList.toggle("is-hidden", panel.getAttribute("data-panel") !== selected);
    });
    typeInputs.forEach(function (input) {
      var label = input.closest(".type-option");
      if (label) { label.classList.toggle("is-selected", input.checked); }
    });
  }
  if (typeInputs.length) {
    typeInputs.forEach(function (input) { input.addEventListener("change", syncType); });
    syncType();
  }

  document.querySelectorAll("[data-counter-for]").forEach(function (field) {
    var key = field.getAttribute("data-counter-for");
    var out = document.querySelector('[data-count="' + key + '"]');
    if (!out) { return; }
    var box = out.parentElement;
    var max = parseInt(field.getAttribute("maxlength") || "0", 10);
    function update() {
      out.textContent = field.value.length;
      if (box && max) { box.classList.toggle("is-over", field.value.length > max); }
    }
    field.addEventListener("input", update);
    update();
  });

  document.querySelectorAll("[data-open-dialog]").forEach(function (button) {
    button.addEventListener("click", function () {
      var dialog = document.getElementById(button.getAttribute("data-open-dialog"));
      if (!dialog) { return; }
      if (typeof dialog.showModal === "function") { dialog.showModal(); }
      else { dialog.setAttribute("open", ""); }
      var first = dialog.querySelector("textarea, input:not([type=hidden]), button");
      if (first) { first.focus(); }
    });
  });

  document.querySelectorAll("[data-close-dialog]").forEach(function (button) {
    button.addEventListener("click", function () {
      var dialog = button.closest("dialog");
      if (dialog) { dialog.close(); }
    });
  });

  document.querySelectorAll("[data-fill-email]").forEach(function (button) {
    button.addEventListener("click", function () {
      var email = document.getElementById("email");
      var password = document.getElementById("password");
      if (email) { email.value = button.getAttribute("data-fill-email"); }
      if (password) { password.value = button.getAttribute("data-fill-password"); }
      if (password) { password.focus(); }
    });
  });
})();
