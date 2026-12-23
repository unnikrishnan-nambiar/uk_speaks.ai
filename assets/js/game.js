// Jumping boat: a tiny game inside the houseboat picture on the home page.
// Loaded only when someone taps "Play". Tap, Space or the up arrow jumps.
// Everything is drawn at 1 pixel = 3 screen pixels, like the picture.
(function () {
  'use strict';

  var P = 3, H = 58, WATER = 51, BOAT_W = 30;
  var scene = document.querySelector('.scene');
  var button = document.querySelector('.play-btn');
  if (!scene || !button) return;

  var canvas = document.createElement('canvas');
  canvas.className = 'game';
  canvas.setAttribute('role', 'img');
  canvas.setAttribute('aria-label', 'Jumping boat game. Tap or press Space to jump.');
  var say = document.createElement('p');
  say.className = 'game-say';
  say.setAttribute('role', 'status');
  var ctx, W, raf = 0, last = 0, state = 'off', ink = '#000';
  var y, v, speed, things, gap, score, best = 0;
  try { best = +localStorage.getItem('uk-boat') || 0; } catch (e) {}

  function box(x, yy, w, h, c) { ctx.fillStyle = c; ctx.fillRect(Math.round(x), Math.round(yy), w, h); }

  function drawBoat(x, bottom) {
    var top, bot, i, u, half = BOAT_W / 2;
    for (i = 3; i < 27; i++) {                       // thatched roof
      u = (i - half) / 12; top = Math.round(8 - 7 * Math.sqrt(Math.max(0, 1 - u * u * u * u)));
      box(x + i, bottom - 18 + top - 1, 1, 10 - top, ink);
      if (i > 3 && i < 26) box(x + i, bottom - 18 + top, 1, 8 - top, i % 3 ? '#ffb05c' : '#b2643a');
    }
    box(x + 5, bottom - 10, 20, 5, ink); box(x + 6, bottom - 9, 18, 4, '#fff');
    for (i = 8; i < 23; i += 5) box(x + i, bottom - 9, 2, 3, ink);
    for (i = 0; i < BOAT_W; i++) {                   // curved hull
      u = Math.abs((i - half + 0.5) / half); top = Math.round(-5 - 6 * Math.pow(u, 5)); bot = Math.round(-6 * Math.pow(u, 4));
      box(x + i, bottom + top - 1, 1, bot - top + 2, ink);
      if (i > 0 && i < BOAT_W - 1) box(x + i, bottom + top, 1, Math.max(1, bot - top), '#b2643a');
    }
  }

  function drawThing(t) {
    var x = t.x, b = WATER;
    if (t.croc) {                                    // crocodile, looking right at the boat
      box(x, b - 4, 13, 5, ink); box(x + 6, b - 7, 5, 4, ink);
      box(x + 1, b - 3, 11, 3, '#35b36b'); box(x + 7, b - 6, 3, 3, '#35b36b'); box(x + 9, b - 6, 1, 1, '#fff');
      box(x + 8, b - 1, 1, 1, '#fff'); box(x + 10, b - 1, 1, 1, '#fff');
    } else {                                         // rock
      box(x + 1, b - 6, 7, 7, ink); box(x, b - 4, 9, 5, ink);
      box(x + 2, b - 5, 5, 5, '#a9a4b8'); box(x + 1, b - 3, 7, 3, '#a9a4b8'); box(x + 3, b - 5, 2, 1, '#fff');
    }
  }

  function draw() {
    ctx.clearRect(0, 0, W, H);
    things.forEach(drawThing);
    drawBoat(boatX(), WATER + 2 - y);
    var text = 'Score ' + score + '   Best ' + best;
    if (say.dataset.t !== text) { scoreEl.textContent = say.dataset.t = text; }
  }

  var scoreEl = document.createElement('span');
  scoreEl.className = 'game-score';

  function boatX() { return W - BOAT_W - (W > 200 ? 60 : 6); }

  function reset() {
    W = Math.ceil(scene.clientWidth / P);
    canvas.width = W; canvas.height = H;
    canvas.style.width = W * P + 'px';
    ctx = canvas.getContext('2d');
    ink = getComputedStyle(document.documentElement).getPropertyValue('--ink').trim();
    y = 0; v = 0; speed = 72; things = []; gap = 30; score = 0;
  }

  function start() {
    reset();
    state = 'on'; say.textContent = 'Tap to jump!';
    last = 0; cancelAnimationFrame(raf); raf = requestAnimationFrame(tick);
  }

  function jump() {
    if (state === 'over') { if (Date.now() - over > 450) start(); return; }
    if (state === 'on' && y === 0) { v = 132; }
  }

  var over = 0;
  function tick(now) {
    if (state !== 'on') return;
    var dt = Math.min(0.034, last ? (now - last) / 1000 : 0); last = now;
    v -= 335 * dt; y = Math.max(0, y + v * dt); if (y === 0) v = 0;
    speed = Math.min(125, speed + 1.1 * dt);
    gap -= speed * dt;
    if (gap <= 0) {
      things.push({ x: -14, croc: Math.random() < 0.45, done: false });
      gap = 100 + Math.random() * 75 + speed * 0.35;
    }
    var bx = boatX(), hit = false;
    things.forEach(function (t) {
      t.x += speed * dt;
      var w = t.croc ? 13 : 9;
      if (t.x + w > bx + 5 && t.x < bx + BOAT_W - 5 && y < 6) hit = true;
      if (!t.done && t.x > bx + BOAT_W - 5) { t.done = true; score++; if (score === 2) say.textContent = ''; }
    });
    things = things.filter(function (t) { return t.x < W + 4; });
    if (score > best) { best = score; try { localStorage.setItem('uk-boat', best); } catch (e) {} }
    draw();
    if (hit) { state = 'over'; over = Date.now(); say.textContent = 'Bump! You passed ' + score + '. Tap to play again.'; return; }
    raf = requestAnimationFrame(tick);
  }

  function stop() {
    state = 'off'; cancelAnimationFrame(raf);
    scene.classList.remove('is-game'); canvas.remove(); say.remove(); scoreEl.remove();
    button.textContent = 'Play the boat game';
  }

  function toggle() {
    if (state !== 'off') { stop(); return; }
    scene.classList.add('is-game');
    scene.appendChild(canvas); scene.appendChild(scoreEl); scene.appendChild(say);
    button.textContent = 'Stop'; button.blur();
    start();
    scene.scrollIntoView({ block: 'end' });
  }

  scene.addEventListener('pointerdown', function (e) {
    if (state === 'off' || e.target.closest('.play-btn')) return;
    e.preventDefault(); jump();
  });
  document.addEventListener('keydown', function (e) {
    if (state === 'off' || (e.code !== 'Space' && e.code !== 'ArrowUp') || e.target.closest('button, a, summary')) return;
    e.preventDefault(); if (!e.repeat) jump();
  });
  // Pause cleanly when the page is hidden or the phone is turned.
  document.addEventListener('visibilitychange', function () { last = 0; });
  window.addEventListener('resize', function () { if (state !== 'off' && Math.ceil(scene.clientWidth / P) !== W) start(); });
  new MutationObserver(function () { ink = getComputedStyle(document.documentElement).getPropertyValue('--ink').trim(); })
    .observe(document.documentElement, { attributes: true, attributeFilter: ['data-color'] });

  window.ukBoat = { toggle: toggle };
})();
