// Blackout Rugby University: the script every page loads. It keeps the address tidy, runs the ? tooltips, and draws the
// site menu, so changing the menu is an edit to this file and nothing needs rebuilding.

// ---------------------------------------------------------------- the menu: edit here
// Each dropdown is [label, entries]. An entry is a page, [title, address, description], or a group, [heading, [pages]];
// groups show as small headings in the list. The description appears in the preview pane only once a page is pointed at.
var MENU = [
  ['Studies', [
    ['Match engine', [
      ['Discipline', '/studies/discipline.html', 'What each level costs in penalties and wins in turnovers']
    ]],
    ['Players', [
      ['Experience', '/studies/experience.html', 'What each match is worth, how many matches a pop costs and where a player starts']
    ]]
  ]],
  ['Calculators', [
    ['Experience calculator', '/calculators/experience.html', "A player's experience subskill, his next pop and where the coming seasons take him"]
  ]]
];

// /index.html and / serve the same page; keep the tidy one in the address bar.
(function () {
  try {
    var p = location.pathname;
    if (p.slice(-11) === '/index.html') { history.replaceState(null, '', p.slice(0, -10) + location.search + location.hash); }
  } catch (e) {}
})();

// ---------------------------------------------------------------- tooltips on anything with data-tip (the ? buttons, chart marks, icon buttons)
(function () {
  var tip = document.getElementById('tip'), cur = null;
  if (!tip) { return; }
  function show(q) {
    cur = q; tip.textContent = q.getAttribute('data-tip'); tip.classList.add('on');
    var r = q.getBoundingClientRect(), b = tip.getBoundingClientRect();
    var x = Math.max(8, Math.min(r.left + r.width / 2 - b.width / 2, window.innerWidth - b.width - 8));
    var y = r.top - b.height - 8; if (y < 8) { y = r.bottom + 8; }
    tip.style.left = x + 'px'; tip.style.top = y + 'px';
  }
  function hide() { cur = null; tip.classList.remove('on'); }
  document.addEventListener('mouseover', function (e) { var q = e.target.closest && e.target.closest('[data-tip]'); if (q && q !== cur) { show(q); } });
  document.addEventListener('mouseout', function (e) { var q = e.target.closest && e.target.closest('[data-tip]'); if (q) { hide(); } });
  document.addEventListener('focusin', function (e) { var q = e.target.closest && e.target.closest('[data-tip]'); if (q) { show(q); } });
  document.addEventListener('focusout', hide);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { hide(); } });
  window.addEventListener('scroll', hide, true);
  window.addEventListener('resize', hide);
})();

