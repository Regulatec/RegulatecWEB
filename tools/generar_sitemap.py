"""
Genera sitemap.xml desde el canonical de cada página indexable (Brief Maestro §11: sitemap coherente con
canonical y robots). Excluye páginas noindex, redirecciones y productos independientes.

Uso (desde la raíz del repo):  python tools/generar_sitemap.py
"""
import datetime
import pathlib
import re

RAIZ = pathlib.Path(__file__).resolve().parent.parent
EXCLUIR = ("CMP/", "plataforma-consentimientos/", "tools/", "olsik.html", "email-boletin-ley21719.html", "gracias.html", "contacto.html")
PRIORIDAD = {"https://www.regulatec.cl/": "1.0", "https://www.regulatec.cl/plataforma-compliance-360": "0.9",
             "https://www.regulatec.cl/demo": "0.9", "https://www.regulatec.cl/cotizar": "0.8"}

urls = {}
for ruta in sorted(RAIZ.rglob("*.html")):
    rel = ruta.relative_to(RAIZ).as_posix()
    if rel.startswith(".") or any(rel.startswith(e) for e in EXCLUIR):
        continue
    html = ruta.read_text(encoding="utf-8")
    if re.search(r'<meta name="robots" content="[^"]*noindex', html):
        continue
    m = re.search(r'<link rel="canonical" href="([^"]+)"', html)
    if not m or "#" in m.group(1):
        continue
    urls[m.group(1)] = datetime.date.fromtimestamp(ruta.stat().st_mtime).isoformat()

lineas = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for url in sorted(urls, key=lambda u: (u != "https://www.regulatec.cl/", u)):
    lineas += ["  <url>", f"    <loc>{url}</loc>", f"    <lastmod>{urls[url]}</lastmod>",
               f"    <priority>{PRIORIDAD.get(url, '0.6')}</priority>", "  </url>"]
lineas.append("</urlset>")
(RAIZ / "sitemap.xml").write_text("\n".join(lineas) + "\n", encoding="utf-8", newline="\n")
print(f"sitemap.xml: {len(urls)} URLs")
