"""
Aplica el menu y el footer globales de RegulaTec by W-IT a las paginas del sitio.

Uso (desde la raiz del repo):  python tools/aplicar_menu.py

- Reemplaza el bloque <nav ...>...</nav> y <footer ...>...</footer> de cada pagina listada
  por la version unica definida aqui (NAV / FOOTER).
- Agrega /css/sitio.css y /js/sitio.js si la pagina aun no los referencia.
- Es idempotente: se puede ejecutar cada vez que cambie el menu.
"""
import pathlib
import re

RAIZ = pathlib.Path(__file__).resolve().parent.parent

PAGINAS = [
    "index.html",
    # Fase 1 — nuevas
    "plataforma-compliance-360.html", "demo/index.html", "canal-denuncias.html", "cotizar.html",
    "como-trabajamos.html", "confianza.html", "recursos.html", "empresa.html",
    # Existentes
    "assessment-tecnolegal.html", "cco-as-a-service-chile.html",
    "compliance-normativo-chile.html", "diagnostico-ley-21719.html", "dpo-as-a-service-chile.html",
    "iso-37001-37301-chile.html", "ley-20393-chile.html", "ley-21719-chile.html",
    "modelo-prevencion-delitos-chile.html", "multas-ley-21719-chile.html",
    "plataforma-proteccion-datos-chile.html", "sistema-cumplimiento-empresas.html",
    "software-compliance-chile.html", "aviso-legal.html", "politica-cookies.html",
    "politica-privacidad.html", "gracias.html", "revocar-consentimiento.html",
    "prevencion-la-ft-chile.html",
]

LOGO = "https://witpublicimages.blob.core.windows.net/public/FOTOSREGULATEC/regulatecLogo.png"
FLECHA = '<svg viewBox="0 0 14 14" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 7h10M8 3l4 4-4 4"/></svg>'
CHEVRON = '<svg viewBox="0 0 10 10"><path d="M1 3l4 4 4-4"/></svg>'

# Arquitectura de información objetivo (Brief Maestro §5). Menú corto:
# Plataforma / Soluciones / Cómo trabajamos / Recursos / Empresa + "Explorar la plataforma" + "Cotizar mi solución".
# Soluciones: solo frentes confirmados (MPD, Protección de datos, Canal de denuncias) + servicios continuos.
NAV = f"""<nav class="rt-nav" aria-label="Menú principal">
  <a href="/" class="nav-brand">
    <img src="{LOGO}" alt="RegulaTec by W-IT" width="140" height="46" />
    <span class="nav-tagline">Plataforma Compliance 360°</span>
  </a>
  <ul class="rt-menu">
    <li>
      <button type="button" aria-expanded="false" aria-haspopup="true">Plataforma{CHEVRON}</button>
      <ul class="rt-sub">
        <li><a href="/plataforma-compliance-360">Compliance 360°<small>Qué es, capacidades y cómo opera</small></a></li>
        <li><a href="/demo">Demo interactiva<small>Explora una empresa ficticia, sin registro</small></a></li>
        <li><a href="/confianza">Confianza y seguridad<small>Información para TI y procurement</small></a></li>
      </ul>
    </li>
    <li>
      <button type="button" aria-expanded="false" aria-haspopup="true">Soluciones{CHEVRON}</button>
      <ul class="rt-sub">
        <li class="rt-sub-label">Frentes disponibles</li>
        <li><a href="/modelo-prevencion-delitos-chile.html">Modelo de Prevención de Delitos<small>Ley 20.393 · delitos económicos</small></a></li>
        <li><a href="/ley-21719-chile.html">Protección de datos personales<small>Ley 21.719</small></a></li>
        <li><a href="/canal-denuncias">Canal de denuncias<small>Flujo por etapas, plazos e identidad reservada</small></a></li>
        <li><hr /></li>
        <li class="rt-sub-label">Servicios continuos</li>
        <li><a href="/dpo-as-a-service-chile">DPO as a Service</a></li>
        <li><a href="/cco-as-a-service-chile">CCO as a Service</a></li>
      </ul>
    </li>
    <li><a href="/como-trabajamos">Cómo trabajamos</a></li>
    <li><a href="/recursos">Recursos</a></li>
    <li><a href="/empresa">Empresa</a></li>
    <li class="rt-menu-cta is-ghost"><a href="/demo" data-demo-open data-track="hero_explore_platform" data-ubicacion="menu_movil">Explorar la plataforma</a></li>
    <li class="rt-menu-cta"><a href="/cotizar" data-track="quote_click" data-ubicacion="menu_movil">Cotizar mi solución</a></li>
  </ul>
  <div class="rt-actions">
    <a href="/demo" class="rt-explore" data-demo-open data-track="hero_explore_platform" data-ubicacion="menu">Explorar la plataforma</a>
    <a href="/cotizar" class="rt-cta" data-track="quote_click" data-ubicacion="menu">Cotizar mi solución{FLECHA}</a>
  </div>
  <button type="button" class="rt-burger" aria-label="Abrir menú" aria-expanded="false"><span></span></button>
</nav>"""

