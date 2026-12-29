/* The site's one script. No libraries: about 4 KB, loaded after the page.
   1. The menu button on phones.
   2. The home page's trail: a dotted route drawn down the page, led by the point
      of the sword from the About page, which ends planted in the ground.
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
    document.addEventListener("click", function (e) {
      if (toggle.getAttribute("aria-expanded") === "true" && !e.target.closest(".site-header")) setMenu(false);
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

  /* ---- 2. trail ---- */
  var trail = document.querySelector(".trail");
  if (!trail) return;
  var line = trail.querySelector(".trail-line");
  var sword = line.querySelector(".sword-mark");
  var halts = Array.prototype.slice.call(trail.querySelectorAll(".port"));
  var NS = "http://www.w3.org/2000/svg";
  var ink, course = [], stops = [], top = 0, end = 0, height = 0, most = 24, last = -1, queued = false;

  function route(cls, d) {
    var svg = document.createElementNS(NS, "svg"), path = document.createElementNS(NS, "path");
    svg.setAttribute("class", cls);
    path.setAttribute("d", d);
    svg.appendChild(path);
    line.insertBefore(svg, sword);
    return svg;
  }

  // Measure once, on load and when the page changes size, never while scrolling.
  function chart() {
    var box = trail.getBoundingClientRect(), mid = line.offsetWidth / 2;
    most = mid > 20 ? 24 : 5;  // a narrow lane on phones, so it hardly leans there
    top = box.top + window.scrollY;
    height = box.height;
    stops = halts.map(function (p) {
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
    ink = route("course course-walked", d);
    line.classList.add("is-charted");
    last = -1;
    march();
  }

  function march() {
    queued = false;
    var y = still.matches ? end : Math.max(0, Math.min(end, window.scrollY + window.innerHeight * 0.62 - top));
    if (Math.abs(y - last) < 0.5) return;
    last = y;
    ink.style.clipPath = "inset(0 -30px " + (height - y).toFixed(1) + "px -30px)";
    halts.forEach(function (p, i) { p.classList.toggle("is-reached", y >= stops[i] - 1); });

    // find the sword's place on the course by its height on the page
    var lo = 0, hi = course.length - 1;
    while (hi - lo > 1) { var m = (lo + hi) >> 1; if (course[m][1] <= y) lo = m; else hi = m; }
    var a = course[lo], b = course[hi], k = b[1] === a[1] ? 0 : (y - a[1]) / (b[1] - a[1]);
    // the point leads, so the blade leans back along the way it came
    var lean = Math.atan2(b[0] - a[0], b[1] - a[1] || 1) * -180 / Math.PI;
    var left = Math.min(1, (end - y) / 90);  // it straightens up to be planted at the end
    var tilt = Math.max(-most, Math.min(most, lean)) * left;
    sword.style.opacity = Math.max(0, Math.min(1, (y - 50) / 90)).toFixed(2);  // drawn once it is clear of the map
    sword.style.transform = "translate(" + (a[0] + (b[0] - a[0]) * k).toFixed(1) + "px," + y.toFixed(1) + "px) rotate(" + tilt.toFixed(1) + "deg)";
  }

  function onScroll() { if (!queued) { queued = true; requestAnimationFrame(march); } }

  chart();
  window.addEventListener("scroll", onScroll, { passive: true });
  if ("ResizeObserver" in window) new ResizeObserver(function () { requestAnimationFrame(chart); }).observe(trail);
  else window.addEventListener("resize", chart);
  if (still.addEventListener) still.addEventListener("change", chart);
})();
