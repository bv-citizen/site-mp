// Мобільне меню та рік у футері
(function () {
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') {
        nav.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
      }
    });
  }
  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();
})();

// «Впливай»: карта областей — підсвічування області й відповідного чипа
(function () {
  var map = document.querySelector('.vp-map');
  if (!map) return;
  var svg = map.querySelector('svg');
  var chips = document.querySelectorAll('.vp-chips li[data-region]');
  var label = document.createElement('span');
  label.className = 'vp-map-label';
  label.setAttribute('aria-hidden', 'true');
  map.appendChild(label);
  var current = null;

  function find(id) {
    return {
      region: svg.querySelector('.vp-map-region[data-region="' + id + '"]'),
      chip: document.querySelector('.vp-chips li[data-region="' + id + '"]')
    };
  }
  function on(id) {
    if (current === id) return;
    off();
    var el = find(id);
    if (!el.region) return;
    current = id;
    el.region.parentNode.appendChild(el.region); // поверх сусідів
    el.region.classList.add('is-hot');
    if (el.chip) el.chip.classList.add('is-hot');
    var b = el.region.getBBox(), k = svg.clientWidth / svg.viewBox.baseVal.width;
    label.textContent = el.chip ? el.chip.textContent : '';
    label.style.left = (b.x + b.width / 2) * k + 'px';
    label.style.top = b.y * k + 'px';
    label.classList.add('is-on');
  }
  function off() {
    if (!current) return;
    var el = find(current);
    el.region.classList.remove('is-hot');
    if (el.chip) el.chip.classList.remove('is-hot');
    label.classList.remove('is-on');
    current = null;
  }

  svg.addEventListener('pointerover', function (e) {
    var r = e.target.closest('.vp-map-region.is-active');
    if (r) on(r.getAttribute('data-region')); else off();
  });
  svg.addEventListener('pointerleave', off);
  svg.addEventListener('click', function (e) {
    var r = e.target.closest('.vp-map-region.is-active');
    if (r) on(r.getAttribute('data-region')); else off();
  });
  Array.prototype.forEach.call(chips, function (c) {
    c.addEventListener('pointerenter', function () { on(c.getAttribute('data-region')); });
    c.addEventListener('pointerleave', off);
    c.addEventListener('click', function () { on(c.getAttribute('data-region')); });
  });
})();

// «Впливай»: рухомий логотип — літери «а» пливуть стрічкою від «в» до «й»
(function () {
  var svg = document.querySelector('.vp-flow');
  if (!svg || !window.requestAnimationFrame || !window.IntersectionObserver) return;
  var STEP = 1000;   // мс, за які літера переходить на місце наступної
  var WAVE = 7;      // висота хвилі в одиницях viewBox
  var nums = function (s) { return s.match(/-?[\d.]+/g).map(Number); };

  // порядок у розмітці зворотний: остання «а» намальована першою
  var letters = [].slice.call(svg.querySelectorAll('.vp-flow-a')).reverse();
  var stops = letters.map(function (el) { return nums(el.getAttribute('transform')); });
  stops.unshift(nums(svg.getAttribute('data-from')));
  stops.push(nums(svg.getAttribute('data-to')));
  var last = stops.length - 1;
  // ще одна «а», схована під «в»: виринає, коли остання заходить під «й»
  var extra = letters[0].cloneNode(true);
  letters[0].parentNode.insertBefore(extra, letters[0].nextSibling);
  letters.unshift(extra);
  var ends = [].slice.call(svg.children).filter(function (el) { return el.tagName === 'path'; }).map(function (el) {
    var p = nums(el.getAttribute('transform'));
    return { el: el, x: p[0], y: p[1] };
  });

  // точка стрічки між сусідніми місцями (сплайн Катмулла — Рома): x, y, кут
  function at(u) {
    var i = Math.min(Math.floor(u), last - 1), t = u - i;
    var a = stops[Math.max(i - 1, 0)], b = stops[i], c = stops[i + 1], d = stops[Math.min(i + 2, last)];
    return b.map(function (_, k) {
      return b[k] + t / 2 * (c[k] - a[k] + t * (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k] + t * (3 * (b[k] - c[k]) + d[k] - a[k])));
    });
  }
  function draw(time) {
    var phase = time / STEP % 1;
    var amp = WAVE * Math.min(time / 1500, 1);
    var wave = function (x) { return amp * Math.sin(x / 150 - time / 650); };
    letters.forEach(function (el, i) {
      var u = i + phase, p = at(u);
      // біля «в» літера виростає, біля «й» ховається
      var s = Math.min(1, 0.72 + u * 0.7, 0.72 + (last - u) * 0.7);
      el.setAttribute('transform', 'translate(' + p[0].toFixed(1) + ' ' + (p[1] + wave(p[0])).toFixed(1) + ') rotate(' + p[2].toFixed(1) + ') scale(' + s.toFixed(3) + ')');
    });
    ends.forEach(function (e) {
      e.el.setAttribute('transform', 'translate(' + e.x + ' ' + (e.y + wave(e.x)).toFixed(1) + ')');
    });
  }

  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var visible = false, paused = reduce.matches, raf = 0, prev = 0, time = 0;
  function frame(now) {
    time += Math.max(0, Math.min(now - prev, 100));
    prev = now;
    draw(time);
    raf = requestAnimationFrame(frame);
  }
  function update() {
    cancelAnimationFrame(raf);
    if (visible && !paused) { prev = performance.now(); raf = requestAnimationFrame(frame); }
  }

  // клік або Enter на логотипі зупиняє й запускає рух
  var btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'vp-flow-btn';
  function label() {
    btn.title = paused ? 'Запустити рух' : 'Зупинити рух';
    btn.setAttribute('aria-label', btn.title + ' логотипа');
  }
  svg.parentNode.insertBefore(btn, svg);
  btn.appendChild(svg);
  btn.addEventListener('click', function () { paused = !paused; label(); update(); });
  label();
  if (reduce.addEventListener) reduce.addEventListener('change', function () { paused = reduce.matches; label(); update(); });
  new IntersectionObserver(function (es) { visible = es[es.length - 1].isIntersecting; update(); }).observe(btn);
})();
