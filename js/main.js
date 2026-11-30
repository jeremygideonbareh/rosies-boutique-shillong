/* ==========================================================================
   Rosie's Boutique Shillong — motion system
   Loader deck → hero wordmark + product pops → sticky ethos card →
   values wheel → giant marquee → stacked edit cards → tarot fan →
   category band → deck deal + flip → notes over giant type → FAQ →
   strip lookbook → footer wordmark.
   GSAP 3 + ScrollTrigger + CustomEase, Lenis smooth scroll.
   ========================================================================== */
(function () {
  'use strict';

  var d = document.documentElement;
  var reduced = d.classList.contains('reduced');
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  /* ------------------------------------------------------------------
     Shared UI (works with or without motion)
     ------------------------------------------------------------------ */

  // Button text roll: duplicate label for the hover slide.
  $$('.btn__txt').forEach(function (el) {
    var t = el.textContent.trim();
    el.innerHTML = '<span class="btn__roll"><span>' + t + '</span><span aria-hidden="true">' + t + '</span></span>';
  });

  // Motion switch (pill + footer link)
  function setMotion(on) {
    try { localStorage.setItem('rb-motion', on ? 'on' : 'off'); } catch (e) {}
    location.reload();
  }
  $$('[data-motion]').forEach(function (b) {
    var isOn = b.getAttribute('data-motion') === 'on';
    b.classList.toggle('is-on', isOn !== reduced);
    b.setAttribute('aria-pressed', String(isOn !== reduced));
    b.addEventListener('click', function () { if (isOn === reduced) setMotion(isOn); });
  });
  $$('[data-motion-toggle]').forEach(function (b) {
    b.querySelector('b').textContent = reduced ? 'Off' : 'On';
    b.addEventListener('click', function () { setMotion(reduced); });
  });

  // Mobile menu
  var nav = $('#nav');
  var burger = $('.nav__burger');
  var menu = $('#menu');
  function setMenu(open) {
    nav.classList.toggle('is-open', open);
    burger.setAttribute('aria-expanded', String(open));
    burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    if (open) menu.hidden = false;
    else setTimeout(function () { if (!nav.classList.contains('is-open')) menu.hidden = true; }, 700);
  }
  burger.addEventListener('click', function () { setMenu(!nav.classList.contains('is-open')); });
  $$('#menu a').forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('is-open')) { setMenu(false); burger.focus(); } });

  // Footer live status (Shillong time, Mon–Sat 10:00–20:00)
  var statusEl = $('.foot__status');
  function tickClock() {
    var now = new Date();
    var parts = {};
    new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Kolkata', weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false })
      .formatToParts(now).forEach(function (p) { parts[p.type] = p.value; });
    var h = parseInt(parts.hour, 10) % 24, m = parseInt(parts.minute, 10), day = parts.weekday;
    var mins = h * 60 + m;
    var openDay = day !== 'Sun';
    var open = openDay && mins >= 600 && mins < 1200;
    var txt;
    if (open) txt = 'Open · closes 8:00 PM';
    else if (openDay && mins < 600) txt = 'Closed · opens today 10:00 AM';
    else if (day === 'Sat' || day === 'Sun') txt = 'Closed · opens Monday 10:00 AM';
    else txt = 'Closed · opens tomorrow 10:00 AM';
    statusEl.classList.toggle('is-open', open);
    $('.foot__open').textContent = txt;
    $('.foot__clock').textContent = 'Shillong ' + parts.hour + ':' + parts.minute;
  }
  tickClock();
  setInterval(tickClock, 30000);

  // Highlight today in the hours list (Shillong time)
  (function () {
    var wd = new Intl.DateTimeFormat('en-US', { timeZone: 'Asia/Kolkata', weekday: 'short' }).format(new Date());
    var idx = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(wd);
    var li = $('.hours li[data-d="' + idx + '"]');
    if (li) li.classList.add('is-today');
  })();

  // Reels: play only while on screen
  var reelVids = $$('.reel video');
  if ('IntersectionObserver' in window) {
    var vio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var v = en.target;
        if (en.isIntersecting) { v.preload = 'auto'; var p = v.play(); if (p && p.catch) p.catch(function () {}); }
        else v.pause();
      });
    }, { threshold: .35 });
    reelVids.forEach(function (v) { vio.observe(v); });
  }

  // Rail counter on phones (native swipe)
  var railVp = $('.rail__viewport'), railCur = $('.rail__cur'), railBar = $('.rail__bar i');
  var pieces = $$('.piece');
  function railSet(p) {
    var i = Math.min(pieces.length, Math.max(1, Math.round(p * (pieces.length - 1)) + 1));
    railCur.textContent = (i < 10 ? '0' : '') + i;
    railBar.style.transform = 'scaleX(' + Math.max(.02, p).toFixed(4) + ')';
  }
  railVp.addEventListener('scroll', function () {
    if (innerWidth > 991) return;
    var max = railVp.scrollWidth - railVp.clientWidth;
    if (max > 0) railSet(railVp.scrollLeft / max);
  }, { passive: true });
  railSet(0);
  $$('.yr').forEach(function (y) { y.textContent = new Date().getFullYear(); });

  // Smooth FAQ accordion
  $$('.qa').forEach(function (det) {
    var sum = $('summary', det), body = $('.qa__a', det);
    sum.addEventListener('click', function (e) {
      if (reduced || !window.gsap) return;
      e.preventDefault();
      if (det.open) {
        gsap.to(body, { height: 0, opacity: 0, duration: .5, ease: 'rb', onComplete: function () { det.open = false; body.style.cssText = ''; } });
        det.classList.remove('is-open');
      } else {
        det.open = true;
        det.classList.add('is-open');
        gsap.fromTo(body, { height: 0, opacity: 0 }, { height: 'auto', opacity: 1, duration: .6, ease: 'rb', clearProps: 'height,opacity' });
      }
    });
  });

  // Lookbook strips: hover / focus / tap opens one
  var strips = $$('.strip');
  function openStrip(s) { strips.forEach(function (x) { x.classList.toggle('is-open', x === s); }); }
  strips.forEach(function (s) {
    s.setAttribute('tabindex', '0');
    s.setAttribute('role', 'button');
    s.setAttribute('aria-label', 'Show look: ' + $('figcaption b', s).textContent);
    s.addEventListener('mouseenter', function () { if (innerWidth > 991) openStrip(s); });
    s.addEventListener('focus', function () { openStrip(s); });
    s.addEventListener('click', function () { openStrip(s); });
  });

  // Category band ghost list (italic names inside the pine band)
  var catRows = $$('.cat');
  var ghost = $('.cats__ghost');
  var ghostUl = document.createElement('ul');
  catRows.forEach(function (row) {
    var li = document.createElement('li');
    li.innerHTML = '<div><b>' + $('.cat__name', row).textContent + '</b><small>VIEW PIECES →</small></div>';
    ghostUl.appendChild(li);
  });
  ghost.appendChild(ghostUl);
  var imgsL = $('.cats__imgs--l'), imgsR = $('.cats__imgs--r');
  catRows.forEach(function (row) {
    [['l', imgsL], ['r', imgsR]].forEach(function (pair) {
      var f = document.createElement('figure');
      f.innerHTML = '<img src="' + row.getAttribute('data-' + pair[0]) + '" alt="" loading="lazy" />';
      pair[1].appendChild(f);
    });
  });

  /* ------------------------------------------------------------------
     Motion off / no GSAP → final states and exit
     ------------------------------------------------------------------ */
  if (reduced || !window.gsap || !window.ScrollTrigger) {
    d.classList.add('loaded');
    $$('.vart').forEach(function (v) { var i = $('img', v); if (i) i.classList.add('is-active'); });
    setCat(0);
    return;
  }

  gsap.registerPlugin(ScrollTrigger, CustomEase);
  CustomEase.create('rb', '.22,.85,.3,1');
  ScrollTrigger.config({ ignoreMobileResize: true });

  // Lenis smooth scroll wired to ScrollTrigger
  var lenis = null;
  if (window.Lenis) {
    lenis = new Lenis({ lerp: 0.085, smoothWheel: true, syncTouch: false, wheelMultiplier: 1 });
    window.__lenis = lenis;
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
    gsap.ticker.lagSmoothing(0);
    lenis.stop();
  }
  // Anchor links through Lenis
  $$('a[href^="#"]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var id = a.getAttribute('href');
      var t = id === '#top' ? 0 : $(id);
      if (t === null) return;
      e.preventDefault();
      if (lenis) lenis.scrollTo(t, { duration: 1.6, easing: function (x) { return 1 - Math.pow(1 - x, 4); } });
      else window.scrollTo(0, t === 0 ? 0 : t.offsetTop);
    });
  });

  /* ------------------------------------------------------------------
     Split helpers
     ------------------------------------------------------------------ */
  function splitWords(el) {
    var words = el.textContent.trim().split(/\s+/);
    el.setAttribute('aria-label', el.textContent.trim());
    el.innerHTML = words.map(function (w) { return '<span class="w" aria-hidden="true">' + w + '</span>'; }).join(' ');
    return $$('.w', el);
  }
  function splitLines(el) {
    // tokens preserving <em>
    var tokens = [];
    el.childNodes.forEach(function (n) {
      var it = n.nodeType === 1 && n.tagName === 'EM';
      (n.textContent || '').split(/\s+/).forEach(function (w) { if (w) tokens.push({ w: w, it: it }); });
    });
    el.setAttribute('aria-label', el.textContent.trim());
    el.innerHTML = tokens.map(function (t) { return '<span class="wd" aria-hidden="true">' + (t.it ? '<em>' + t.w + '</em>' : t.w) + '</span>'; }).join(' ');
    var lines = [], last = null;
    $$('.wd', el).forEach(function (s) {
      var top = s.offsetTop;
      if (last === null || Math.abs(top - last) > 4) { lines.push([]); last = top; }
      lines[lines.length - 1].push(s.outerHTML);
    });
    el.innerHTML = lines.map(function (l) { return '<span class="ln" aria-hidden="true"><span>' + l.join(' ') + '</span></span>'; }).join('');
    return $$('.ln > span', el);
  }
  $$('.fl').forEach(function (f) { f.innerHTML = '<span>' + f.textContent + '</span>'; });

  /* ------------------------------------------------------------------
     LOADER → HERO INTRO
     ------------------------------------------------------------------ */
  var cards = $$('.lcard');
  var pops = $$('.pop');
  gsap.set('.hw > span', { yPercent: 105 });
  gsap.set(cards, { zIndex: function (i) { return 10 - i; } });

  function heroIntro() {
    return gsap.timeline({ defaults: { ease: 'rb' } })
      .to('.hw > span', { yPercent: 0, duration: 1.25, stagger: .065 }, 0)
      .fromTo('.hero .eyebrow', { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 1 }, .35)
      .fromTo('.nav__row', { opacity: 0, y: -18 }, { opacity: 1, y: 0, duration: 1 }, .4)
      .fromTo('.dock', { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 1 }, .55)
      .fromTo('.hero__foot', { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 1.1 }, .6)
      .fromTo('.hero__pattern', { scale: 1.08, opacity: 0 }, { scale: 1, opacity: .16, duration: 1.8 }, 0);
  }

  var seen = false;
  try { seen = sessionStorage.getItem('rb_seen') === '1'; sessionStorage.setItem('rb_seen', '1'); } catch (e) {}
  function finishLoad() {
    d.classList.add('loaded');
    if (lenis) lenis.start();
    startPops();
    ScrollTrigger.refresh();
  }
  function runLoader() {
    if (seen) {
      // Repeat visit in this session: quick wipe, no deal
      gsap.set(cards, { opacity: 0 });
      gsap.timeline({ defaults: { ease: 'rb' } })
        .to('.loader__bg', { yPercent: -100, duration: .9, ease: 'expo.inOut' }, .05)
        .add(heroIntro(), .35)
        .add(finishLoad, .6);
      return;
    }
    var tl = gsap.timeline({ defaults: { ease: 'rb' } });
    tl.fromTo('.loader__mark', { yPercent: 120, opacity: 0 }, { yPercent: 0, opacity: .85, duration: .8 }, 0)
      .fromTo(cards[0], { opacity: 0, scale: .5, y: 30 }, { opacity: 1, scale: 1, y: 0, duration: .65 }, .1)
      .fromTo(cards.slice(1), { opacity: 0, y: 0 }, { opacity: 1, y: function (i) { return -(i + 1) * 7; }, x: function (i) { return (i + 1) * 1.5; }, duration: .45, stagger: .06 }, .4)
      .to(cards, { x: function () { return innerWidth * .46; }, y: function () { return innerHeight * .8; }, rotation: function (i) { return 14 + i * 4; }, duration: .7, stagger: .09, ease: 'power2.in' }, '+=.15')
      .to('.loader__mark', { opacity: 0, duration: .3 }, '<.2')
      .to('.loader__bg', { yPercent: -100, duration: 1, ease: 'expo.inOut' }, '-=.45')
      .add(heroIntro(), '-=.55')
      .add(finishLoad, '-=.9');
  }

  var ready = [document.fonts ? document.fonts.ready : Promise.resolve()];
  cards.forEach(function (c) { var im = $('img', c); if (im && im.decode) ready.push(im.decode().catch(function () {})); });
  Promise.race([Promise.all(ready), new Promise(function (r) { setTimeout(r, 1200); })]).then(runLoader);

  /* ------------------------------------------------------------------
     HERO: product pops cycle + scroll parallax
     ------------------------------------------------------------------ */
  var popSets = [
    ['p-10', 'p-30', 'p-06', 'p-24', 'p-03'],
    ['p-09', 'p-38', 'p-07', 'p-17', 'p-29'],
    ['p-02', 'p-28', 'p-23', 'p-26', 'p-31'],
    ['p-21', 'p-32', 'p-05', 'p-20', 'p-11']
  ];
  popSets.forEach(function (set) { set.forEach(function (n) { var i = new Image(); i.src = 'assets/products/' + n + '.webp'; }); });
  var popIndex = 0, popTl = null, heroVisible = true;
  function startPops() {
    if (popTl) return;
    var loop = function () {
      var set = popSets[popIndex % popSets.length];
      pops.forEach(function (p, i) { p.src = 'assets/products/' + set[i] + '.webp'; });
      popIndex++;
      popTl = gsap.timeline({ onComplete: function () { popTl = null; if (heroVisible) loop(); } })
        .fromTo(pops, { scale: 0, rotation: function () { return gsap.utils.random(-16, 16); }, y: 40 },
          { scale: 1, rotation: function () { return gsap.utils.random(-5, 5); }, y: 0, duration: 1, ease: 'back.out(1.6)', stagger: { each: .16, from: 'center' } })
        .to(pops, { y: -8, duration: 1.4, ease: 'sine.inOut', yoyo: true, repeat: 1, stagger: .1 }, '>-.2')
        .to(pops, { scale: 0, rotation: function () { return gsap.utils.random(-12, 12); }, duration: .55, ease: 'power3.in', stagger: { each: .07, from: 'edges' } }, '+=.4');
    };
    loop();
  }
  ScrollTrigger.create({
    trigger: '.hero', start: 'top top', end: 'bottom top',
    onLeave: function () { heroVisible = false; },
    onEnterBack: function () { heroVisible = true; if (!popTl && d.classList.contains('loaded')) startPops(); }
  });
  gsap.to('.hero__word', { yPercent: -22, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
  gsap.to('.hero__pops', { y: function () { return innerHeight * .22; }, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
  gsap.to('.hero__pattern', { yPercent: 8, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
  gsap.to('.hero .eyebrow', { opacity: 0, y: -30, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: '40% top', scrub: true } });

  /* ------------------------------------------------------------------
     ETHOS: card rises + scales, words sharpen, photos drift
     ------------------------------------------------------------------ */
  gsap.fromTo('.ethos__card', { scale: .9, borderRadius: '2rem' }, {
    scale: 1, borderRadius: '1rem', ease: 'none',
    scrollTrigger: { trigger: '.ethos', start: 'top bottom', end: 'top top', scrub: true }
  });
  var ethosWords = splitWords($('.ethos__title'));
  gsap.timeline({ scrollTrigger: { trigger: '.ethos', start: 'top 35%', end: 'bottom bottom', scrub: .6 } })
    .fromTo(ethosWords, { opacity: .12, filter: 'blur(7px)' }, { opacity: 1, filter: 'blur(0px)', stagger: .12, ease: 'none', duration: .6 })
    .to({}, { duration: .5 });
  gsap.fromTo('.ethos .eyebrow', { opacity: 0, y: 16 }, { opacity: 1, y: 0, ease: 'rb', duration: 1, scrollTrigger: { trigger: '.ethos', start: 'top 45%' } });
  $$('.ethos__img').forEach(function (f, i) {
    var dir = [1, -1, -1, 1][i];
    gsap.fromTo(f, { y: 140 * dir, rotation: dir * 3 }, {
      y: -120 * dir, rotation: -dir * 2, ease: 'none',
      scrollTrigger: { trigger: '.ethos', start: 'top bottom', end: 'bottom top', scrub: true }
    });
    gsap.fromTo($('img', f), { scale: 1.25 }, { scale: 1, ease: 'none', scrollTrigger: { trigger: '.ethos', start: 'top bottom', end: 'bottom top', scrub: true } });
  });

  /* ------------------------------------------------------------------
     VALUES: sticky wheel, active word, corner art swaps
     ------------------------------------------------------------------ */
  var vItems = $$('.values__item'), vDesc = $$('.values__desc p'), vArt = $$('.vart');
  var vActive = -1;
  function setValue(i) {
    if (i === vActive) return;
    vActive = i;
    vItems.forEach(function (el, k) { el.classList.toggle('is-active', k === i); });
    vDesc.forEach(function (el, k) { el.classList.toggle('is-active', k === i); });
    vArt.forEach(function (box) { $$('img', box).forEach(function (im, k) { im.classList.toggle('is-active', k === i); }); });
  }
  setValue(0);
  var n = vItems.length;
  gsap.fromTo('.values__list', { y: function () { return vItems[0].offsetHeight * (n - 1) / 2; } }, {
    y: function () { return -vItems[0].offsetHeight * (n - 1) / 2; }, ease: 'none',
    scrollTrigger: {
      trigger: '.values', start: 'top top', end: 'bottom bottom', scrub: .8, invalidateOnRefresh: true,
      onUpdate: function (self) { setValue(Math.round(self.progress * (n - 1))); }
    }
  });
  gsap.fromTo('.values__stage > .label, .values__desc', { opacity: 0 }, { opacity: 1, duration: 1, ease: 'rb', scrollTrigger: { trigger: '.values', start: 'top 60%' } });
  vArt.forEach(function (box, i) {
    gsap.to(box, { y: (i % 2 ? -1 : 1) * 50, ease: 'none', scrollTrigger: { trigger: '.values', start: 'top top', end: 'bottom bottom', scrub: true } });
  });

  /* ------------------------------------------------------------------
     GIANT MARQUEE (scroll-linked)
     ------------------------------------------------------------------ */
  gsap.fromTo('.bigmarq__track', { xPercent: 2 }, { xPercent: -24, ease: 'none', scrollTrigger: { trigger: '.bigmarq', start: 'top bottom', end: 'bottom top', scrub: true } });

  /* ------------------------------------------------------------------
     Desktop vs mobile choreography
     ------------------------------------------------------------------ */
  var mm = gsap.matchMedia();
  var edits = $$('.edit');

  mm.add('(min-width: 992px)', function () {
    // Stacked edit cards: each one settles back as the next slides over it
    edits.forEach(function (card, i) {
      var next = edits[i + 1];
      if (next) {
        gsap.to(card, { scale: .92, ease: 'none', scrollTrigger: { trigger: next, start: 'top bottom', end: 'top top', scrub: true } });
        gsap.to(card.children, { opacity: .35, ease: 'none', scrollTrigger: { trigger: next, start: 'top 60%', end: 'top top', scrub: true } });
      }
      var tl = gsap.timeline({ scrollTrigger: { trigger: card, start: 'top 85%', end: 'top 5%', scrub: .6 } });
      tl.fromTo($('.edit__a', card), { xPercent: -18, opacity: 0, filter: 'blur(8px)' }, { xPercent: 0, opacity: 1, filter: 'blur(0px)', ease: 'none' }, 0)
        .fromTo($('.edit__b', card), { xPercent: 18, opacity: 0, filter: 'blur(8px)' }, { xPercent: 0, opacity: 1, filter: 'blur(0px)', ease: 'none' }, 0)
        .fromTo($('.edit__cut', card), { yPercent: 35, scale: .9 }, { yPercent: 0, scale: 1, ease: 'none' }, .1)
        .fromTo([$('.edit__tags', card), $('.edit__body', card), $('.edit__quote', card)], { opacity: 0, y: 30 }, { opacity: 1, y: 0, stagger: .1, ease: 'none' }, .3);
    });

    // Category band: ghost list tracks the real list; images swap per row
    var list = $('.cats__list'), band = $('.cats__band');
    var bandTick = function () {
      var lr = list.getBoundingClientRect(), br = band.getBoundingClientRect();
      ghostUl.style.transform = 'translate3d(0,' + (lr.top - br.top) + 'px,0)';
      var rowH = br.height || 1;
      var idx = Math.max(0, Math.min(catRows.length - 1, Math.floor((br.top + rowH / 2 - lr.top) / rowH)));
      setCat(idx);
    };
    var bandST = ScrollTrigger.create({
      trigger: '.cats__wrap', start: 'top bottom', end: 'bottom top',
      onToggle: function (self) { if (self.isActive) gsap.ticker.add(bandTick); else gsap.ticker.remove(bandTick); }
    });
    bandTick();

    // Deck: stack → spread in an arc → flip to reveal pieces
    var dcards = $$('.dcard');
    var mid = (dcards.length - 1) / 2;
    gsap.set(dcards, { x: function (i) { return i * 2; }, y: function (i) { return -i * 2.5; }, rotation: function (i) { return (i - mid) * 1.2; }, zIndex: function (i) { return 10 - i; } });
    var spreadX = function () { return $('.deck__cards').offsetWidth * 1.16; };
    gsap.timeline({ scrollTrigger: { trigger: '.deck', start: 'top top', end: 'bottom bottom', scrub: .8, invalidateOnRefresh: true } })
      .fromTo('.deck__t--1', { y: 40, opacity: .2 }, { y: 0, opacity: 1, ease: 'none', duration: .2 }, 0)
      .fromTo('.deck__t--2', { y: -40, opacity: 0 }, { y: 0, opacity: 1, ease: 'none', duration: .25 }, .05)
      .to(dcards, { x: function (i) { return (i - mid) * spreadX(); }, y: function (i) { return Math.abs(i - mid) * 18; }, rotation: function (i) { return (i - mid) * 5; }, ease: 'power2.inOut', duration: .45, stagger: .02 }, .08)
      .to($$('.dcard__in'), { rotationY: 180, ease: 'power2.inOut', duration: .3, stagger: .05 }, .5)
      .to({}, { duration: .1 });

    // Notes parallax + giant type drift
    $$('.note').forEach(function (note) {
      var s = parseFloat(note.getAttribute('data-speed')) || 1;
      gsap.fromTo(note, { y: (s - 1) * 900 }, { y: -(s - 1) * 900, ease: 'none', scrollTrigger: { trigger: '.notes', start: 'top bottom', end: 'bottom top', scrub: true } });
    });
    var gSpans = $$('.notes__giant span');
    gsap.fromTo(gSpans[0], { xPercent: -14 }, { xPercent: 10, ease: 'none', scrollTrigger: { trigger: '.notes', start: 'top bottom', end: 'bottom top', scrub: true } });
    gsap.fromTo(gSpans[2], { xPercent: 14 }, { xPercent: -10, ease: 'none', scrollTrigger: { trigger: '.notes', start: 'top bottom', end: 'bottom top', scrub: true } });

    // THE RAIL: sticky stage, track travels horizontally with lead/tail holds
    var rail = $('.rail'), track = $('.rail__track'), railImgs = $$('.piece__img img');
    var LEAD = .18, TAIL = .22;
    var dist = function () { return Math.max(0, track.scrollWidth - railVp.clientWidth); };
    var centers = [];
    var sizeRail = function () {
      rail.style.height = (innerHeight + dist() * .6 + innerHeight * (LEAD + TAIL)) + 'px';
      centers = pieces.map(function (p) { return p.offsetLeft + p.offsetWidth / 2; });
    };
    sizeRail();
    ScrollTrigger.addEventListener('refreshInit', sizeRail);
    var total = 1 + LEAD + TAIL;
    var railTl = gsap.timeline({
      scrollTrigger: {
        trigger: rail, start: 'top top', end: 'bottom bottom', scrub: .9, invalidateOnRefresh: true,
        onUpdate: function (self) {
          var p = gsap.utils.clamp(0, 1, (self.progress * total - LEAD));
          railBar.style.transform = 'scaleX(' + Math.max(.02, p).toFixed(4) + ')';
          var mid = -gsap.getProperty(track, 'x') + innerWidth / 2, best = 0, bd = 1e9;
          for (var k = 0; k < centers.length; k++) { var dd = Math.abs(centers[k] - mid); if (dd < bd) { bd = dd; best = k; } }
          railCur.textContent = (best < 9 ? '0' : '') + (best + 1);
        }
      }
    });
    // Inner parallax from cached geometry (no layout reads per frame)
    var railPar = function () {
      var x = gsap.getProperty(track, 'x'), vw = innerWidth;
      for (var i = 0; i < railImgs.length; i++) {
        var c = (centers[i] + x) / vw - .5;
        railImgs[i].style.translate = (c * -26).toFixed(1) + 'px 0';
      }
    };
    var railParST = ScrollTrigger.create({ trigger: rail, start: 'top bottom', end: 'bottom top', onToggle: function (s) { if (s.isActive) gsap.ticker.add(railPar); else gsap.ticker.remove(railPar); } });
    // Keyboard: bring a focused piece into view
    pieces.forEach(function (p, i) {
      $('.piece__card', p).addEventListener('focusin', function () {
        if (!lenis) return;
        var prog = gsap.utils.clamp(0, 1, (centers[i] - innerWidth / 2) / Math.max(1, dist()));
        var y = rail.offsetTop + (LEAD + prog) / total * (rail.offsetHeight - innerHeight);
        lenis.scrollTo(y, { duration: .8 });
      });
    });
    railTl.to({}, { duration: LEAD })
      .to(track, { x: function () { return -dist(); }, ease: 'none', duration: 1 })
      .to({}, { duration: TAIL });
    gsap.fromTo('.piece', { y: 90, opacity: 0, rotation: 2 }, { y: 0, opacity: 1, rotation: 0, duration: 1.1, stagger: .05, ease: 'rb', scrollTrigger: { trigger: rail, start: 'top 70%' } });

    // Drag the rail (maps horizontal drag to page scroll)
    var drag = null, moved = false;
    railVp.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || !lenis) return;
      drag = { x: e.clientX, s: lenis.scroll }; moved = false;
      railVp.classList.add('is-drag');
    });
    window.addEventListener('pointermove', function (e) {
      if (!drag) return;
      var dx = e.clientX - drag.x;
      if (Math.abs(dx) > 6) moved = true;
      var ratio = (rail.offsetHeight - innerHeight) / Math.max(1, dist()) / total * 1;
      lenis.scrollTo(drag.s - dx * ratio * 1.2);
    });
    window.addEventListener('pointerup', function () { drag = null; railVp.classList.remove('is-drag'); });
    railVp.addEventListener('click', function (e) { if (moved) { e.preventDefault(); moved = false; } }, true);
    railVp.addEventListener('dragstart', function (e) { e.preventDefault(); });

    // Reels: middle one rides slower
    gsap.fromTo('.reel:nth-child(2) .reel__frame', { y: 80 }, { y: -60, ease: 'none', scrollTrigger: { trigger: '.reels', start: 'top bottom', end: 'bottom top', scrub: true } });
    gsap.fromTo(['.reel:nth-child(1) .reel__frame', '.reel:nth-child(3) .reel__frame'], { y: -30 }, { y: 40, ease: 'none', scrollTrigger: { trigger: '.reels', start: 'top bottom', end: 'bottom top', scrub: true } });

    return function () {
      gsap.ticker.remove(bandTick); bandST.kill(); ghostUl.style.transform = '';
      ScrollTrigger.removeEventListener('refreshInit', sizeRail); rail.style.height = '';
      gsap.ticker.remove(railPar); railParST.kill();
      railImgs.forEach(function (im) { im.style.translate = ''; });
    };
  });

  mm.add('(max-width: 991px)', function () {
    // Phones: cards reveal on enter, no pins
    edits.forEach(function (card) {
      gsap.fromTo(card, { y: 60, opacity: 0 }, { y: 0, opacity: 1, duration: 1, ease: 'rb', scrollTrigger: { trigger: card, start: 'top 90%' } });
      gsap.fromTo($('.edit__cut', card), { yPercent: 18, scale: .92 }, { yPercent: 0, scale: 1, duration: 1.2, ease: 'rb', scrollTrigger: { trigger: card, start: 'top 70%' } });
    });
    $$('.dcard').forEach(function (c, i) {
      ScrollTrigger.create({ trigger: c, start: 'top 75%', once: true, onEnter: function () { setTimeout(function () { c.classList.add('is-flip'); }, i * 120); } });
    });
    gsap.fromTo('.dcard', { y: 50, opacity: 0, rotation: function (i) { return (i % 3 - 1) * 6; } }, { y: 0, opacity: 1, rotation: 0, duration: 1, stagger: .08, ease: 'rb', scrollTrigger: { trigger: '.deck__cards', start: 'top 85%' } });
    $$('.note').forEach(function (note) {
      gsap.fromTo(note, { y: 50, opacity: 0 }, { y: 0, opacity: 1, duration: 1, ease: 'rb', scrollTrigger: { trigger: note, start: 'top 92%' } });
    });
  });

  /* ------------------------------------------------------------------
     Tarot fan: cards deal up into the arc
     ------------------------------------------------------------------ */
  $$('.tarot').forEach(function (t) {
    var w = document.createElement('div');
    w.className = 'tarot-w';
    t.parentNode.insertBefore(w, t);
    w.appendChild(t);
  });
  gsap.fromTo('.tarot-w', { y: 220, opacity: 0, rotation: function (i) { return (i - 1.5) * -10; } }, {
    y: 0, opacity: 1, rotation: 0, duration: 1.2, ease: 'rb', stagger: .09,
    scrollTrigger: { trigger: '.fan', start: 'top 80%' }
  });

  /* ------------------------------------------------------------------
     Category rows rise in
     ------------------------------------------------------------------ */
  catRows.forEach(function (row) {
    gsap.fromTo([$('.cat__name', row), $('.cat__tags', row), $('.cat__dots', row)], { y: 40, opacity: 0 }, {
      y: 0, opacity: 1, duration: 1, stagger: .06, ease: 'rb', scrollTrigger: { trigger: row, start: 'top 92%' }
    });
  });
  gsap.fromTo('.cats__head', { opacity: 0 }, { opacity: 1, duration: 1, ease: 'rb', scrollTrigger: { trigger: '.cats', start: 'top 85%' } });

  /* ------------------------------------------------------------------
     FAQ heading + list
     ------------------------------------------------------------------ */
  gsap.fromTo('.faq .fl > span', { yPercent: 110, rotation: 3 }, { yPercent: 0, rotation: 0, duration: 1.3, stagger: .1, ease: 'rb', scrollTrigger: { trigger: '.faq', start: 'top 75%' } });

  /* ------------------------------------------------------------------
     Rail + reels headings, reels rise
     ------------------------------------------------------------------ */
  gsap.fromTo('.rail__title, .rail__head .label, .rail__meta', { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 1.1, stagger: .08, ease: 'rb', scrollTrigger: { trigger: '.rail', start: 'top 75%' } });
  gsap.fromTo('.reels__title', { yPercent: 40, opacity: 0, letterSpacing: '.06em' }, { yPercent: 0, opacity: 1, letterSpacing: '-.02em', duration: 1.4, ease: 'rb', scrollTrigger: { trigger: '.reels', start: 'top 75%' } });
  gsap.fromTo('.reel', { y: 120, opacity: 0, rotation: function (i) { return (i - 1) * 4; } }, { y: 0, opacity: 1, rotation: 0, duration: 1.3, stagger: .12, ease: 'rb', scrollTrigger: { trigger: '.reels__row', start: 'top 85%' } });

  /* ------------------------------------------------------------------
     Find the shop: title rises, route draws, stops pop in
     ------------------------------------------------------------------ */
  gsap.fromTo('.visit .fl > span', { yPercent: 110 }, { yPercent: 0, duration: 1.3, stagger: .1, ease: 'rb', scrollTrigger: { trigger: '.visit', start: 'top 75%' } });
  (function () {
    var svg = $('.route'), path = $('.route__path');
    var NS = 'http://www.w3.org/2000/svg';
    var defs = document.createElementNS(NS, 'defs'), mask = document.createElementNS(NS, 'mask'), mp = document.createElementNS(NS, 'path');
    mask.setAttribute('id', 'route-mask'); mask.setAttribute('maskUnits', 'userSpaceOnUse');
    mask.setAttribute('x', '-20'); mask.setAttribute('y', '-20'); mask.setAttribute('width', '560'); mask.setAttribute('height', '260');
    mp.setAttribute('d', path.getAttribute('d')); mp.setAttribute('fill', 'none'); mp.setAttribute('stroke', '#fff'); mp.setAttribute('stroke-width', '8'); mp.setAttribute('pathLength', '1');
    mp.style.strokeDasharray = '1'; mp.style.strokeDashoffset = '1';
    mask.appendChild(mp); defs.appendChild(mask); svg.insertBefore(defs, svg.firstChild);
    path.setAttribute('mask', 'url(#route-mask)');
    var stops = $$('.route__stop');
    gsap.set(stops, { opacity: 0, scale: .4, transformOrigin: '50% 50%', transformBox: 'fill-box' });
    gsap.timeline({ scrollTrigger: { trigger: svg, start: 'top 90%', end: 'top 35%', scrub: .8 } })
      .to(stops[0], { opacity: 1, scale: 1, duration: .12 }, 0)
      .to(mp, { strokeDashoffset: 0, ease: 'none', duration: 1 }, 0)
      .to(stops[1], { opacity: 1, scale: 1, duration: .12 }, .5)
      .to(stops[2], { opacity: 1, scale: 1, duration: .14 }, .92);
  })();
  gsap.fromTo('.visit__list > div, .visit__actions', { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 1, stagger: .08, ease: 'rb', scrollTrigger: { trigger: '.visit__right', start: 'top 85%' } });
  gsap.fromTo('.qa', { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 1, stagger: .07, ease: 'rb', scrollTrigger: { trigger: '.faq__list', start: 'top 85%' } });

  /* ------------------------------------------------------------------
     Looks: title lines, strips rise, book bar
     ------------------------------------------------------------------ */
  var looksLines = splitLines($('.looks__title'));
  gsap.fromTo(looksLines, { yPercent: 105 }, { yPercent: 0, duration: 1.2, stagger: .08, ease: 'rb', scrollTrigger: { trigger: '.looks__title', start: 'top 82%' } });
  gsap.fromTo('.strip', { y: 120, opacity: 0 }, { y: 0, opacity: 1, duration: 1.2, stagger: .06, ease: 'rb', scrollTrigger: { trigger: '.strips', start: 'top 85%' } });
  gsap.fromTo('.bookbar', { scaleX: .94, opacity: 0 }, { scaleX: 1, opacity: 1, duration: 1.1, ease: 'rb', scrollTrigger: { trigger: '.bookbar', start: 'top 92%' } });

  /* ------------------------------------------------------------------
     Footer: wordmark letters rise, columns fade
     ------------------------------------------------------------------ */
  gsap.fromTo('.foot__mark span', { yPercent: 70, rotation: function (i) { return i % 2 ? 6 : -6; }, opacity: 0 }, {
    yPercent: 0, rotation: 0, opacity: 1, ease: 'none', stagger: .05,
    scrollTrigger: { trigger: '.foot__mark', start: 'top bottom', end: 'bottom bottom', scrub: .6 }
  });
  gsap.fromTo('.foot__cols > div', { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 1, stagger: .08, ease: 'rb', scrollTrigger: { trigger: '.foot', start: 'top 80%' } });

  /* ------------------------------------------------------------------
     Nav: active link per section (created last, after sticky sections)
     ------------------------------------------------------------------ */
  $$('.nav__links a[href^="#"]').forEach(function (a) {
    var sec = $(a.getAttribute('href'));
    if (!sec) return;
    ScrollTrigger.create({ trigger: sec, start: 'top 50%', end: 'bottom 50%', onToggle: function (s) { a.classList.toggle('is-active', s.isActive); } });
  });
  // Dock hides over the collection cards (their own buttons take over) and the footer
  var dockHide = {};
  function syncDock() { var hide = Object.keys(dockHide).some(function (k) { return dockHide[k]; }); gsap.to('.dock', { y: hide ? 140 : 0, duration: .6, ease: 'rb', overwrite: 'auto' }); }
  [['reels', '.reels__foot', 'top bottom', 'bottom 60%'], ['book', '.bookbar', 'top bottom', 'bottom 70%'], ['notes', '.notes__cards', 'top 60%', 'bottom 80%'], ['visitAct', '.visit__actions', 'top bottom', 'bottom 70%']].forEach(function (z) {
    ScrollTrigger.create({ trigger: z[1], start: z[2], end: z[3], onToggle: function (s) { dockHide[z[0]] = s.isActive; syncDock(); } });
  });
  ScrollTrigger.create({ trigger: '.edits__stack', start: 'top 70%', end: 'bottom 40%', onToggle: function (s) { dockHide.edits = s.isActive; syncDock(); } });
  ScrollTrigger.create({ trigger: '.foot', start: 'top 85%', onToggle: function (s) { dockHide.foot = s.isActive; syncDock(); } });
  // Motion pill (desktop) steps away once the hero is left, like the reference's consent pill
  ScrollTrigger.create({ trigger: '.hero', start: 'top top', end: '60% top', onLeave: function () { $('.pill').classList.add('is-away'); }, onEnterBack: function () { $('.pill').classList.remove('is-away'); } });

  // Nav turns blush while it sits over a dark card
  var darkZones = [];
  darkZones.push({ el: $('.ethos__card') });
  $$('.edit').forEach(function (c) { if (!c.classList.contains('edit--sage')) darkZones.push({ el: c }); });
  var navDark = false;
  function navTick() {
    var y = 34, on = false;
    var topMost = null;
    for (var i = 0; i < darkZones.length; i++) {
      var r = darkZones[i].el.getBoundingClientRect();
      if (r.top <= y && r.bottom >= y) on = true;
    }
    // a light (sage) card stacked above a dark one wins
    var sage = $('.edit--sage').getBoundingClientRect();
    if (sage.top <= y && sage.bottom >= y) on = false;
    if (on !== navDark) { navDark = on; nav.classList.toggle('nav--dark', on); }
  }
  ScrollTrigger.create({ trigger: '.ethos', start: 'top 10%', endTrigger: '.edits__stack', end: 'bottom top', onToggle: function (s) { if (s.isActive) gsap.ticker.add(navTick); else { gsap.ticker.remove(navTick); navDark = false; nav.classList.remove('nav--dark'); } } });

  window.addEventListener('load', function () { ScrollTrigger.refresh(); });

  /* ------------------------------------------------------------------
     helpers referenced above
     ------------------------------------------------------------------ */
  function setCat(i) {
    if (setCat.cur === i) return;
    var prev = setCat.cur;
    setCat.cur = i;
    [imgsL, imgsR].forEach(function (box) {
      $$('figure', box).forEach(function (f, k) {
        f.classList.toggle('is-active', k === i);
        f.classList.toggle('is-out', prev !== undefined && k === prev && k !== i && k < i);
      });
    });
  }
})();
