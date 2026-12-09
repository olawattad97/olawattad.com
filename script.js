/* olawattad.com — small progressive enhancements. The page works without JS. */
(function () {
  "use strict";

  var nav = document.getElementById("nav");
  var toggle = document.getElementById("navToggle");
  var links = document.getElementById("navLinks");

  /* Solid nav once the hero scrolls away */
  function onScroll() {
    if (window.scrollY > 40) nav.classList.add("is-solid");
    else nav.classList.remove("is-solid");
  }
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  /* Mobile menu */
  if (toggle && links) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
      document.body.style.overflow = open ? "hidden" : "";
      document.documentElement.classList.toggle("menu-open", open);
      if (open) { var first = links.querySelector("a"); if (first) first.focus({ preventScroll: true }); }
      else toggle.focus({ preventScroll: true });
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("is-open")) toggle.click();
    });
    window.addEventListener("resize", function () {
      if (window.innerWidth > 820 && nav.classList.contains("is-open")) {
        nav.classList.remove("is-open"); toggle.setAttribute("aria-expanded", "false");
        toggle.setAttribute("aria-label", "Open menu"); document.body.style.overflow = "";
      }
    });
    links.addEventListener("click", function (e) {
      if (e.target.tagName === "A" && nav.classList.contains("is-open")) toggle.click();
    });
  }

  /* Highlight the section in view */
  var sections = Array.prototype.slice.call(document.querySelectorAll("main section[id]"));
  var navAnchors = links ? Array.prototype.slice.call(links.querySelectorAll("a")) : [];
  if ("IntersectionObserver" in window && sections.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        navAnchors.forEach(function (a) {
          var on = a.getAttribute("href") === "#" + entry.target.id;
          a.classList.toggle("is-active", on);
          if (on) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
        });
      });
    }, { rootMargin: "-40% 0px -55% 0px" });
    sections.forEach(function (s) { io.observe(s); });
  }

  /* Media slots: if a photo/figure/video file is not there yet, show the
     labelled placeholder (or the inline SVG artwork) instead of a broken image. */
  Array.prototype.slice.call(document.querySelectorAll("[data-slot]")).forEach(function (el) {
    var slot = el.closest(".slot");
    if (!slot) return;
    var markMissing = function () { slot.classList.add("is-missing"); };
    var markPresent = function () { slot.classList.remove("is-missing"); };
    if (el.tagName === "VIDEO") {
      el.addEventListener("error", markMissing, true);
      el.addEventListener("loadeddata", markPresent);
      if (el.error) markMissing();
    } else {
      el.addEventListener("error", markMissing);
      el.addEventListener("load", markPresent);
      if (el.complete && el.naturalWidth === 0) markMissing();
    }
  });

  /* Research cards: when a real image/video file is present, reveal it over the SVG stand-in. */
  Array.prototype.slice.call(document.querySelectorAll(".work .media")).forEach(function (media) {
    var real = media.querySelector("[data-slot]");
    if (!real) return;
    var show = function () { media.classList.add("has-real"); };
    if (real.tagName === "VIDEO") {
      real.addEventListener("loadeddata", show);
      if (real.readyState >= 2) show();
    } else {
      real.addEventListener("load", show);
      if (real.complete && real.naturalWidth > 0) show();
    }
  });

  /* Footer year */
  var y = document.getElementById("year");
  if (y) y.textContent = String(new Date().getFullYear());
})();

