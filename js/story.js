/* Manorath Enterprises: the scroll story.
   Every scene is a tall section with a sticky stage. Its scroll progress (0 → 1)
   places each part: parts slide in over their own slice of the scroll (data-a,
   data-w) from (data-dx, data-dy), and some leave again (data-oa, data-ow toward
   data-odx, data-ody). Everything is a pure function of the scroll position, so
   scrolling back up takes it all apart again. The S.S. / M.S. switch only
   changes colours and names; the scroll position stays where it is. */
(function () {
  'use strict';
  var story = document.querySelector('[data-story]');
  if (!story) return;
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var clamp = function (v) { return v < 0 ? 0 : v > 1 ? 1 : v; };
  var ease = function (t) { return t * t * (3 - 2 * t); };
  var num = function (el, k, d) { var v = el.getAttribute('data-' + k); return v === null ? d : +v; };

  var scenes = $$('[data-scene]').map(function (el) {
    var art = el.querySelector('.scene__art'), vb = art ? art.dataset.vb.split(' ').map(Number) : null;
    return {
      el: el, art: art, vb: vb, p: -1, scale: 1,
      parts: $$('[data-a]', el).map(function (g) {
        return { el: g, draw: g.hasAttribute('data-draw'), a: num(g, 'a', 0), w: num(g, 'w', 1), dx: num(g, 'dx', 0), dy: num(g, 'dy', 0),
          oa: num(g, 'oa', 9), ow: num(g, 'ow', 1), odx: num(g, 'odx', 0), ody: num(g, 'ody', 0) };
      }),
      items: $$('[data-at]', el),
      caps: $$('[data-from]', el)
    };
  });

  // a viewBox unit in screen pixels, for each scene's stage
  function measure() {
    scenes.forEach(function (sc) {
      if (!sc.art) return;
      var r = sc.art.getBoundingClientRect();
      sc.scale = Math.min(r.width / sc.vb[0], r.height / sc.vb[1]) || 1;
      sc.p = -1;
    });
  }

  function place(sc, p) {
    sc.parts.forEach(function (pt) {
      var e = ease(clamp((p - pt.a) / pt.w)), o = ease(clamp((p - pt.oa) / pt.ow));
      if (pt.draw) { pt.el.style.strokeDashoffset = (1 - e).toFixed(4); return; }
      var x = ((1 - e) * pt.dx + o * pt.odx) * sc.scale, y = ((1 - e) * pt.dy + o * pt.ody) * sc.scale;
      pt.el.style.transform = 'translate3d(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0)';
      pt.el.style.opacity = Math.min(1, e * 1.25) * (1 - o);
    });
    sc.items.forEach(function (li) { li.classList.toggle('is-on', p >= +li.dataset.at); });
    // scenes with two captions (pipe, then fittings) swap them partway through
    sc.caps.forEach(function (c) { c.classList.toggle('is-on', p >= +c.dataset.from && (p < +c.dataset.to || +c.dataset.to >= 1)); });
    sc.el.classList.toggle('is-done', p > 0.97);
  }

  // the intro factory builds itself each time it comes into view
  var build = story.querySelector('[data-build]');
  if (build && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.intersectionRatio >= 0.35) build.classList.add('is-built');
        else if (!e.isIntersecting) build.classList.remove('is-built');
      });
    }, { threshold: [0, 0.35] }).observe(build);
  } else if (build) build.classList.add('is-built');

  var nav = story.querySelector('[data-metal-nav]'), chapters = $$('[data-chapter]', story), ticking = false;
  var bar = story.querySelector('[data-progress-bar]'), pct = story.querySelector('[data-progress]'), lastPr = -1;
  function update() {
    ticking = false;
    var vh = window.innerHeight;
    scenes.forEach(function (sc) {
      var r = sc.el.getBoundingClientRect();
      var p = reduced ? 1 : clamp(-r.top / Math.max(1, r.height - vh));
      if (Math.abs(p - sc.p) < 0.0005) return;
      sc.p = p; place(sc, p);
    });
    // the portfolio switch shows while the product story is on screen
    var sr = story.getBoundingClientRect();
    nav.classList.toggle('is-on', sr.top < vh * 0.6 && sr.bottom > vh * 0.4);
    // how much of the product list has been scrolled through: first scene top → end of the story
    if (bar) {
      var first = scenes[1] ? scenes[1].el.getBoundingClientRect().top : sr.top;
      var pr = Math.round(100 * clamp((vh * 0.5 - first) / Math.max(1, sr.bottom - first)));
      if (pr !== lastPr) { lastPr = pr; bar.style.width = pr + '%'; pct.textContent = pr; }
    }
    chapters.forEach(function (a) {
      var r = document.getElementById(a.dataset.chapter).getBoundingClientRect();
      a.classList.toggle('is-on', r.top <= vh * 0.5 && r.bottom > vh * 0.5);
    });
  }
  function onScroll() { if (!ticking) { ticking = true; requestAnimationFrame(update); } }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', function () { measure(); onScroll(); });

  /* ── the S.S. / M.S. switch ── */
  var buttons = $$('[data-metal-set]', story);
  function setMetal(m) {
    if (story.dataset.metal === m) return;
    story.dataset.metal = m;
    buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.metalSet === m)); });
    try { localStorage.setItem('me-metal', m); } catch (e) {}
    if (!reduced) { story.classList.remove('is-swap'); void story.offsetWidth; story.classList.add('is-swap'); }
  }
  buttons.forEach(function (b) { b.addEventListener('click', function () { setMetal(b.dataset.metalSet); }); });
  try { var saved = localStorage.getItem('me-metal'); if (saved && buttons.some(function (b) { return b.dataset.metalSet === saved; })) setMetal(saved); story.classList.remove('is-swap'); } catch (e) {}

  if (reduced) story.classList.add('is-static');
  measure(); update();
  window.addEventListener('load', function () { measure(); update(); });
})();
