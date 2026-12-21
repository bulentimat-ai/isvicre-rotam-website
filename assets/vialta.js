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
    var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    gallery.querySelectorAll('[data-dir]').forEach(function (btn) {
      btn.hidden = false;
      btn.addEventListener('click', function () {
        var item = track.querySelector('li');
        var step = item ? item.getBoundingClientRect().width + 24 : 260;
        track.scrollBy({ left: step * Number(btn.getAttribute('data-dir')), behavior: reduce ? 'auto' : 'smooth' });
      });
    });
  });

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