// ---------------------------------------------------------------- the menu: drawing and behaviour
// Hover opens a menu and closes any other; leaving closes it after a short grace; a click pins a hover-opened menu and
// toggles it on touch and from the keyboard; Escape (focus back to the button), a click outside or tabbing out close it;
// arrow keys, Home and End move through the links.
(function () {
  var nav = document.querySelector('nav .in');
  if (!nav) { return; }
  var here = location.pathname.replace(/index\.html$/, '') || '/';
  if (here === '/') { here = '/studies/discipline.html'; }   // the landing page shows the discipline study
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var chev = '<svg class="chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 4.5l3 3 3-3"/></svg>';
  function pages(entries) {           // flatten groups: [{title, href, desc, group}]
    var out = [];
    entries.forEach(function (e) {
      if (Array.isArray(e[1])) { e[1].forEach(function (p) { out.push({ t: p[0], h: p[1], d: p[2], g: e[0] }); }); }
      else { out.push({ t: e[0], h: e[1], d: e[2] }); }
    });
    return out;
  }
  nav.innerHTML = MENU.map(function (menu, mi) {
    var ps = pages(menu[1]), on = false, last = null, list = '';
    ps.forEach(function (p) {
      if (p.g && p.g !== last) { list += '<div class="ddg">' + esc(p.g) + '</div>'; }
      last = p.g;
      var cur = p.h === here; on = on || cur;
      list += '<a href="' + esc(p.h) + '" data-d="' + esc(p.d) + '"' + (cur ? ' class="on" aria-current="page"' : '') + '>' + esc(p.t) + '</a>';
    });
    return '<div class="dd"><button type="button" class="ddb' + (on ? ' on' : '') + '" aria-expanded="false" aria-controls="dd-' + mi + '">' +
      esc(menu[0]) + chev + '</button><div class="ddm" id="dd-' + mi + '"><div class="ddl">' + list + '</div>' +
      '<div class="ddp" aria-hidden="true"><b></b><span></span></div></div></div>';
  }).join('');

  // the preview stays empty until an item is pointed at or focused, follows the pointer and the keyboard focus, and
  // empties again when the menu closes
  function fill(m, a) {
    [].forEach.call(m.querySelectorAll('.ddl a.hl'), function (x) { x.classList.remove('hl'); });
    if (a) { a.classList.add('hl'); }
    m.querySelector('.ddp b').textContent = a ? a.textContent : '';
    m.querySelector('.ddp span').textContent = a ? a.getAttribute('data-d') : '';
  }
  [].forEach.call(nav.querySelectorAll('.ddm'), function (m) {
    m.addEventListener('mouseover', function (e) { var a = e.target.closest('.ddl a'); if (a) { fill(m, a); } });
    m.addEventListener('focusin', function (e) { var a = e.target.closest('.ddl a'); if (a) { fill(m, a); } });
  });

  var dds = [].slice.call(nav.querySelectorAll('.dd')), GRACE = 150;
  function btn(d) { return d.querySelector('.ddb'); }
  function links(d) { return [].slice.call(d.querySelectorAll('.ddm a')); }
  function isOpen(d) { return d.classList.contains('open'); }
  function set(d, o, byHover) {
    clearTimeout(d._t); d.classList.toggle('open', o); d._hover = o && !!byHover;
    btn(d).setAttribute('aria-expanded', o ? 'true' : 'false');
    if (!o) { fill(d.querySelector('.ddm'), null); }
  }
  function closeOthers(keep) { dds.forEach(function (d) { if (d !== keep && isOpen(d)) { set(d, false); } }); }
  dds.forEach(function (d) {
    var b = btn(d), m = d.querySelector('.ddm');
    d.addEventListener('pointerenter', function (e) {
      if (e.pointerType !== 'mouse') { return; }
      clearTimeout(d._t); closeOthers(d); if (!isOpen(d)) { set(d, true, true); }
    });
    d.addEventListener('pointerleave', function (e) {
      if (e.pointerType !== 'mouse' || !d._hover) { return; }
      d._t = setTimeout(function () { set(d, false); }, GRACE);
    });
    b.addEventListener('click', function () {
      if (isOpen(d) && d._hover) { d._hover = false; return; }
      var o = !isOpen(d); closeOthers(d); set(d, o);
    });
    b.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') { return; }
      e.preventDefault(); closeOthers(d); set(d, true);
      var L = links(d); (e.key === 'ArrowDown' ? L[0] : L[L.length - 1]).focus();
    });
    m.addEventListener('keydown', function (e) {
      var L = links(d), i = L.indexOf(document.activeElement), n = L.length;
      var t = e.key === 'ArrowDown' ? L[(i + 1) % n] : e.key === 'ArrowUp' ? L[(i - 1 + n) % n]
            : e.key === 'Home' ? L[0] : e.key === 'End' ? L[n - 1] : null;
      if (t) { e.preventDefault(); t.focus(); }
    });
    d.addEventListener('focusout', function (e) {
      if (isOpen(d) && e.relatedTarget && !d.contains(e.relatedTarget)) { set(d, false); }
    });
  });
  document.addEventListener('pointerdown', function (e) {
    dds.forEach(function (d) { if (isOpen(d) && !d.contains(e.target)) { set(d, false); } });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') { return; }
    dds.forEach(function (d) { if (isOpen(d)) { set(d, false); btn(d).focus(); } });
  });
})();
