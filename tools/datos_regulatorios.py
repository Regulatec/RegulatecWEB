"""
Fuente central de datos regulatorios de RegulaTec by W-IT (Brief Maestro §4 y §11).

Los datos críticos (fecha de vigencia de la Ley 21.719, ley de postergación, etc.) viven en
tools/regulatorio.json. En el HTML se marcan así:

    <span data-reg="ley21719.vigencia">15 de octubre de 2027</span>

Uso (desde la raíz del repo):
    python tools/datos_regulatorios.py --sincronizar   # escribe el valor central en todas las marcas
    python tools/datos_regulatorios.py --verificar     # falla (exit 1) si alguna marca no coincide o no existe la clave

Así un cambio se publica una sola vez y se propaga a todas las páginas, y el texto queda en el HTML
estático (indexable), sin depender de JavaScript. La demo (demo/data.js) lee la fecha ISO desde
el mismo valor mediante la marca // data-reg:ley21719.vigencia_iso.
"""
import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DATOS = json.loads((RAIZ / "tools" / "regulatorio.json").read_text(encoding="utf-8"))["valores"]

EXCLUIR = ("CMP/", "plataforma-consentimientos/", "olsik.html", "tools/")
RE_MARCA = re.compile(r'(<span\b[^>]*\bdata-reg="([^"]+)"[^>]*>)(.*?)(</span>)', re.S)
# En JS: 'AAAA-MM-DD' // data-reg:clave
RE_JS = re.compile(r"'([^']*)'(\s*//\s*data-reg:([\w.]+))")


def archivos():
    for ruta in sorted(RAIZ.rglob("*")):
        rel = ruta.relative_to(RAIZ).as_posix()
        if ruta.suffix not in (".html", ".js") or rel.startswith(".") or any(rel.startswith(e) for e in EXCLUIR):
            continue
        yield ruta, rel


def procesar(escribir):
    errores, cambios = [], 0
    for ruta, rel in archivos():
        txt = ruta.read_text(encoding="utf-8")
        nuevo = txt

        def rep_html(m):
            clave = m.group(2)
            if clave not in DATOS:
                errores.append(f"{rel}: clave desconocida '{clave}'")
                return m.group(0)
            if m.group(3) != DATOS[clave]:
                errores.append(f"{rel}: '{clave}' = '{m.group(3)}' (central: '{DATOS[clave]}')")
            return m.group(1) + DATOS[clave] + m.group(4)

        def rep_js(m):
            clave = m.group(3)
            if clave not in DATOS:
                errores.append(f"{rel}: clave desconocida '{clave}'")
                return m.group(0)
            if m.group(1) != DATOS[clave]:
                errores.append(f"{rel}: '{clave}' = '{m.group(1)}' (central: '{DATOS[clave]}')")
            return "'" + DATOS[clave] + "'" + m.group(2)

        nuevo = RE_MARCA.sub(rep_html, nuevo)
        nuevo = RE_JS.sub(rep_js, nuevo)
        if escribir and nuevo != txt:
            ruta.write_text(nuevo, encoding="utf-8", newline="")
            cambios += 1
    return errores, cambios


if __name__ == "__main__":
    if "--sincronizar" in sys.argv:
        errores, cambios = procesar(True)
        desconocidas = [e for e in errores if "desconocida" in e]
        print(f"Archivos actualizados: {cambios}")
        for e in desconocidas:
            print("ERROR", e)
        sys.exit(1 if desconocidas else 0)
    errores, _ = procesar(False)
    for e in errores:
        print("ERROR", e)
    print("OK: datos regulatorios sincronizados" if not errores else f"{len(errores)} diferencia(s)")
    sys.exit(1 if errores else 0)