/* ---- Publications: copy citation / BibTeX, filters (progressive enhancement) ---- */
(function () {
  "use strict";
  var pubs = Array.prototype.slice.call(document.querySelectorAll(".pub[data-cite]"));
  if (!pubs.length) return;

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      try { document.execCommand("copy") ? resolve() : reject(); } catch (e) { reject(e); }
      document.body.removeChild(ta);
    });
  }

  var live = document.createElement("p");
  live.className = "sr-only"; live.setAttribute("role", "status"); live.setAttribute("aria-live", "polite");
  document.body.appendChild(live);

  Array.prototype.slice.call(document.querySelectorAll(".pub-btn[data-copy]")).forEach(function (btn) {
    btn.hidden = false;
    var label = btn.textContent;
    btn.addEventListener("click", function () {
      var art = btn.closest(".pub");
      var text = btn.getAttribute("data-copy") === "bibtex" ? art.getAttribute("data-bibtex") : art.getAttribute("data-cite");
      copyText(text).then(function () {
        btn.textContent = "Copied"; btn.classList.add("is-done"); live.textContent = "Copied to clipboard";
        setTimeout(function () { btn.textContent = label; btn.classList.remove("is-done"); live.textContent = ""; }, 1800);
      }, function () {
        btn.textContent = "Copy failed"; setTimeout(function () { btn.textContent = label; }, 1800);
      });
    });
  });

  /* Filters by type and year */
  var host = document.querySelector("#publications .wrap");
  var firstGroup = host && host.querySelector(".pub-group");
  if (!host || !firstGroup) return;
  var types = [["all", "All"], ["journal", "Journal articles"], ["forthcoming", "In press / revision"], ["chapter", "Book chapter"], ["conference", "Conference papers"]];
  var years = [];
  pubs.forEach(function (p) { var y = p.getAttribute("data-year"); if (/^\d{4}$/.test(y) && years.indexOf(y) < 0) years.push(y); });
  years.sort().reverse();
  var state = { type: "all", year: "all" };

  var bar = document.createElement("div");
  bar.className = "pub-filters"; bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "Filter publications");
  function makeGroup(title, items, key) {
    var g = document.createElement("div"); g.className = "grp";
    var t = document.createElement("span"); t.className = "eyebrow"; t.textContent = title; g.appendChild(t);
    items.forEach(function (it) {
      var b = document.createElement("button"); b.type = "button"; b.className = "pub-filter"; b.textContent = it[1];
      b.setAttribute("aria-pressed", it[0] === "all" ? "true" : "false"); b.setAttribute("data-val", it[0]);
      b.addEventListener("click", function () {
        state[key] = it[0];
        Array.prototype.slice.call(g.querySelectorAll(".pub-filter")).forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        apply();
      });
      g.appendChild(b);
    });
    return g;
  }
  bar.appendChild(makeGroup("Type", types, "type"));
  bar.appendChild(makeGroup("Year", [["all", "All"]].concat(years.map(function (y) { return [y, y]; })), "year"));
  var status = document.createElement("p"); status.className = "pub-status"; status.setAttribute("aria-live", "polite");
  host.insertBefore(bar, firstGroup);
  host.insertBefore(status, firstGroup);

  function apply() {
    var shown = 0;
    pubs.forEach(function (p) {
      var ok = (state.type === "all" || p.getAttribute("data-type") === state.type) &&
               (state.year === "all" || p.getAttribute("data-year") === state.year);
      p.hidden = !ok; if (ok) shown++;
    });
    Array.prototype.slice.call(host.querySelectorAll(".pub-group")).forEach(function (g) {
      g.hidden = !g.querySelector(".pub:not([hidden])");
    });
    status.textContent = (state.type === "all" && state.year === "all") ? "" : shown + (shown === 1 ? " publication" : " publications") + " shown";
  }
})();

