(function () {
  var G = window.GUIDE || { lang: "ar", base: "" };
  try { localStorage.setItem("guide-lang", G.lang); } catch (e) {}
  document.querySelectorAll(".lang a[hreflang]").forEach(function (a) {
    a.addEventListener("click", function () { try { localStorage.setItem("guide-lang", a.getAttribute("hreflang")); } catch (e) {} });
  });

  // table of contents highlight
  var toc = document.querySelectorAll(".toc a[href^='#']");
  if (toc.length && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        if (en.isIntersecting) toc.forEach(function (a) { a.classList.toggle("on", a.getAttribute("href") === "#" + en.target.id); });
      });
    }, { rootMargin: "-80px 0px -70% 0px" });
    document.querySelectorAll(".art h2[id]").forEach(function (h) { io.observe(h); });
  }
  var cur = document.querySelector(".side a.on");
  if (cur) cur.scrollIntoView({ block: "center" });

  // search
  var q = document.getElementById("q"), res = document.getElementById("res"), idx = null, sel = -1;
  if (!q) return;
  function norm(s) { return s.toLowerCase().replace(/[ً-ْـ]/g, "").replace(/[أإآ]/g, "ا").replace(/ة/g, "ه").replace(/ى/g, "ي"); }
  function load(cb) {
    if (idx) return cb();
    fetch(G.base + "search.json").then(function (r) { return r.json(); }).then(function (d) {
      idx = d.map(function (p) { p.n = norm(p.t + " " + p.x); p.nt = norm(p.t); return p; }); cb();
    }).catch(function () { idx = []; cb(); });
  }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function run() {
    var v = q.value.trim();
    if (v.length < 2) { res.hidden = true; return; }
    load(function () {
      var terms = norm(v).split(/\s+/).filter(Boolean);
      var hits = idx.map(function (p) {
        var s = 0;
        for (var i = 0; i < terms.length; i++) {
          if (p.n.indexOf(terms[i]) < 0) return null;
          s += p.nt.indexOf(terms[i]) >= 0 ? 10 : 1;
        }
        return { p: p, s: s };
      }).filter(Boolean).sort(function (a, b) { return b.s - a.s; }).slice(0, 12);
      sel = -1;
      if (!hits.length) { res.innerHTML = '<div class="none">' + (G.lang === "ar" ? "لا نتائج" : "no results") + "</div>"; res.hidden = false; return; }
      res.innerHTML = hits.map(function (h) {
        var x = h.p.x, i = norm(x).indexOf(terms[0]), from = Math.max(0, i - 50);
        var snip = (from ? "…" : "") + x.slice(from, from + 140) + "…";
        return '<a href="' + G.base + h.p.u + '"><b>' + esc(h.p.t) + "</b><span>" + esc(snip) + "</span></a>";
      }).join("");
      res.hidden = false;
    });
  }
  q.addEventListener("input", run);
  q.addEventListener("focus", run);
  q.addEventListener("keydown", function (ev) {
    var items = res.querySelectorAll("a");
    if (ev.key === "ArrowDown" || ev.key === "ArrowUp") {
      ev.preventDefault();
      sel = Math.max(0, Math.min(items.length - 1, sel + (ev.key === "ArrowDown" ? 1 : -1)));
      items.forEach(function (a, i) { a.classList.toggle("on", i === sel); });
    } else if (ev.key === "Enter" && items.length) {
      location.href = items[Math.max(sel, 0)].href;
    } else if (ev.key === "Escape") { res.hidden = true; q.blur(); }
  });
  document.addEventListener("click", function (ev) { if (!ev.target.closest(".k")) res.hidden = true; });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "/" && document.activeElement !== q) { ev.preventDefault(); q.focus(); }
  });
})();