FOOTER = f"""<footer class="rt-footer">
  <div class="rt-footer-grid">
    <div class="rt-footer-brand">
      <img src="{LOGO}" alt="RegulaTec by W-IT" width="92" height="30" loading="lazy" />
      <p>Plataforma Compliance 360°: controles, responsables, evidencia, planes, alertas y reporting, con implementación legal y tecnológica especializada.</p>
    </div>
    <div>
      <h4>Plataforma</h4>
      <ul>
        <li><a href="/plataforma-compliance-360">Compliance 360°</a></li>
        <li><a href="/demo">Demo interactiva</a></li>
        <li><a href="/como-trabajamos">Cómo trabajamos</a></li>
        <li><a href="/confianza">Confianza y seguridad</a></li>
        <li><a href="/cotizar">Cotizar mi solución</a></li>
      </ul>
    </div>
    <div>
      <h4>Soluciones</h4>
      <ul>
        <li><a href="/modelo-prevencion-delitos-chile.html">Modelo de Prevención de Delitos</a></li>
        <li><a href="/ley-21719-chile.html">Protección de datos personales</a></li>
        <li><a href="/canal-denuncias">Canal de denuncias</a></li>
        <li><a href="/dpo-as-a-service-chile">DPO as a Service</a></li>
        <li><a href="/cco-as-a-service-chile">CCO as a Service</a></li>
        <li><a href="/recursos">Recursos</a></li>
        <li><a href="/empresa">Empresa</a></li>
      </ul>
    </div>
    <div>
      <h4>Contacto y legal</h4>
      <ul>
        <li><a href="mailto:ventas@regulatec.cl">ventas@regulatec.cl</a></li>
        <li><a href="tel:+56934530393">+56 9 3453 0393</a></li>
        <li><a href="/politica-privacidad.html">Política de privacidad</a></li>
        <li><a href="/politica-cookies.html">Política de cookies</a></li>
        <li><a href="/aviso-legal.html">Aviso legal</a></li>
        <li><a href="#" data-cookies-config>Gestionar cookies</a></li>
      </ul>
    </div>
  </div>
  <div class="rt-footer-legal">
    <span>© 2026 RegulaTec by W-IT. RegulaTec by W-IT es una marca operada por W-IT Products SpA.</span>
    <span>Santiago, Chile</span>
  </div>
  <div class="mobile-cta" aria-label="Acciones principales">
    <a href="/demo" data-demo-open data-track="hero_explore_platform" data-ubicacion="barra_movil">Explorar</a>
    <a href="/cotizar" data-track="quote_click" data-ubicacion="barra_movil">Cotizar mi solución</a>
  </div>
</footer>"""

RE_NAV = re.compile(r"<nav\b[^>]*>.*?</nav>", re.S)
RE_FOOTER = re.compile(r"<footer\b[^>]*>.*?</footer>", re.S)


def aplicar(ruta: pathlib.Path) -> str:
    html = ruta.read_text(encoding="utf-8")
    original = html
    html, n_nav = RE_NAV.subn(lambda m: NAV, html, count=1)
    html, n_foot = RE_FOOTER.subn(lambda m: FOOTER, html, count=1)
    if n_nav == 0:
        html = re.sub(r"(<body\b[^>]*>)", lambda m: m.group(1) + "\n" + NAV, html, count=1)
    if n_foot == 0:
        html = html.replace("</body>", FOOTER + "\n</body>", 1)
    if "/css/sitio.css" not in html:
        html = html.replace("</head>", '  <link rel="stylesheet" href="/css/sitio.css" />\n</head>', 1)
    if "/js/sitio.js" not in html:
        html = html.replace("</body>", '<script src="/js/sitio.js" defer></script>\n</body>', 1)
    if html != original:
        ruta.write_text(html, encoding="utf-8", newline="")
        return "actualizada"
    return "sin cambios"


if __name__ == "__main__":
    for nombre in PAGINAS:
        ruta = RAIZ / nombre
        print(f"{nombre}: {aplicar(ruta) if ruta.exists() else 'NO EXISTE'}")
