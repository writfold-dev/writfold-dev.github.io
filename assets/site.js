(function () {
  // 1. Theme switcher: Auto -> Light -> Dark
  var wrap = document.querySelector(".theme-switch");
  var btn = document.getElementById("theme-toggle");
  var modes = ["auto", "light", "dark"];
  var labels = { auto: "Auto", light: "Light", dark: "Dark" };
  var metas = document.querySelectorAll('meta[name="theme-color"]');

  function currentTheme() {
    var attr = document.documentElement.getAttribute("data-theme");
    return attr === "light" || attr === "dark" ? attr : "auto";
  }

  function applyTheme(mode) {
    if (mode === "light" || mode === "dark") {
      document.documentElement.setAttribute("data-theme", mode);
      try { localStorage.setItem("writfold-theme", mode); } catch (_) {}
    } else {
      document.documentElement.removeAttribute("data-theme");
      try { localStorage.removeItem("writfold-theme"); } catch (_) {}
    }
    metas.forEach(function (meta) {
      if (mode === "light") meta.content = "#F7F4ED";
      else if (mode === "dark") meta.content = "#171614";
      else meta.content = meta.media && meta.media.indexOf("light") !== -1 ? "#F7F4ED" : "#171614";
    });
    if (btn) {
      btn.textContent = "Theme: " + labels[mode];
      btn.setAttribute("aria-label", "Color theme: " + labels[mode] + ". Click to switch.");
    }
  }

  if (wrap && btn) {
    wrap.hidden = false;
    applyTheme(currentTheme());
    btn.addEventListener("click", function () {
      var next = modes[(modes.indexOf(currentTheme()) + 1) % modes.length];
      applyTheme(next);
    });
  }

  // 2. Interactive end-to-end flow tour
  document.querySelectorAll("[data-tour]").forEach(function (root) {
    var tabs = Array.prototype.slice.call(root.querySelectorAll("[data-step-tab]"));
    var panels = Array.prototype.slice.call(root.querySelectorAll("[data-step-panel]"));
    var prevBtn = root.querySelector("[data-tour-prev]");
    var nextBtn = root.querySelector("[data-tour-next]");
    var counter = root.querySelector("[data-tour-counter]");
    var controls = root.querySelector(".tour-controls");
    if (!tabs.length || tabs.length !== panels.length) return;

    var active = 0;

    function show(idx, focusTab) {
      active = Math.max(0, Math.min(panels.length - 1, idx));
      tabs.forEach(function (tab, i) {
        var on = i === active;
        tab.setAttribute("aria-selected", on ? "true" : "false");
        tab.setAttribute("tabindex", on ? "0" : "-1");
        tab.classList.toggle("is-active", on);
      });
      panels.forEach(function (panel, i) {
        var on = i === active;
        panel.hidden = !on;
        panel.classList.toggle("is-active", on);
      });
      if (prevBtn) prevBtn.disabled = active === 0;
      if (nextBtn) nextBtn.disabled = active === panels.length - 1;
      if (counter) counter.textContent = "Step " + (active + 1) + " of " + panels.length;
      if (focusTab && tabs[active]) tabs[active].focus();
    }

    root.setAttribute("data-tour-ready", "true");
    if (controls) controls.hidden = false;

    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () { show(i, false); });
      tab.addEventListener("keydown", function (e) {
        if (e.key === "ArrowRight") { e.preventDefault(); show((i + 1) % tabs.length, true); }
        else if (e.key === "ArrowLeft") { e.preventDefault(); show((i - 1 + tabs.length) % tabs.length, true); }
        else if (e.key === "Home") { e.preventDefault(); show(0, true); }
        else if (e.key === "End") { e.preventDefault(); show(tabs.length - 1, true); }
      });
    });

    if (prevBtn) prevBtn.addEventListener("click", function () { show(active - 1, false); });
    if (nextBtn) nextBtn.addEventListener("click", function () { show(active + 1, false); });
    show(0, false);
  });

  // 3. Haft design plate palette switcher (Obsidian Graphite / Cotton Paper)
  document.querySelectorAll("[data-plate-root]").forEach(function (root) {
    var btns = Array.prototype.slice.call(root.querySelectorAll("[data-plate-theme]"));
    var surface = root.querySelector(".plate");
    if (!btns.length || !surface) return;
    btns.forEach(function (b) {
      b.hidden = false;
      b.addEventListener("click", function () {
        var mode = b.getAttribute("data-plate-theme");
        surface.setAttribute("data-palette", mode);
        btns.forEach(function (other) {
          other.setAttribute("aria-pressed", other === b ? "true" : "false");
        });
      });
    });
  });

  // 4. Copy buttons on code blocks
  var live = document.createElement("p");
  live.className = "sr-only";
  live.setAttribute("role", "status");
  document.body.appendChild(live);

  document.querySelectorAll(".code-card").forEach(function (card) {
    var copyBtn = card.querySelector(".code-copy");
    if (!copyBtn || !navigator.clipboard) return;
    copyBtn.hidden = false;
    copyBtn.addEventListener("click", function () {
      var raw = copyBtn.getAttribute("data-copy");
      var text = raw !== null ? raw : (card.querySelector("pre code") ? card.querySelector("pre code").textContent : "");
      navigator.clipboard.writeText(text).then(function () {
        copyBtn.textContent = "Copied";
        copyBtn.classList.add("is-copied");
        live.textContent = "Copied to clipboard";
        setTimeout(function () {
          copyBtn.textContent = "Copy";
          copyBtn.classList.remove("is-copied");
          live.textContent = "";
        }, 1600);
      }).catch(function () {});
    });
  });
})();
