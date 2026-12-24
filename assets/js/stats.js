// Anonymous counting for the home page: visits, what people see, what they tap.
// No cookies, no names. The numbers go to the owner's GoatCounter account.
// Off until data-code on this script tag holds the account's code
// (the "ukspeaks" in ukspeaks.goatcounter.com). count.js is GoatCounter's own script.
(function () {
  'use strict';
  var me = document.currentScript;
  var code = me.getAttribute('data-code');
  if (!code) return;

  var waiting = [];
  var sent = {};
  window.goatcounter = { no_onload: true, endpoint: 'https://' + code + '.goatcounter.com/count' };

  function send(hit) {
    if (window.goatcounter.count) window.goatcounter.count(hit);
    else waiting.push(hit);
  }
  // Each thing counts once per visit to the page. Names are read by tools/home-stats.py.
  function note(kind, name) {
    var path = 'home-' + kind + ': ' + name;
    if (sent[path]) return;
    sent[path] = true;
    send({ path: path, title: name, event: true });
  }

  // Always "/", because Instagram adds a long code to the end of links.
  send({ path: '/', title: 'Home page' });

  var things = [
    ['.hello', 'Hello'],
    ['.reel-grid a[href*="Df1oz2sx-Qm"]', 'Reel: English'],
    ['.reel-grid a[href*="DhAxSC6R_Jb"]', 'Reel: PIN'],
    ['.reel-grid a[href*="Dfy3qdnSVMq"]', 'Reel: WiFi'],
    ['.reels .follow', 'Follow button'],
    ['.ig-note a', 'See all reels'],
    ['.built', 'Septagon'],
    ['a[href="which-ai/"]', 'Which AI should I use'],
    ['a[href="claude-master/"]', 'Claude Master'],
    ['a[href="guides/"]', 'Find a guide'],
    ['.social a[href*="instagram.com"]', 'Instagram'],
    ['.social a[href*="linkedin.com"]', 'LinkedIn'],
    ['.more', 'More about me'],
    ['.bmc', 'Buy Me a Coffee'],
    ['.foot a', 'Personal Instagram'],
    ['.play-btn', 'Boat game']
  ];

  function nameOf(el) {
    for (var i = 0; i < things.length; i++) if (el.closest(things[i][0])) return things[i][1];
  }

  if ('IntersectionObserver' in window) {
    var eye = new IntersectionObserver(function (seen) {
      seen.forEach(function (s) {
        if (!s.isIntersecting) return;
        note('seen', nameOf(s.target));
        eye.unobserve(s.target);
      });
    }, { threshold: 0.5 });
    things.forEach(function (t) {
      var el = document.querySelector(t[0]);
      if (el) eye.observe(el);
    });
  }

  document.addEventListener('click', function (event) {
    var el = event.target.closest('a, button, summary');
    if (!el) return;
    if (el.matches('.color-btn')) { note('tap', 'Jump world'); return; }
    var name = nameOf(el);
    if (name) note('tap', name);
  }, true);

  var s = document.createElement('script');
  s.async = true;
  s.src = me.src.replace('stats.js', 'count.js');
  s.onload = function () { waiting.splice(0).forEach(send); };
  document.head.appendChild(s);
})();