/* ===== Academic Journey: filters, collapse, hash reveal, lightbox ===== */
(function () {
  "use strict";
  var list = document.getElementById("journeyList");
  var moreWrap = document.getElementById("journeyMoreWrap");
  var moreBtn = document.getElementById("journeyMore");
  var dataEl = document.getElementById("gallery-data");
  var gallery = {};
  try { gallery = dataEl ? JSON.parse(dataEl.textContent) : {}; } catch (err) { gallery = {}; }

  /* ---- timeline ---- */
  if (list && moreBtn) {
    var INITIAL = 6;
    var events = Array.prototype.slice.call(list.querySelectorAll(".jevent"));
    var years = Array.prototype.slice.call(list.querySelectorAll(".jyear"));
    var state = { cat: "all", expanded: false };
    events.forEach(function (ev, i) { if (i >= INITIAL) ev.classList.add("is-extra"); });

    var CATS = [["all", "All"], ["conferences", "Conferences"], ["research", "Research"], ["publications", "Publications"], ["awards", "Awards and scholarships"], ["milestones", "Academic milestones"]];
    var bar = document.createElement("div");
    bar.className = "pub-filters journey-filters"; bar.setAttribute("role", "group"); bar.setAttribute("aria-label", "Filter the timeline by category");
    CATS.forEach(function (c) {
      var b = document.createElement("button"); b.type = "button"; b.className = "pub-filter"; b.textContent = c[1];
      b.setAttribute("aria-pressed", c[0] === "all" ? "true" : "false");
      b.addEventListener("click", function () {
        state.cat = c[0];
        Array.prototype.slice.call(bar.querySelectorAll(".pub-filter")).forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        apply();
      });
      bar.appendChild(b);
    });
    var status = document.createElement("p"); status.className = "journey-status"; status.setAttribute("aria-live", "polite");
    list.parentNode.insertBefore(bar, list);
    list.parentNode.insertBefore(status, list);
    moreWrap.hidden = false;

    function matches(ev) { return state.cat === "all" || (" " + ev.getAttribute("data-cats") + " ").indexOf(" " + state.cat + " ") > -1; }
    function apply() {
      var filtering = state.cat !== "all";
      list.classList.toggle("is-collapsed", !filtering && !state.expanded);
      var shown = 0;
      events.forEach(function (ev) { var ok = matches(ev); ev.hidden = !ok; if (ok) shown++; });
      var collapsed = list.classList.contains("is-collapsed");
      years.forEach(function (y) { y.hidden = !y.querySelector(collapsed ? ".jevent:not([hidden]):not(.is-extra)" : ".jevent:not([hidden])"); });
      moreWrap.hidden = filtering;
      moreBtn.setAttribute("aria-expanded", state.expanded ? "true" : "false");
      moreBtn.textContent = state.expanded ? "Show fewer events" : "Show the full timeline (" + events.length + " events)";
      status.textContent = filtering ? shown + (shown === 1 ? " event" : " events") + " shown" : "";
    }
    moreBtn.addEventListener("click", function () { state.expanded = !state.expanded; apply(); });
    function reveal() {
      var id = decodeURIComponent(location.hash.slice(1));
      var t = id && document.getElementById(id);
      if (t && t.classList.contains("jevent") && (t.classList.contains("is-extra") || t.hidden)) {
        state.cat = "all"; state.expanded = true;
        Array.prototype.slice.call(bar.querySelectorAll(".pub-filter")).forEach(function (x, i) { x.setAttribute("aria-pressed", i === 0 ? "true" : "false"); });
        apply(); t.scrollIntoView();
      }
    }
    apply(); reveal();
    window.addEventListener("hashchange", reveal);
  }

  /* ---- lightbox ---- */
  var lb, imgEl, capEl, countEl, titleEl, cur = null, idx = 0, opener = null, touchX = null;
  var ARROW_L = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 3 5 10l7 7"/></svg>';
  var ARROW_R = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m8 3 7 7-7 7"/></svg>';
  var CLOSE = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m4 4 12 12M16 4 4 16"/></svg>';

  function build() {
    lb = document.createElement("div");
    lb.className = "lb"; lb.hidden = true; lb.setAttribute("role", "dialog"); lb.setAttribute("aria-modal", "true"); lb.setAttribute("aria-label", "Photo gallery");
    lb.innerHTML = '<div class="lb-top"><p><span class="lb-title"></span><span class="lb-count" aria-live="polite"></span></p><button type="button" class="lb-btn lb-close" aria-label="Close gallery">' + CLOSE + '</button></div>' +
      '<div class="lb-stage"><button type="button" class="lb-btn lb-prev" aria-label="Previous photo">' + ARROW_L + '</button><img alt=""><button type="button" class="lb-btn lb-next" aria-label="Next photo">' + ARROW_R + '</button></div>' +
      '<p class="lb-cap"></p>';
    document.body.appendChild(lb);
    imgEl = lb.querySelector("img"); capEl = lb.querySelector(".lb-cap"); countEl = lb.querySelector(".lb-count"); titleEl = lb.querySelector(".lb-title");
    lb.querySelector(".lb-close").addEventListener("click", close);
    lb.querySelector(".lb-prev").addEventListener("click", function () { go(-1); });
    lb.querySelector(".lb-next").addEventListener("click", function () { go(1); });
    lb.addEventListener("click", function (e) { if (e.target === lb || e.target.classList.contains("lb-stage")) close(); });
    var stage = lb.querySelector(".lb-stage");
    stage.addEventListener("touchstart", function (e) { touchX = e.touches.length > 1 ? null : e.changedTouches[0].clientX; }, { passive: true });
    stage.addEventListener("touchend", function (e) {
      if (touchX === null || window.__owZoomed) { touchX = null; return; }
      var dx = e.changedTouches[0].clientX - touchX; touchX = null;
      if (Math.abs(dx) > 45) go(dx < 0 ? 1 : -1);
    }, { passive: true });
    document.addEventListener("keydown", function (e) {
      if (lb.hidden) return;
      if (e.key === "Escape") { e.preventDefault(); close(); }
      else if (e.key === "ArrowLeft") go(-1);
      else if (e.key === "ArrowRight") go(1);
      else if (e.key === "Tab") {
        var f = Array.prototype.slice.call(lb.querySelectorAll("button:not([hidden])"));
        var first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
  }
  function show() {
    var p = cur.photos[idx];
    imgEl.src = p.src; imgEl.width = p.w; imgEl.height = p.h; imgEl.alt = p.alt;
    capEl.textContent = p.caption;
    countEl.textContent = cur.photos.length > 1 ? (idx + 1) + " / " + cur.photos.length : "";
    var multi = cur.photos.length > 1;
    lb.querySelector(".lb-prev").hidden = !multi; lb.querySelector(".lb-next").hidden = !multi;
    /* preload the neighbour */
    if (multi) { var n = new Image(); n.src = cur.photos[(idx + 1) % cur.photos.length].src; }
  }
  function go(d) { if (!cur || cur.photos.length < 2) return; idx = (idx + d + cur.photos.length) % cur.photos.length; show(); }
  function open(id, i, from) {
    if (!gallery[id]) return;
    if (!lb) build();
    cur = gallery[id]; idx = i || 0; opener = from || null;
    titleEl.textContent = cur.title + (cur.date ? " · " + cur.date : "");
    lb.hidden = false; document.documentElement.classList.add("lb-open"); show();
    lb.querySelector(".lb-close").focus();
  }
  function close() {
    lb.hidden = true; document.documentElement.classList.remove("lb-open"); imgEl.removeAttribute("src");
    if (opener) opener.focus();
    cur = null;
  }
  document.addEventListener("click", function (e) {
    var t = e.target.closest ? e.target.closest("[data-gallery]") : null;
    if (t) { e.preventDefault(); open(t.getAttribute("data-gallery"), parseInt(t.getAttribute("data-index") || "0", 10), t); }
  });
})();


/* ===== Touch-friendly zoom and the research-illustration viewer ===== */
(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Pinch, drag, double-tap and wheel zoom for one element inside a stage. */
  function Zoom(stage, el, opts) {
    opts = opts || {};
    var max = opts.max || 6, s = 1, x = 0, y = 0, pts = {}, n = 0, d0 = 0, s0 = 1, tapT = 0, tapX = 0, tapY = 0, moved = false;
    function base() { return { x: el.offsetLeft, y: el.offsetTop, w: el.offsetWidth, h: el.offsetHeight }; }
    function clamp() {
      var b = base(), W = stage.clientWidth, H = stage.clientHeight, w = b.w * s, h = b.h * s;
      x = w <= W ? (W - w) / 2 - b.x : Math.min(-b.x, Math.max(W - w - b.x, x));
      y = h <= H ? (H - h) / 2 - b.y : Math.min(-b.y, Math.max(H - h - b.y, y));
    }
    function apply() {
      clamp();
      el.style.transform = "translate(" + x + "px," + y + "px) scale(" + s + ")";
      stage.classList.toggle("is-zoomed", s > 1.02);
      if (opts.onChange) opts.onChange(s > 1.02);
    }
    function zoomAt(ns, cx, cy) {
      ns = Math.min(max, Math.max(1, ns));
      var b = base(), px = cx - b.x, py = cy - b.y, k = ns / s;
      /* keep the point under the finger fixed (transform origin is 0 0) */
      x = px - (px - x) * k; y = py - (py - y) * k; s = ns;
      apply();
    }
    function rect() { return stage.getBoundingClientRect(); }
    function mid() { var k = Object.keys(pts); var a = pts[k[0]], b = pts[k[1]]; return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, d: Math.hypot(a.x - b.x, a.y - b.y) }; }
    stage.addEventListener("pointerdown", function (e) {
      if (e.target.closest("button")) return;
      pts[e.pointerId] = { x: e.clientX, y: e.clientY }; n = Object.keys(pts).length; moved = false;
      try { stage.setPointerCapture(e.pointerId); } catch (err) {}
      if (n === 2) { var m = mid(); d0 = m.d; s0 = s; }
      stage.classList.add("is-panning");
    });
    stage.addEventListener("pointermove", function (e) {
      if (!pts[e.pointerId]) return;
      var r = rect(), prev = pts[e.pointerId];
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      if (n === 2) {
        var m = mid(); moved = true;
        zoomAt(s0 * (m.d / d0), m.x - r.left, m.y - r.top);
      } else if (n === 1 && s > 1.02) {
        x += e.clientX - prev.x; y += e.clientY - prev.y; moved = true; apply();
      }
    });
    function up(e) {
      if (!pts[e.pointerId]) return;
      var wasSingle = n === 1; delete pts[e.pointerId]; n = Object.keys(pts).length;
      if (n === 0) stage.classList.remove("is-panning");
      if (wasSingle && !moved && e.type === "pointerup") {
        var now = Date.now(), r = rect(), cx = e.clientX - r.left, cy = e.clientY - r.top;
        if (now - tapT < 320 && Math.hypot(cx - tapX, cy - tapY) < 30) { zoomAt(s > 1.5 ? 1 : Math.min(max, 2.6), cx, cy); tapT = 0; }
        else { tapT = now; tapX = cx; tapY = cy; }
      }
    }
    stage.addEventListener("pointerup", up); stage.addEventListener("pointercancel", up);
    stage.addEventListener("wheel", function (e) {
      e.preventDefault(); var r = rect();
      zoomAt(s * Math.exp(-e.deltaY * 0.0022), e.clientX - r.left, e.clientY - r.top);
    }, { passive: false });
    return {
      reset: function () { s = 1; x = 0; y = 0; apply(); },
      by: function (f) { var r = rect(); zoomAt(s * f, r.width / 2, r.height / 2); },
      refresh: apply,
      zoomed: function () { return s > 1.02; }
    };
  }
  window.OWZoom = Zoom;

  /* ---- photo lightbox: add pinch / double-tap zoom to the existing viewer ---- */
  function hookLightbox(lb) {
    var stage = lb.querySelector(".lb-stage"), img = stage && stage.querySelector("img");
    if (!stage || !img || stage.__zoom) return;
    var z = Zoom(stage, img, { max: 5, onChange: function (on) { window.__owZoomed = on; } });
    stage.__zoom = z;
    img.addEventListener("load", function () { z.reset(); });
    new MutationObserver(function () { z.reset(); }).observe(img, { attributes: true, attributeFilter: ["src"] });
    var hide = new MutationObserver(function () { if (lb.hidden) { z.reset(); window.__owZoomed = false; } });
    hide.observe(lb, { attributes: true, attributeFilter: ["hidden"] });
  }
  var lbWatch = new MutationObserver(function () {
    var lb = document.querySelector(".lb");
    if (lb) { hookLightbox(lb); lbWatch.disconnect(); }
  });
  lbWatch.observe(document.body, { childList: true });
  if (document.querySelector(".lb")) hookLightbox(document.querySelector(".lb"));

  /* ---- research illustrations: tap to enlarge ---- */
  var ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7"/></svg>';
  var CLOSE = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg>';
  var viewer, stageEl, titleEl, zoom, lastFocus, svgEl;
  var mq = window.matchMedia ? window.matchMedia("(max-width: 820px), (pointer: coarse)") : { matches: false };

  function build() {
    viewer = document.createElement("div");
    viewer.className = "fig-viewer"; viewer.hidden = true;
    viewer.setAttribute("role", "dialog"); viewer.setAttribute("aria-modal", "true"); viewer.setAttribute("aria-label", "Enlarged illustration");
    viewer.innerHTML = '<div class="fig-top"><div><p class="fig-title"></p><p class="fig-hint" style="padding:0;text-align:left;margin-top:.2rem">Pinch or double-tap to zoom · drag to pan</p></div><button type="button" class="lb-btn fig-close" aria-label="Close enlarged illustration">' + CLOSE + '</button></div>' +
      '<div class="fig-stage" tabindex="0" aria-label="Illustration. Pinch or double-tap to zoom, drag to pan."></div>' +
      '<div class="fig-bar"><button type="button" class="lb-btn fig-btn-text" data-z="out" aria-label="Zoom out">&minus;</button><button type="button" class="lb-btn fig-btn-text" data-z="reset" aria-label="Reset zoom">Fit</button><button type="button" class="lb-btn fig-btn-text" data-z="in" aria-label="Zoom in">+</button></div>';
    document.body.appendChild(viewer);
    stageEl = viewer.querySelector(".fig-stage"); titleEl = viewer.querySelector(".fig-title");
    viewer.querySelector(".fig-close").addEventListener("click", close);
    viewer.querySelector(".fig-bar").addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b || !zoom) return;
      if (b.dataset.z === "in") zoom.by(1.5); else if (b.dataset.z === "out") zoom.by(1 / 1.5); else zoom.reset();
    });
    viewer.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { e.preventDefault(); close(); return; }
      if (e.key === "+" || e.key === "=") zoom && zoom.by(1.3);
      else if (e.key === "-") zoom && zoom.by(1 / 1.3);
      else if (e.key === "0") zoom && zoom.reset();
      else if (e.key === "Tab") {
        var f = Array.prototype.slice.call(viewer.querySelectorAll("button, [tabindex='0']"));
        var first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
    viewer.addEventListener("click", function (e) { if (e.target === viewer) close(); });
  }

  function open(media) {
    var src = media.querySelector("svg:not(.fig-zoom svg)");
    if (!src) return;
    if (!viewer) build();
    lastFocus = document.activeElement;
    var card = media.closest(".work"), h = card && card.querySelector("h3");
    titleEl.textContent = h ? h.textContent : "Illustration";
    stageEl.innerHTML = "";
    svgEl = src.cloneNode(true);
    svgEl.removeAttribute("aria-hidden"); svgEl.setAttribute("role", "img");
    svgEl.setAttribute("aria-label", media.getAttribute("aria-label") || (h ? h.textContent : "Illustration"));
    svgEl.removeAttribute("style");
    /* unique ids so the clone's patterns/markers do not collide with the page's */
    var uid = "v" + Date.now().toString(36);
    var html = svgEl.outerHTML.replace(/id="([^"]+)"/g, 'id="' + uid + '-$1"').replace(/url\(#([^)]+)\)/g, "url(#" + uid + "-$1)").replace(/href="#([^"]+)"/g, 'href="#' + uid + '-$1"');
    stageEl.innerHTML = '<div class="fig-canvas">' + html + "</div>"; svgEl = stageEl.querySelector(".fig-canvas");
    viewer.hidden = false; document.documentElement.classList.add("lb-open");
    zoom = Zoom(stageEl, svgEl, { max: 8 });
    window.requestAnimationFrame(function () { zoom.reset(); });
    viewer.querySelector(".fig-close").focus({ preventScroll: true });
  }
  function close() {
    if (!viewer || viewer.hidden) return;
    viewer.hidden = true; document.documentElement.classList.remove("lb-open");
    stageEl.innerHTML = ""; zoom = null;
    if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
  }

  Array.prototype.slice.call(document.querySelectorAll(".work .media")).forEach(function (media) {
    var btn = document.createElement("button");
    btn.type = "button"; btn.className = "fig-zoom";
    var h = media.closest(".work") && media.closest(".work").querySelector("h3");
    btn.setAttribute("aria-label", "Enlarge illustration" + (h ? ": " + h.textContent : ""));
    btn.setAttribute("aria-haspopup", "dialog");
    btn.innerHTML = "<span>Enlarge illustration</span>" + ICON;
    media.appendChild(btn);
    btn.addEventListener("click", function (e) { e.stopPropagation(); open(media); });
    media.addEventListener("click", function (e) { if (mq.matches && !e.target.closest("a")) open(media); });
  });
})();
