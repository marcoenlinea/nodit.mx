// Comportamiento del sitio de vista previa de Nodit
(function () {
  var body = document.body;
  var state = { perfil: body.getAttribute('data-perfil') || 'empresa', sent: false, menu: false };

  function render() {
    var flags = {
      isEmpresa: state.perfil === 'empresa',
      isResico: state.perfil === 'resico',
      isDeportista: state.perfil === 'deportista',
      sent: state.sent,
      notSent: !state.sent,
      menuOpen: state.menu,
      menuClosed: !state.menu
    };
    document.querySelectorAll('[data-if]').forEach(function (el) {
      el.hidden = !flags[el.getAttribute('data-if')];
    });
    document.querySelectorAll('[aria-expanded]').forEach(function (el) {
      el.setAttribute('aria-expanded', state.menu ? 'true' : 'false');
    });
  }

  var actions = {
    toggleMenu: function () { state.menu = !state.menu; },
    closeMenu: function () { state.menu = false; },
    pickEmpresa: function () { state.perfil = 'empresa'; },
    pickResico: function () { state.perfil = 'resico'; },
    pickDeportista: function () { state.perfil = 'deportista'; },
    submit: function () { state.sent = true; },
    reset: function () { state.sent = false; }
  };

  document.addEventListener('click', function (e) {
    var el = e.target.closest('[data-act]');
    if (!el) return;
    var fn = actions[el.getAttribute('data-act')];
    if (fn) { fn(); render(); }
  });

  render();

  // ---------- Modo revisión: etiquetas por sección ----------
  var page = body.getAttribute('data-page') || '';
  var labels = [];
  var n = 0;
  document.querySelectorAll('section').forEach(function (sec) {
    if (sec.closest('header, footer') || sec.parentElement.closest('section')) return;
    n += 1;
    sec.classList.add('rv-sec');
    var tag = document.createElement('span');
    tag.className = 'rv-tag';
    tag.textContent = page + ' · S' + n;
    sec.insertBefore(tag, sec.firstChild);
    labels.push(tag);
  });
  var foot = document.querySelector('footer');
  if (foot) {
    foot.classList.add('rv-sec');
    var ft = document.createElement('span');
    ft.className = 'rv-tag';
    ft.textContent = page + ' · Pie de página';
    foot.insertBefore(ft, foot.firstChild);
    labels.push(ft);
  }

  var bar = document.createElement('div');
  bar.className = 'rv-bar';
  bar.innerHTML = '<span class="rv-long">Vista previa para revisión · no es el sitio final</span><span class="rv-short">Vista previa</span><button type="button">Ocultar etiquetas</button>';
  body.appendChild(bar);
  var shown = true;
  try { shown = localStorage.getItem('nodit-rv-labels') !== 'off'; } catch (err) {}
  function applyLabels() {
    body.classList.toggle('rv-off', !shown);
    bar.querySelector('button').textContent = shown ? 'Ocultar etiquetas' : 'Mostrar etiquetas';
  }
  bar.querySelector('button').addEventListener('click', function () {
    shown = !shown;
    try { localStorage.setItem('nodit-rv-labels', shown ? 'on' : 'off'); } catch (err) {}
    applyLabels();
  });
  applyLabels();
})();
