// Two small jobs: the "Jump world" button (remembers the choice on this
// phone or computer) and the "–" button that folds a window on guide pages.
(function () {
  'use strict';
  var root = document.documentElement;
  var here = document.currentScript.src;
  var names = { sunset: 'Neon', bright: 'Pop', night: 'Monsoon' };
  var top = { sunset: '#2b1273', bright: '#ffdc2e', night: '#06605a' };
  var order = Object.keys(names);

  function show(color) {
    root.setAttribute('data-color', color);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', top[color]);
    document.querySelectorAll('.color-btn').forEach(function (b) {
      b.setAttribute('aria-label', 'Jump world. Now: ' + names[color]);
    });
  }

  show(names[root.getAttribute('data-color')] ? root.getAttribute('data-color') : 'sunset');

  // Three ink slices cover the page, the world changes behind them, they leave.
  function jump(change) {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { change(); return; }
    var old = document.querySelector('.jump');
    if (old) old.remove();
    var j = document.createElement('div');
    j.className = 'jump';
    j.innerHTML = '<b></b><b></b><b></b>';
    document.body.appendChild(j);
    setTimeout(change, 330);
    setTimeout(function () { j.remove(); }, 800);
  }

  document.addEventListener('click', function (event) {
    var btn = event.target.closest('.color-btn');
    if (btn) {
      var next = order[(order.indexOf(root.getAttribute('data-color')) + 1) % order.length];
      jump(function () { show(next); });
      try { localStorage.setItem('uk-world', next); } catch (e) {}
      return;
    }
    // The boat game is fetched only when someone wants to play.
    if (event.target.closest('.play-btn')) {
      if (window.ukBoat) { window.ukBoat.toggle(); return; }
      var s = document.createElement('script');
      s.src = here.replace('theme.js', 'game.js');
      s.onload = function () { window.ukBoat.toggle(); };
      document.head.appendChild(s);
      return;
    }
    var fold = event.target.closest('.fold');
    if (fold) {
      var shut = fold.closest('.card, .prompt').classList.toggle('is-folded');
      fold.setAttribute('aria-expanded', String(!shut));
    }
  });

  document.querySelectorAll('.guide .card:not(.style-card):not(a), .guide .prompt').forEach(function (win) {
    var bar = win.querySelector(':scope > .prompt-head');
    var label = win.querySelector(':scope > .label:first-child:not(.keyword)');
    if (!bar && !label) return;
    if (!bar) {
      bar = document.createElement('div');
      win.insertBefore(bar, label);
      bar.appendChild(label);
    }
    bar.className = 'bar';
    var fold = document.createElement('button');
    fold.type = 'button';
    fold.className = 'fold';
    fold.setAttribute('aria-expanded', 'true');
    fold.setAttribute('aria-label', 'Fold or open: ' + bar.querySelector('.label').textContent.trim());
    bar.appendChild(fold);

    // Very long prompts show only the first lines. Copy still takes all of it.
    var text = win.querySelector(':scope > .prompt-text');
    if (text && text.offsetHeight > 520) {
      win.classList.add('is-short');
      var all = document.createElement('button');
      all.type = 'button';
      all.className = 'show-all';
      all.textContent = 'Show all';
      all.addEventListener('click', function () {
        all.textContent = win.classList.toggle('is-short') ? 'Show all' : 'Show less';
      });
      win.appendChild(all);
    }
  });
})();
