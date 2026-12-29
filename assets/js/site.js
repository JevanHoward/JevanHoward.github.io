/* The site's one script. No libraries: about 5 KB, loaded after the page.
   1. The menu button on phones.
   2. The home page's trail: a dotted route drawn down the page, with a
      leaf drifting down it that comes to rest under two young trees.
   3. The project's data layers, which lift apart when they come into view.
   4. The footer's "Pause motion" switch, which the browser remembers.
   With JavaScript off, the menu is open, the route is a plain dotted line and
   the layers are already apart. With reduced motion on, nothing moves. */
(function () {
  "use strict";
  var root = document.documentElement;
  var asked = window.matchMedia("(prefers-reduced-motion: reduce)");
  // true when the device asks for less motion, or the footer's switch is off
  function still() { return asked.matches || root.classList.contains("still"); }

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
    // tabbing on past the last link closes it, so it never covers what's in focus
    document.querySelector(".site-header").addEventListener("focusout", function (e) {
      if (e.relatedTarget && !e.currentTarget.contains(e.relatedTarget)) setMenu(false);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") { setMenu(false); toggle.focus(); }
    });
  }

  /* ---- 3. layers ---- */
  var stacks = document.querySelectorAll(".layers");
  if (stacks.length) {
    if (!("IntersectionObserver" in window) || still()) {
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

  /* ---- 4. pause motion ---- */
  var pause = document.querySelector(".motion-toggle");
  if (pause) {
    var label = function () {
      pause.textContent = root.classList.contains("still") ? "Play motion" : "Pause motion";
      pause.hidden = asked.matches;  // nothing is moving already
    };
    pause.addEventListener("click", function () {
      var off = root.classList.toggle("still");
      try { localStorage.setItem("motion", off ? "off" : "on"); } catch (e) {}
      label();
      root.dispatchEvent(new Event("motionchange"));
    });
    if (asked.addEventListener) asked.addEventListener("change", label);
    label();
  }

  /* ---- 2. trail ---- */
  var trail = document.querySelector(".trail");
  if (!trail) return;
  var line = trail.querySelector(".trail-line");
  var leaf = line.querySelector(".drift");
  var halts = Array.prototype.slice.call(trail.querySelectorAll(".port"));
  var NS = "http://www.w3.org/2000/svg";
  var ink, course = [], stops = [], top = 0, end = 0, height = 0, wide = true, last = -1, queued = false;

  function route(cls, d) {
    var svg = document.createElementNS(NS, "svg"), path = document.createElementNS(NS, "path");
    svg.setAttribute("class", cls);
    path.setAttribute("d", d);
    svg.appendChild(path);
    line.insertBefore(svg, leaf);
    return svg;
  }

  // Measure once, on load and when the page changes size, never while scrolling.
  function chart() {
    var box = trail.getBoundingClientRect(), mid = line.offsetWidth / 2;
    wide = mid > 20;  // on phones the lane is narrow, so the leaf drifts less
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
    var goal = still() ? end : Math.max(0, Math.min(end, window.scrollY + window.innerHeight * 0.62 - top));
    if (Math.abs(goal - last) < 0.5) return;
    // glide after the scroll rather than sticking to it; the first time, just be there
    var y = last < 0 || still() || Math.abs(goal - last) < 1 ? goal : last + (goal - last) * 0.14;
    last = y;
    if (y !== goal) onScroll();
    ink.style.clipPath = "inset(0 -30px " + (height - y).toFixed(1) + "px -30px)";
    halts.forEach(function (p, i) { p.classList.toggle("is-reached", y >= stops[i] - 1); });

    // find the leaf's place on the course by its height on the page
    var lo = 0, hi = course.length - 1;
    while (hi - lo > 1) { var m = (lo + hi) >> 1; if (course[m][1] <= y) lo = m; else hi = m; }
    var a = course[lo], b = course[hi], k = b[1] === a[1] ? 0 : (y - a[1]) / (b[1] - a[1]);
    var x = a[0] + (b[0] - a[0]) * k;

    // it rocks from side to side and half turns as it falls, then settles flat
    var air = Math.min(1, (end - y) / 140), rest = 1 - air * air * (3 - 2 * air), rock = Math.sin(y / 120);
    var turn = rock * (wide ? 26 : 12) * (1 - rest) + 80 * rest;
    var face = (0.86 + 0.14 * Math.cos(y / 75)) * (1 - rest) + 0.5 * rest;
    var size = wide ? 1 : 1 - 0.3 * rest;
    x += rock * (wide ? 7 : 1) * (1 - rest) + (wide ? 4 : 0) * rest;
    leaf.style.opacity = Math.max(0, Math.min(1, (y - 20) / 60)).toFixed(2);  // it appears once clear of the map
    leaf.style.transform = "translate(" + x.toFixed(1) + "px," + (y + (wide ? 6 : 3) * rest).toFixed(1) + "px) rotate(" + turn.toFixed(1) + "deg) scale(" + (face * size).toFixed(3) + "," + size.toFixed(3) + ")";
  }

  function onScroll() { if (!queued) { queued = true; requestAnimationFrame(march); } }

  chart();
  window.addEventListener("scroll", onScroll, { passive: true });
  if ("ResizeObserver" in window) new ResizeObserver(function () { requestAnimationFrame(chart); }).observe(trail);
  else window.addEventListener("resize", chart);
  if (asked.addEventListener) asked.addEventListener("change", chart);
  root.addEventListener("motionchange", chart);
})();
