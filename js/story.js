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
        return { el: g, draw: g.hasAttribute('data-draw'), route: g.dataset.route && g.dataset.route.split(' ').map(Number), a: num(g, 'a', 0), w: num(g, 'w', 1), dx: num(g, 'dx', 0), dy: num(g, 'dy', 0),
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
      if (pt.route) {                                       // a load riding its route on the India map, growing as it arrives
        var q = pt.route, u = 1 - e, m = function (i) { return (u * u * q[i] + 2 * u * e * q[i + 2] + e * e * q[i + 4]).toFixed(1); };
        pt.el.setAttribute('transform', 'translate(' + m(0) + ' ' + m(1) + ') scale(' + (0.35 + 0.65 * e).toFixed(3) + ')');
        pt.el.style.opacity = clamp(e * 12);
        return;
      }
      var x = ((1 - e) * pt.dx + o * pt.odx) * sc.scale, y = ((1 - e) * pt.dy + o * pt.ody) * sc.scale;
      pt.el.style.transform = 'translate3d(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0)';
      pt.el.style.opacity = Math.min(1, e * 1.25) * (1 - o);
    });
    sc.items.forEach(function (li) { li.classList.toggle('is-on', p >= +li.dataset.at); });
    // scenes with two captions (pipe, then fittings) swap them partway through
    sc.caps.forEach(function (c) { c.classList.toggle('is-on', p >= +c.dataset.from && (p < +c.dataset.to || +c.dataset.to >= 1)); });
    sc.el.classList.toggle('is-done', p > 0.97);
  }

  /* the intro factory: the section holds still while the scroll puts the factory together, layer by layer; scrolling up takes it apart.
     On wide screens the whole head is pinned; on phones the words scroll past and only the factory is pinned. */
  var build = story.querySelector('[data-build]'), plantEl = build.querySelector('.story__plant'), headEl = build.querySelector('.story__head');
  var layers = $$('.asm', plantEl), stages = $$('.story__stages li', plantEl), STEP = 0.1, FALL = 0.16, lastB = -1;
  function placeBuild(vh) {
    var r = build.getBoundingClientRect(), wide = window.innerWidth > 1000, top = r.top, travel = r.height - vh;
    if (!wide) {
      var stick = parseFloat(getComputedStyle(plantEl).top) || 0;
      top = headEl.firstElementChild.getBoundingClientRect().bottom - stick;
      travel = r.bottom - top - stick - plantEl.offsetHeight;
    }
    var lead = vh * 0.45, p = reduced ? 1 : clamp((lead - top) / Math.max(1, travel + lead));   // the ground is laid as the section arrives
    if (Math.abs(p - lastB) < 0.0005) return;
    lastB = p;
    var q = p / 0.9;                                                                              // the last stretch holds the finished factory
    layers.forEach(function (g, i) {
      var e = ease(clamp((q - i * STEP) / FALL));
      g.style.opacity = Math.min(1, e * 1.6);
      g.style.transform = 'translateY(' + ((e - 1) * 220).toFixed(1) + 'px)';
    });
    stages.forEach(function (li) { li.classList.toggle('is-on', q >= +li.dataset.i * STEP + FALL * 0.7); });
    plantEl.classList.toggle('is-built', q >= 0.9);
  }

  var nav = story.querySelector('[data-metal-nav]'), chapters = $$('[data-chapter]', story), ticking = false;
  var bar = story.querySelector('[data-progress-bar]'), pct = story.querySelector('[data-progress]'), lastPr = -1;

  /* the metal choice: each big card shrinks into its button in the switch, then the switch shows itself working once */
  var pick = story.querySelector('[data-pick-scene]'), pickHead = pick.querySelector('[data-pick-head]'), pickAfter = pick.querySelector('[data-pick-after]');
  var cards = $$('[data-pick]', pick).map(function (el) {
    var k = el.dataset.pick;
    return { el: el, lab: el.querySelector('.pick__lab'), pic: el.querySelector('.pick__pic'), key: k, to: story.querySelector(k === 'more' ? '[data-metal-more]' : '[data-metal-set="' + k + '"]') };
  });
  var LAND = 0.55, docked = false, taught = false, lessons = [];
  function measurePick() {
    var st = pick.firstElementChild.getBoundingClientRect(), big = window.innerWidth > 1000 ? 1.6 : 1.3;
    cards.forEach(function (c) {
      var s = c.el.parentNode.getBoundingClientRect(), t = c.to.getBoundingClientRect();
      c.w = s.width; c.h = s.height; c.big = big;
      c.tx = t.left - s.left; c.ty = t.top - (s.top - st.top); c.tw = t.width; c.th = t.height;
    });
  }
  function stopLesson() { lessons.forEach(clearTimeout); lessons = []; taught = true; }
  function teach() {
    if (taught || reduced) return;
    taught = true;
    var was = story.dataset.metal, other = was === 'ss' ? 'ms' : 'ss', sw = nav.querySelector('.metal__switch');
    sw.classList.add('is-taught');
    lessons = [setTimeout(function () { setMetal(other, true); }, 900), setTimeout(function () { setMetal(was, true); }, 2500), setTimeout(function () { sw.classList.remove('is-taught'); }, 2600)];
  }
  function placePick(vh) {
    if (reduced) { docked = pick.getBoundingClientRect().top < vh * 0.6; return; }
    var r = pick.getBoundingClientRect(), p = clamp(-r.top / Math.max(1, r.height - vh));
    cards.forEach(function (c, i) {
      var q = ease(clamp((p - 0.14 - i * 0.04) / (LAND - 0.22))), m = function (a, b) { return a + (b - a) * q; };
      c.el.style.left = m(0, c.tx).toFixed(1) + 'px'; c.el.style.top = m(0, c.ty).toFixed(1) + 'px';
      c.el.style.width = m(c.w, c.tw).toFixed(1) + 'px'; c.el.style.height = m(c.h, c.th).toFixed(1) + 'px';
      c.lab.style.transform = 'scale(' + m(c.big, 1).toFixed(3) + ')';
      c.pic.style.opacity = clamp(1 - q * 1.7);
      c.el.classList.toggle('is-chosen', q > 0.85 && c.key === story.dataset.metal);
    });
    pickHead.style.opacity = 1 - clamp((p - 0.14) / 0.14);
    var f = ease(clamp((p - LAND + 0.17) / 0.15));
    pickAfter.style.opacity = f; pickAfter.style.transform = 'translateY(' + ((1 - f) * 24).toFixed(1) + 'px)';
    docked = p >= LAND;
    pick.classList.toggle('is-docked', docked);
    if (docked && p < 1) teach();
  }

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
    placeBuild(vh);
    placePick(vh);
    nav.classList.toggle('is-on', docked && sr.bottom > vh * 0.4);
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
  window.addEventListener('resize', function () { measure(); measurePick(); onScroll(); });

  /* ── the S.S. / M.S. switch ── */
  var buttons = $$('[data-metal-set]', story);
  function setMetal(m, demo) {
    if (story.dataset.metal === m) return;
    story.dataset.metal = m;
    buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.metalSet === m)); });
    if (!demo) try { localStorage.setItem('me-metal', m); } catch (e) {}
    if (!reduced) { story.classList.remove('is-swap'); void story.offsetWidth; story.classList.add('is-swap'); }
  }
  buttons.forEach(function (b) { b.addEventListener('click', function () { stopLesson(); setMetal(b.dataset.metalSet); }); });
  cards.forEach(function (c) {
    if (c.key !== 'more') c.el.addEventListener('click', function () {   // choosing a big card also carries you on to the switch
      stopLesson(); setMetal(c.key);
      if (!reduced) window.scrollTo({ top: pick.getBoundingClientRect().top + window.scrollY + (pick.offsetHeight - window.innerHeight) * 0.72, behavior: 'smooth' });
    });
  });
  try { var saved = localStorage.getItem('me-metal'); if (saved && buttons.some(function (b) { return b.dataset.metalSet === saved; })) setMetal(saved); story.classList.remove('is-swap'); } catch (e) {}

  if (reduced) story.classList.add('is-static');
  measure(); measurePick(); update();
  window.addEventListener('load', function () { measure(); measurePick(); update(); });
})();
