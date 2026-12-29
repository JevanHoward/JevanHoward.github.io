/* The site's one script. No libraries: about 4 KB, loaded after the page.
   1. The menu button on phones.
   2. The home page's voyage: a dotted route drawn down the page, with a small
      ship that sails it as you scroll.
   3. The project's data layers, which lift apart when they come into view.
   With JavaScript off, the menu is open, the route is a plain dotted line and
   the layers are already apart. With reduced motion on, nothing moves. */
(function () {
  "use strict";
  var still = window.matchMedia("(prefers-reduced-motion: reduce)");

  /* ---- 1. menu ---- */
  var toggle = document.querySelector(".nav-toggle");
  if (toggle) {
    var setMenu = function (open) {
      toggle.setAttribute("aria-expanded", String(open));
      document.documentElement.classList.toggle("nav-open", open);
    };
    toggle.addEventListener("click", function () {
      setMenu(toggle.getAttribute("aria-expanded") !== "true");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") { setMenu(false); toggle.focus(); }
    });
  }

  /* ---- 3. layers ---- */
  var stacks = document.querySelectorAll(".layers");
  if (stacks.length) {
    if (!("IntersectionObserver" in window) || still.matches) {
      stacks.forEach(function (s) { s.classList.add("is-open"); });
    } else {
      var seen = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) { e.target.classList.add("is-open"); seen.unobserve(e.target); }
        });
      }, { threshold: 0.3 });
      stacks.forEach(function (s) { seen.observe(s); });
    }
  }

  /* ---- 2. voyage ---- */
  var voyage = document.querySelector(".voyage");
  if (!voyage) return;
  var line = voyage.querySelector(".voyage-line");
  var ship = line.querySelector(".ship");
  var ports = Array.prototype.slice.call(voyage.querySelectorAll(".port"));
  var NS = "http://www.w3.org/2000/svg";
  var ink, course = [], stops = [], top = 0, end = 0, height = 0, last = -1, queued = false;

  function route(cls, d) {
    var svg = document.createElementNS(NS, "svg"), path = document.createElementNS(NS, "path");
    svg.setAttribute("class", cls);
    path.setAttribute("d", d);
    svg.appendChild(path);
    line.insertBefore(svg, ship);
    return svg;
  }

  // Measure once, on load and when the page changes size, never while scrolling.
  function chart() {
    var box = voyage.getBoundingClientRect(), mid = line.offsetWidth / 2;
    top = box.top + window.scrollY;
    height = box.height;
    stops = ports.map(function (p) {
      var h = p.querySelector("h2").getBoundingClientRect();
      return h.top - box.top + h.height / 2;
    });
    end = stops[stops.length - 1];

    var from = 0, side = 1, d = "M" + mid + " 0";
    course = [];
    stops.forEach(function (to) {
      var sway = mid * 1.5 * side, a = from + (to - from) / 3, b = to - (to - from) / 3;
      d += "C" + (mid + sway) + " " + a + " " + (mid - sway) + " " + b + " " + mid + " " + to;
      for (var i = 0; i < 40; i++) {
        var t = i / 40, u = 1 - t;
        course.push([mid + 3 * u * u * t * sway - 3 * u * t * t * sway,
                     u * u * u * from + 3 * u * u * t * a + 3 * u * t * t * b + t * t * t * to]);
      }
      from = to; side = -side;
    });
    course.push([mid, end]);

    line.querySelectorAll(".course").forEach(function (s) { s.remove(); });
    route("course course-ahead", d);
    ink = route("course course-sailed", d);
    line.classList.add("is-charted");
    last = -1;
    sail();
  }

  function sail() {
    queued = false;
    var y = still.matches ? end : Math.max(0, Math.min(end, window.scrollY + window.innerHeight * 0.62 - top));
    if (Math.abs(y - last) < 0.5) return;
    last = y;
    ink.style.clipPath = "inset(0 -30px " + (height - y).toFixed(1) + "px -30px)";
    ports.forEach(function (p, i) { p.classList.toggle("is-reached", y >= stops[i] - 1); });

    // find the ship's place on the course by its height on the page
    var lo = 0, hi = course.length - 1;
    while (hi - lo > 1) { var m = (lo + hi) >> 1; if (course[m][1] <= y) lo = m; else hi = m; }
    var a = course[lo], b = course[hi], k = b[1] === a[1] ? 0 : (y - a[1]) / (b[1] - a[1]);
    var tilt = Math.max(-14, Math.min(14, (b[0] - a[0]) / (b[1] - a[1] || 1) * 22));
    ship.style.transform = "translate(" + (a[0] + (b[0] - a[0]) * k).toFixed(1) + "px," + y.toFixed(1) + "px) rotate(" + tilt.toFixed(1) + "deg)";
  }

  function onScroll() { if (!queued) { queued = true; requestAnimationFrame(sail); } }

  chart();
  window.addEventListener("scroll", onScroll, { passive: true });
  if ("ResizeObserver" in window) new ResizeObserver(function () { requestAnimationFrame(chart); }).observe(voyage);
  else window.addEventListener("resize", chart);
  if (still.addEventListener) still.addEventListener("change", chart);
})();
