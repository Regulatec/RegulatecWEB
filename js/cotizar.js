/*
 * Formulario "Cotizar mi solución" (Brief Maestro §8 y §12).
 * Envío server-side a /api/lead (nunca mailto:). Registra fuente/UTM, página y frente de interés.
 * Eventos: quote_form_start, quote_form_submit (+ form_submit_error).
 */
(function () {
  var form = document.getElementById('quoteForm');
  if (!form) return;
  var btn = document.getElementById('q-submit');
  var errorBox = document.getElementById('q-error');
  var inicio = Date.now(), iniciado = false;
  var origen = (location.search.match(/[?&]origen=([\w-]+)/) || [])[1] || '';
  function track(e, p) { if (window.rtTrack) window.rtTrack(e, p || {}); }
  function val(id) { var el = document.getElementById(id); return el ? el.value.trim() : ''; }
  function texto(id) { var el = document.getElementById(id); return el ? el.textContent.replace(/\s+/g, ' ').trim() : ''; }

  form.addEventListener('focusin', function () {
    if (iniciado) return; iniciado = true;
    track('quote_form_start', { origen: origen });
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    errorBox.style.display = 'none';
    if (!form.checkValidity()) { form.reportValidity(); return; }
    var necesidades = Array.prototype.map.call(form.querySelectorAll('input[name="necesidad"]:checked'), function (c) { return c.value; });
    var atrib = window.rtAtribucion ? window.rtAtribucion() : {};
    var consent = document.getElementById('q-consent');
    var datos = {
      contacto: val('q-nombre'), organizacion: val('q-empresa'), email: val('q-email'),
      cargo: val('q-cargo'), frente_interes: necesidades.join(', '), necesidades: necesidades.join(', '),
      tamano_organizacion: val('q-tamano'), comentario: val('q-comentario'), telefono: '',
      tipo_solicitud: 'cotizacion',
      consentimiento_respuesta: consent.checked, consentimiento_marketing: false,
      version_texto_consentimiento: consent.getAttribute('data-version'),
      texto_consentimiento_respuesta: texto('q-consent-label'), texto_consentimiento_marketing: '',
      fuente: 'web', canal: 'formulario_cotizar' + (origen ? '_' + origen : ''),
      pagina_origen: location.pathname + (origen ? '?origen=' + origen : ''),
      utm_source: atrib.utm_source || '', utm_medium: atrib.utm_medium || '', utm_campaign: atrib.utm_campaign || '',
      utm_content: atrib.utm_content || '', utm_term: atrib.utm_term || '', referrer: atrib.referrer || '',
      pagina_entrada: atrib.pagina_entrada || '',
      website: val('q-website'), ms_en_formulario: Date.now() - inicio
    };
    btn.disabled = true; btn.textContent = 'Enviando…';
    fetch('/api/lead', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(datos) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok, status: r.status, j: j }; }); })
      .then(function (res) {
        if (!res.ok || !res.j.ok) throw res;
        track('quote_form_submit', { necesidades: datos.necesidades, tamano: datos.tamano_organizacion, origen: origen });
        try { sessionStorage.setItem('rtLeadEnviado', '1'); } catch (x) {}
        window.location.href = '/gracias.html';
      })
      .catch(function (res) {
        track('form_submit_error', { formulario: 'cotizar', estado: (res && res.status) || 'red' });
        btn.disabled = false; btn.textContent = 'Enviar solicitud de cotización';
        errorBox.innerHTML = (res && res.status === 429 ? 'Recibimos varias solicitudes seguidas. Espera unos minutos e inténtalo de nuevo.' : 'No pudimos enviar tu solicitud. Inténtalo de nuevo') +
          ' o escríbenos a <a href="mailto:ventas@regulatec.cl">ventas@regulatec.cl</a>.';
        errorBox.style.display = 'block';
      });
  });
})();
