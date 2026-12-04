/*
 * RegulaTec by W-IT — interacciones de páginas (Brief Maestro §10 y §12).
 * - Aparición progresiva (respeta prefers-reduced-motion vía CSS).
 * - Ciclo 360°: pasos clicables; el detalle se muestra solo al solicitarlo.
 * - Selector "¿qué necesitas gestionar?": tabs en desktop, acordeón en mobile.
 * - Demo en modal (iframe cargado solo al abrir).
 * - Eventos mínimos de medición: data-track="evento" (+ data-ubicacion) → rtTrack (js/medicion.js).
 */
(function () {
  document.documentElement.classList.remove('no-js');
  function track(evento, params) { if (window.rtTrack) window.rtTrack(evento, params || {}); }

  // Aparición progresiva
  var reveals = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) { reveals.forEach(function (el) { el.classList.add('visible'); }); }
  else {
    var obs = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('visible'); obs.unobserve(e.target); } });
    }, { threshold: 0.06 });
    reveals.forEach(function (el) { obs.observe(el); });
  }

  // Eventos declarativos
  document.addEventListener('click', function (e) {
    var el = e.target.closest ? e.target.closest('[data-track]') : null;
    if (!el) return;
    track(el.getAttribute('data-track'), { ubicacion: el.getAttribute('data-ubicacion') || location.pathname, destino: el.getAttribute('href') || '' });
  });
  // Cualquier enlace a /cotizar cuenta como quote_click aunque no tenga data-track
  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[href^="/cotizar"]') : null;
    if (a && !a.hasAttribute('data-track')) track('quote_click', { ubicacion: location.pathname });
  });
  if (document.body.getAttribute('data-page') === 'confianza') track('trust_view', {});

  // Ciclo 360°
  document.querySelectorAll('[data-cycle]').forEach(function (cyc) {
    var botones = cyc.querySelectorAll('[role="tab"]');
    var panel = document.getElementById(cyc.getAttribute('data-cycle'));
    var plantillas = {};
    document.querySelectorAll('template[data-paso]').forEach(function (t) { plantillas[t.getAttribute('data-paso')] = t; });
    function mostrar(btn, foco) {
      botones.forEach(function (b) { b.setAttribute('aria-selected', b === btn ? 'true' : 'false'); b.tabIndex = b === btn ? 0 : -1; });
      var t = plantillas[btn.getAttribute('data-paso')];
      if (t && panel) { panel.innerHTML = ''; panel.appendChild(t.content.cloneNode(true)); panel.hidden = false; panel.setAttribute('aria-labelledby', btn.id); }
      if (foco) btn.focus();
      track('cycle_step_view', { paso: btn.getAttribute('data-paso') });
    }
    botones.forEach(function (b, i) {
      b.addEventListener('click', function () { mostrar(b); });
      b.addEventListener('keydown', function (e) {
        var n = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : null;
        if (n === null) return;
        e.preventDefault(); mostrar(botones[(n + botones.length) % botones.length], true);
      });
    });
    var inicial = cyc.querySelector('[aria-selected="true"]') || botones[0];
    if (inicial) mostrar(inicial);
  });

  // Selector tabs / acordeón
  document.querySelectorAll('[data-selector]').forEach(function (sel) {
    var tabs = sel.querySelectorAll('[role="tab"]');
    var panels = sel.querySelectorAll('[role="tabpanel"]');
    function activar(id, foco) {
      tabs.forEach(function (t) { var on = t.getAttribute('aria-controls') === id; t.setAttribute('aria-selected', on ? 'true' : 'false'); t.tabIndex = on ? 0 : -1; if (on && foco) t.focus(); });
      panels.forEach(function (p) { p.hidden = window.matchMedia('(min-width:961px)').matches ? p.id !== id : false; });
      track('module_select', { modulo: id });
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { activar(t.getAttribute('aria-controls')); });
      t.addEventListener('keydown', function (e) {
        var n = e.key === 'ArrowDown' ? i + 1 : e.key === 'ArrowUp' ? i - 1 : null;
        if (n === null) return;
        e.preventDefault(); activar(tabs[(n + tabs.length) % tabs.length].getAttribute('aria-controls'), true);
      });
    });
    sel.querySelectorAll('.acc-toggle').forEach(function (b) {
      b.addEventListener('click', function () {
        var p = b.parentElement, abierto = !p.classList.contains('acc-open');
        p.classList.toggle('acc-open', abierto); b.setAttribute('aria-expanded', abierto ? 'true' : 'false');
        if (abierto) track('module_select', { modulo: p.id });
      });
    });
    function ajustar() {
      var desktop = window.matchMedia('(min-width:961px)').matches;
      var actual = sel.querySelector('[role="tab"][aria-selected="true"]') || tabs[0];
      panels.forEach(function (p) { p.hidden = desktop ? p.id !== actual.getAttribute('aria-controls') : false; });
    }
    window.addEventListener('resize', ajustar); ajustar();
  });

  // Demo en modal
  var modal = document.getElementById('demoModal');
  if (modal) {
    var frame = modal.querySelector('iframe'), ultimoFoco = null;
    var abrir = function (e, ruta) {
      if (window.matchMedia('(max-width:640px)').matches) {
        // En mobile la demo se abre como página completa: con ruta, directo al punto; sin ruta, la landing /demo.
        if (ruta && e) { e.preventDefault(); track('demo_open', { origen: location.pathname, ruta: ruta }); location.href = '/demo/app.html' + ruta; }
        return;
      }
      if (e) e.preventDefault();
      ultimoFoco = document.activeElement;
      var src = '/demo/app.html' + (ruta || '');
      if (frame.getAttribute('src') !== src) frame.setAttribute('src', src);
      modal.hidden = false; modal.classList.add('is-open'); document.body.style.overflow = 'hidden';
      modal.querySelector('[data-demo-close]').focus();
      var el = e && e.target && e.target.closest ? e.target.closest('[data-track]') : null;
      if (!el) track('demo_open', { origen: location.pathname, ruta: ruta || '' });
    };
    var cerrar = function () { modal.classList.remove('is-open'); modal.hidden = true; document.body.style.overflow = ''; if (ultimoFoco) ultimoFoco.focus(); };
    // Delegación: también funciona con enlaces insertados después de la carga (ciclo 360°).
    document.addEventListener('click', function (e) {
      var a = e.target.closest ? e.target.closest('[data-demo-open]') : null;
      if (a && !modal.contains(a)) abrir(e, a.getAttribute('data-demo-ruta') || '');
    });
    modal.querySelector('[data-demo-close]').addEventListener('click', cerrar);
    modal.addEventListener('click', function (e) { if (e.target === modal) cerrar(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && modal.classList.contains('is-open')) cerrar(); });
    if (location.hash === '#demo') abrir();
  } else {
    // Sin modal: con ruta profunda se va directo a ese punto de la demo; sin ruta, a la landing /demo.
    document.addEventListener('click', function (e) {
      var a = e.target.closest ? e.target.closest('[data-demo-open]') : null;
      if (!a) return;
      var ruta = a.getAttribute('data-demo-ruta');
      if (!a.hasAttribute('data-track')) track('demo_open', { origen: location.pathname, ruta: ruta || '' });
      if (ruta) { e.preventDefault(); location.href = '/demo/app.html' + ruta; }
    });
  }

  // Banner de cookies (si la página lo tiene)
  var banner = document.getElementById('cookie-banner');
  if (banner) {
    var c = null; try { c = localStorage.getItem('cookieConsent'); } catch (x) {}
    if (!c) setTimeout(function () { banner.classList.add('visible'); }, 800);
    banner.querySelectorAll('[data-consent]').forEach(function (b) {
      b.addEventListener('click', function () { if (window.rtConsent) rtConsent.set(b.getAttribute('data-consent')); banner.classList.remove('visible'); });
    });
  }
})();
