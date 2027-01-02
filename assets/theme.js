(function () {
  try {
    var saved = localStorage.getItem("writfold-theme");
    if (saved === "paper-dark") saved = "dark";
    if (saved === "light" || saved === "dark") {
      document.documentElement.setAttribute("data-theme", saved);
    }
  } catch (_) {}
})();
