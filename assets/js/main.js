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
