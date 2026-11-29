// Theme toggle and a lightly hidden email address. Nothing else, no tracking.
(function () {
  var root = document.documentElement;

  // Season for the courtyard trees (northern hemisphere: Dec-Feb is winter).
  // ?season=spring previews another one.
  var seasons = ["winter", "spring", "summer", "autumn"];
  var asked = (location.search.match(/[?&]season=(\w+)/) || [])[1];
  root.setAttribute("data-season", seasons.indexOf(asked) >= 0 ? asked : seasons[Math.floor((new Date().getMonth() + 1) % 12 / 3)]);

  try {
    var saved = localStorage.getItem("theme");
    if (saved) root.setAttribute("data-theme", saved);
  } catch (e) {}

  document.addEventListener("DOMContentLoaded", function () {
    var btn = document.querySelector(".theme-toggle");
    if (btn) {
      btn.addEventListener("click", function () {
        var dark = root.getAttribute("data-theme") === "dark" ||
          (!root.getAttribute("data-theme") && matchMedia("(prefers-color-scheme: dark)").matches);
        var next = dark ? "light" : "dark";
        root.setAttribute("data-theme", next);
        try { localStorage.setItem("theme", next); } catch (e) {}
      });
    }

    // <a data-mail="user|domain">: assembled here so scrapers see less
    document.querySelectorAll("a[data-mail]").forEach(function (a) {
      var p = a.getAttribute("data-mail").split("|");
      var addr = p[0] + "@" + p[1];
      a.href = "mailto:" + addr;
      if (!a.textContent.trim() || a.textContent.indexOf("JavaScript") >= 0) a.textContent = addr;  // replace the no-JS placeholder
    });
  });
})();
