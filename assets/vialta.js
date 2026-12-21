/* Vialta website: small progressive enhancements. The page works fully without this file. */
(function () {
  var doc = document.documentElement;
  doc.classList.add('js');

  // Header: solid background once the page scrolls past the top of the hero.
  if (document.body.classList.contains('has-hero')) {
    var sentinel = document.createElement('div');
    sentinel.setAttribute('aria-hidden', 'true');
    sentinel.style.cssText = 'position:absolute;top:0;left:0;width:1px;height:80px;pointer-events:none';
    document.body.prepend(sentinel);
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        document.body.classList.toggle('is-scrolled', !entries[0].isIntersecting);
      }).observe(sentinel);
    } else {
      document.body.classList.add('is-scrolled');
    }
  }

  // Reveal sections as they enter the viewport (CSS skips this under prefers-reduced-motion).
  var items = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window && items.length) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add('is-in');
          io.unobserve(e.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('is-in'); });
  }

  // Gallery: previous / next buttons scroll by one screen.
  document.querySelectorAll('[data-gallery]').forEach(function (gallery) {
    var track = gallery.querySelector('.shots');
    gallery.querySelectorAll('[data-dir]').forEach(function (btn) {
      btn.hidden = false;
      btn.addEventListener('click', function () {
        var item = track.querySelector('li');
        var step = item ? item.getBoundingClientRect().width + 24 : 260;
        track.scrollBy({ left: step * Number(btn.getAttribute('data-dir')), behavior: reduce ? 'auto' : 'smooth' });
      });
    });
  });

  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Tabs (Pro tour, season switch): ARIA tabs with arrow keys, Home and End.
  document.querySelectorAll('[data-tabs]').forEach(function (root) {
    var list = root.querySelector('[role="tablist"]');
    var tabs = Array.prototype.slice.call(list.querySelectorAll('[role="tab"]'));
    var panels = tabs.map(function (t) { return document.getElementById(t.getAttribute('aria-controls')); });

    function select(i, focus) {
      tabs.forEach(function (t, j) {
        var on = i === j;
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
        panels[j].hidden = !on;
      });
      if (focus) tabs[i].focus({ preventScroll: true });
      // Keep the chosen chip in view when the tab row scrolls sideways (small screens).
      if (list.scrollWidth > list.clientWidth + 1) {
        var t = tabs[i];
        list.scrollTo({ left: t.offsetLeft - (list.clientWidth - t.offsetWidth) / 2, behavior: reduce ? 'auto' : 'smooth' });
      }
    }

    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(i); });
      t.addEventListener('keydown', function (e) {
        var n = tabs.length, j = null;
        if (e.key === 'ArrowRight' || e.key === 'ArrowDown') j = (i + 1) % n;
        else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') j = (i - 1 + n) % n;
        else if (e.key === 'Home') j = 0;
        else if (e.key === 'End') j = n - 1;
        if (j !== null) { e.preventDefault(); select(j, true); }
      });
    });

    function fromHash() {
      var id = window.location.hash.slice(1);
      for (var j = 0; j < panels.length; j++) if (panels[j].id === id) { select(j); return true; }
      return false;
    }
    var start = 0;
    // The season switch opens on winter from November to April.
    if (root.hasAttribute('data-season')) { var m = new Date().getMonth(); if (m >= 10 || m <= 3) start = 1; }
    if (!fromHash()) select(start);
    // Load every panel's images as the tabs come near, so switching never shows an empty phone.
    var imgs = root.querySelectorAll('img[loading="lazy"]');
    if ('IntersectionObserver' in window && imgs.length) {
      var lio = new IntersectionObserver(function (entries) {
        if (!entries[0].isIntersecting) return;
        lio.disconnect();
        imgs.forEach(function (img) { img.loading = 'eager'; });
      }, { rootMargin: '800px 0px' });
      lio.observe(root);
    }
    window.addEventListener('hashchange', fromHash);
  });

  // Numbers count up once when they come into view.
  var counters = document.querySelectorAll('[data-count]');
  if (!reduce && 'IntersectionObserver' in window && counters.length) {
    var fmt = new Intl.NumberFormat('en-US');
    var cio = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        cio.unobserve(e.target);
        var el = e.target, end = Number(el.getAttribute('data-count')), suffix = el.getAttribute('data-suffix') || '', t0 = 0;
        function step(t) {
          if (!t0) t0 = t;
          var p = Math.min(1, (t - t0) / 1400);
          el.textContent = fmt.format(Math.round(end * (1 - Math.pow(1 - p, 3)))) + suffix;
          if (p < 1) window.requestAnimationFrame(step);
        }
        window.requestAnimationFrame(step);
      });
    }, { threshold: 0.6 });
    counters.forEach(function (el) {
      el.setAttribute('aria-label', el.textContent);
      el.textContent = '0' + (el.getAttribute('data-suffix') || '');
      cio.observe(el);
    });
  }

  // Pointer depth and spotlight: only with a mouse or trackpad, and never under reduced motion.
  if (!reduce && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    document.querySelectorAll('[data-tilt]').forEach(function (el) {
      var raf = 0;
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect();
        var x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
        window.cancelAnimationFrame(raf);
        raf = window.requestAnimationFrame(function () {
          el.classList.add('is-tilting');
          el.style.setProperty('--ry', (x * 10).toFixed(2) + 'deg');
          el.style.setProperty('--rx', (-y * 7).toFixed(2) + 'deg');
        });
      });
      el.addEventListener('pointerleave', function () {
        window.cancelAnimationFrame(raf);
        el.classList.remove('is-tilting');
        el.style.setProperty('--rx', '0deg');
        el.style.setProperty('--ry', '0deg');
      });
    });
    document.querySelectorAll('.tile').forEach(function (el) {
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect();
        el.style.setProperty('--mx', (e.clientX - r.left) + 'px');
        el.style.setProperty('--my', (e.clientY - r.top) + 'px');
      });
    });
  }

  // Close the mobile menu after choosing an in-page link or pressing Escape.
  document.querySelectorAll('details.menu').forEach(function (menu) {
    menu.addEventListener('click', function (e) {
      if (e.target.closest('a')) menu.removeAttribute('open');
    });
    menu.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && menu.open) {
        menu.removeAttribute('open');
        menu.querySelector('summary').focus();
      }
    });
  });
})();
