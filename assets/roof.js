// The roof: each visit pegs a random handful of poems and photographs on the lines.
// Items come from window.ROOF, written by build.py (poems from src/poems, photos from src/photos.csv).
// The sky above Fes right now: the sun, the moon in its phase, and the bright stars at night.
// The view faces south (east on the left, west on the right); positions are low-precision but real.
(function () {
  var NS = "http://www.w3.org/2000/svg";
  var sky = document.getElementById("sky"), sun = document.getElementById("sun");
  var moon = document.getElementById("moon"), starsG = document.getElementById("stars");
  if (!sky || !sun) return;
  var rad = Math.PI / 180, lat = 34.06 * rad, lon = -4.98;
  // bright stars: name, RA (hours), Dec (degrees), magnitude
  var STARS = [
    ["Sirius · الشعرى اليمانية", 6.752, -16.72, -1.46], ["Canopus · سهيل", 6.399, -52.70, -0.74],
    ["Arcturus · السماك الرامح", 14.261, 19.18, -0.05], ["Vega · النسر الواقع", 18.616, 38.78, 0.03],
    ["Capella · العيوق", 5.278, 46.00, 0.08], ["Rigel · رجل الجبار", 5.242, -8.20, 0.13],
    ["Procyon · الشعرى الشامية", 7.655, 5.22, 0.34], ["Betelgeuse · يد الجوزاء", 5.919, 7.41, 0.5],
    ["Altair · النسر الطائر", 19.846, 8.87, 0.77], ["Aldebaran · الدبران", 4.599, 16.51, 0.85],
    ["Spica · السماك الأعزل", 13.420, -11.16, 0.98], ["Antares · قلب العقرب", 16.490, -26.43, 1.06],
    ["Pollux", 7.755, 28.03, 1.14], ["Fomalhaut · فم الحوت", 22.961, -29.62, 1.16],
    ["Deneb · ذنب الدجاجة", 20.690, 45.28, 1.25], ["Regulus · قلب الأسد", 10.140, 11.97, 1.35],
    ["Adhara · العذارى", 6.977, -28.97, 1.5], ["Castor", 7.577, 31.89, 1.58],
    ["Shaula · الشولة", 17.560, -37.10, 1.62], ["Bellatrix", 5.419, 6.35, 1.64],
    ["Elnath · الناطح", 5.438, 28.61, 1.65], ["Alnilam · النظام", 5.604, -1.20, 1.69],
    ["Alnitak · النطاق", 5.679, -1.94, 1.77], ["Mintaka · المنطقة", 5.533, -0.30, 2.23],
    ["Saiph · سيف الجبار", 5.796, -9.67, 2.06], ["Alnair · النير", 22.137, -46.96, 1.74],
    ["Dubhe · الدب", 11.062, 61.75, 1.79], ["Alkaid · القائد", 13.792, 49.31, 1.86],
    ["Mirfak · المرفق", 3.405, 49.86, 1.79], ["Wezen · الوزن", 7.140, -26.39, 1.83],
    ["Kaus Australis · القوس", 18.403, -34.38, 1.85], ["Sargas", 17.622, -43.00, 1.86],
    ["Alhena · الهنعة", 6.629, 16.40, 1.93], ["Alphard · الفرد", 9.460, -8.66, 1.98],
    ["Hamal · الحمل", 2.120, 23.46, 2.0], ["Diphda · الضفدع", 0.727, -17.99, 2.04],
    ["Nunki", 18.921, -26.30, 2.05], ["Alpheratz · سرة الفرس", 0.140, 29.09, 2.06],
    ["Rasalhague · رأس الحواء", 17.582, 12.56, 2.07], ["Algol · رأس الغول", 3.136, 40.96, 2.1],
    ["Denebola · ذنب الأسد", 11.818, 14.57, 2.13], ["Dschubba", 16.006, -22.62, 2.29],
    ["Scheat · الساعد", 23.063, 28.08, 2.42], ["Markab · مركب", 23.079, 15.21, 2.49],
    ["Menkar · المنخر", 3.038, 4.09, 2.54], ["Algenib · الجنب", 0.221, 15.18, 2.83],
    ["Pleiades · الثريا", 3.791, 24.11, 2.87]
  ];

  function el(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  // equatorial (radians) to the picture: altitude in degrees and x, y in scene units
  function toView(ra, dec, lst) {
    var H = lst - ra;
    var alt = Math.asin(Math.sin(lat) * Math.sin(dec) + Math.cos(lat) * Math.cos(dec) * Math.cos(H)) / rad;
    var az = (Math.atan2(-Math.sin(H), Math.tan(dec) * Math.cos(lat) - Math.sin(lat) * Math.cos(H)) / rad + 360) % 360;
    return { alt: alt, x: 300 + (az - 180) * 2.5, y: 150 - alt * 1.8 };  // 60° to 300° spans the view
  }
  function eclToEq(l, b, e) {
    return { ra: Math.atan2(Math.sin(l) * Math.cos(e) - Math.tan(b) * Math.sin(e), Math.cos(l)),
             dec: Math.asin(Math.sin(b) * Math.cos(e) + Math.cos(b) * Math.sin(e) * Math.sin(l)) };
  }

  var starEls = [];
  if (starsG) STARS.forEach(function (s) {
    var c = el("circle", { r: Math.max(0.7, 2 - 0.45 * s[3]).toFixed(1), "class": "star" }, starsG);
    el("title", {}, c).textContent = s[0];
    starEls.push(c);
  });

  // ?time=2026-10-20T22:00Z previews another moment
  var fixed = Date.parse((location.search.match(/[?&]time=([^&]+)/) || [])[1] || "");
  function place() {
    var d = (isNaN(fixed) ? Date.now() : fixed) / 86400000 - 10957.5;  // days since J2000
    var e = (23.439 - 0.00000036 * d) * rad;
    var lst = (280.46061837 + 360.98564736629 * d + lon) * rad;
    // sun
    var g = (357.529 + 0.98560028 * d) * rad;
    var sl = (280.459 + 0.98564736 * d + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * rad;
    var sp = eclToEq(sl, 0, e), S = toView(sp.ra, sp.dec, lst);
    sun.setAttribute("cx", S.x.toFixed(1));
    sun.setAttribute("cy", Math.max(26, S.y).toFixed(1));
    sun.style.display = S.alt < -2 ? "none" : "";
    sky.classList.toggle("dusk", S.alt < 8 && S.alt >= -6);
    sky.classList.toggle("night", S.alt < -6);
    // stars come out as the sky darkens
    if (starsG) {
      starsG.style.opacity = S.alt > -6 ? 0 : Math.min(1, (-6 - S.alt) / 6).toFixed(2);
      STARS.forEach(function (s, i) {
        var v = toView(s[1] * 15 * rad, s[2] * rad, lst), c = starEls[i];
        var show = v.alt > 0 && v.y > 4 && v.x > 0 && v.x < 600;
        c.style.display = show ? "" : "none";
        if (show) { c.setAttribute("cx", v.x.toFixed(1)); c.setAttribute("cy", v.y.toFixed(1)); }
      });
    }
    // moon: position and phase (lit on the right while waxing, as seen from the north)
    if (moon) {
      var ml = (218.316 + 13.176396 * d) * rad, mm = (134.963 + 13.064993 * d) * rad, mf = (93.272 + 13.229350 * d) * rad;
      ml += 6.289 * Math.sin(mm) * rad;
      var mp = eclToEq(ml, 5.128 * Math.sin(mf) * rad, e), M = toView(mp.ra, mp.dec, lst);
      var elong = ((ml - sl) / rad % 360 + 360) % 360, k = (1 - Math.cos(elong * rad)) / 2, r = 11;
      moon.style.display = M.alt < -2 || k < 0.02 ? "none" : "";
      moon.setAttribute("transform", "translate(" + M.x.toFixed(1) + " " + Math.max(16, M.y).toFixed(1) + ")");
      var waxing = elong < 180, rx = (r * Math.abs(1 - 2 * k)).toFixed(2);
      var s1 = waxing ? 1 : 0, s2 = waxing ? (k < 0.5 ? 0 : 1) : (k < 0.5 ? 1 : 0);
      moon.querySelector(".lit").setAttribute("d", "M0 " + -r + " A" + r + " " + r + " 0 0 " + s1 + " 0 " + r +
        " A" + rx + " " + r + " 0 0 " + s2 + " 0 " + -r + " Z");
      moon.querySelector("title").textContent = "The moon over Fes, " + Math.round(k * 100) + "% lit";
    }
  }
  place();
  setInterval(place, 60000);
})();

(function () {
  var NS = "http://www.w3.org/2000/svg";
  var items = (window.ROOF || []).slice();
  var slots = Array.prototype.slice.call(document.querySelectorAll("#clothesline .slot"));
  if (!items.length || !slots.length) return;

  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t;
    }
    return a;
  }
  function el(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function pegs(g, w) {
    el("rect", { x: 6, y: -4, width: 4, height: 9, "class": "f-cedar thin" }, g);
    el("rect", { x: w - 10, y: -4, width: 4, height: 9, "class": "f-cedar thin" }, g);
  }

  function sheet(g, item) {
    var h = 62 + Math.floor(Math.random() * 22);
    el("path", { "class": "f-linen", d: "M0 0 H46 V" + h + " q-11.5 5 -23 0 q-11.5 -5 -23 0 Z" }, g);
    var t = el("text", { x: 23, y: 14, "class": "sheet-title" }, g);
    t.textContent = item.title.length > 13 ? item.title.slice(0, 12) + "…" : item.title;
    var d = "";
    for (var k = 0; k < 4; k++) d += "M8 " + (24 + 10 * k) + " h" + (16 + Math.floor(Math.random() * 14)) + " ";
    el("path", { "class": "thin s-soft", d: d }, g);
    pegs(g, 46);
  }

  function print(g, item) {
    el("rect", { x: 0, y: 0, width: 54, height: 44, "class": "f-linen" }, g);
    el("image", { href: item.src, x: 3, y: 3, width: 48, height: 38, preserveAspectRatio: "xMidYMid slice" }, g);
    pegs(g, 54);
  }

  shuffle(items);
  shuffle(slots);
  // a few items when there are many, all of them when there are few
  var count = Math.min(items.length, slots.length, items.length > 4 ? 4 + Math.floor(Math.random() * 3) : items.length);
  for (var i = 0; i < count; i++) {
    var item = items[i], slot = slots[i];
    var a = el("a", { href: item.href, "aria-label": (item.type === "poem" ? "Poem: " : "Photograph: ") + item.title }, slot);
    el("title", {}, a).textContent = item.title;
    var g = el("g", { "class": "hanging", transform: "rotate(" + (Math.random() * 4 - 2).toFixed(1) + " 23 0)" }, a);
    (item.type === "photo" ? print : sheet)(g, item);
  }
})();
