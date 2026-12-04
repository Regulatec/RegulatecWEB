"""
Claim Gate de RegulaTec by W-IT (Brief Maestro §14 y §15): búsqueda global de claims críticos
antes de cada despliegue.

Uso (desde la raíz del repo):
    python tools/claim_gate.py            # informa ERROR y REVISAR; exit 1 si hay algún ERROR
    python tools/claim_gate.py --estricto # exit 1 también si hay REVISAR

ERROR   = claim prohibido por el Claim Gate (eliminar o reescribir antes de publicar).
REVISAR = claim que requiere validación (Producto / Legal / W-IT) o dato regulatorio que debe
          venir de la fuente central (tools/regulatorio.json).

Se ignoran los comentarios HTML (<!-- -->) y los comentarios de línea JS, porque documentan
decisiones y no se publican. Quedan fuera los productos independientes (CMP/, plataforma-consentimientos/,
olsik.html) y las herramientas internas (tools/).
"""
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
EXCLUIR = ("CMP/", "plataforma-consentimientos/", "olsik.html", "tools/", "api/", "backend/", "node_modules/")

I = re.I
REGLAS = [
    # --- ERROR: prohibidos ---
    ("ERROR", r"reutiliza\w*\s+entre\s+(normas|marcos|regulaciones)|crosswalk", "Controles reutilizables entre normas: no existe crosswalk confirmado (§3, §14)."),
    ("ERROR", r"diagn[oó]stico\s+(inicial\s+)?(sin\s+costo|gratuito|gratis)|(evaluaci[oó]n|assessment|auditor[ií]a)\s+(inicial\s+)?(sin\s+costo|gratuit[oa]|gratis)|sin\s+costo\s+ni\s+compromiso", "Diagnóstico/evaluación gratuita como CTA o promesa (§1, §14)."),
    ("ERROR", r"sin\s+nuevas\s+licencias|sin\s+licencias\s+adicionales", "\"Sin nuevas licencias\" no sustentado (§14)."),
    ("ERROR", r"sin\s+dependencia\s+de\s+terceros", "\"Sin dependencia de terceros\" no sustentado (§14)."),
    ("ERROR", r"microsoft\s+respalda|respaldad[oa]\s+por\s+microsoft|respaldo\s+de\s+microsoft", "Endorsement de Microsoft no acreditado (§9, §14)."),
    ("ERROR", r"\b(power\s*apps|power\s*bi|sharepoint|power\s*automate|power\s*platform|dataverse)\b", "Arquitectura Microsoft no validada como claim de producto (§9, §14)."),
    ("ERROR", r"\d{1,3}\s*%\s*m[aá]s\s+(econ[oó]mico|barato)", "Benchmark de ahorro no sustentado (§14)."),
    ("ERROR", r"\b24\s*[–-]\s*48\s*horas", "SLA de respuesta no validado (§8)."),
    ("ERROR", r"en\s+(pocos\s+)?minutos|en\s+un\s+clic|con\s+un\s+clic", "Resultado absoluto no respaldado (§4, §14). \"Informe al directorio en un clic\" solo con demo ilustrativa."),
    ("ERROR", r"unbiax", "Referencia a Unbiax (§1)."),
    ("ERROR", r"implementaci[oó]n\s+en\s+\d|\b\d+\s*(a|-|–)\s*\d+\s*(semanas|meses)\b", "Plazos de implementación no modelados (§14)."),
    # --- REVISAR: requieren validación ---
    ("REVISAR", r"tiempo\s+real", "\"Datos en tiempo real\": validar con arquitectura (§14)."),
    ("REVISAR", r"(reporte|informe)s?\b[^.<]{0,60}\b(CMF|UAF|APDP)\b", "Reportes regulatorios específicos: validar entregable (§14)."),
    ("REVISAR", r"solutions\s+partner|partner\s+(de\s+)?microsoft|microsoft\s+partner", "Credencial Microsoft de W-IT: validar vigencia y atribución (§9)."),
    ("REVISAR", r"ISO\s*(27001|9001)", "Certificaciones ISO de W-IT: validar alcance; no extrapolar a RegulaTec (§14)."),
    ("REVISAR", r"(obligatori[oa]|deben?|debe)\s+(designar|nombrar|contar\s+con)\s+(un\s+)?(DPO|delegado)", "Obligatoriedad del DPO: revisión legal (§4)."),
    ("REVISAR", r"(clientes?\s+como|conf[ií]an\s+en\s+nosotros|testimonio)", "Clientes/casos/logos: requieren autorización (§14)."),
]
RE_COMENTARIO_HTML = re.compile(r"<!--.*?-->", re.S)
RE_COMENTARIO_JS = re.compile(r"(?m)^\s*//.*$|/\*.*?\*/", re.S)
RE_REG = re.compile(r'<span\b[^>]*\bdata-reg="[^"]+"[^>]*>.*?</span>', re.S)
FECHAS_CENTRALES = [
    ("REVISAR", r"15\s+de\s+octubre\s+de\s+2027|15/10/2027", "Fecha legal escrita a mano: usar <span data-reg=\"ley21719.vigencia\"> (§11)."),
]


def archivos():
    for ruta in sorted(RAIZ.rglob("*")):
        rel = ruta.relative_to(RAIZ).as_posix()
        if ruta.suffix not in (".html", ".js", ".json") or rel.startswith(".") or any(rel.startswith(e) for e in EXCLUIR):
            continue
        if ruta.name in ("staticwebapp.config.json", "package.json"):
            continue
        yield ruta, rel


def revisar():
    hallazgos = []
    for ruta, rel in archivos():
        txt = ruta.read_text(encoding="utf-8")
        txt = RE_COMENTARIO_HTML.sub(lambda m: "\n" * m.group(0).count("\n"), txt)
        if ruta.suffix == ".js":
            txt = RE_COMENTARIO_JS.sub(lambda m: "\n" * m.group(0).count("\n"), txt)
        sin_marcas = RE_REG.sub(lambda m: " " * len(m.group(0)), txt)
        for nivel, patron, motivo in REGLAS + FECHAS_CENTRALES:
            fuente = sin_marcas if (nivel, patron, motivo) in FECHAS_CENTRALES else txt
            for m in re.finditer(patron, fuente, I):
                linea = fuente.count("\n", 0, m.start()) + 1
                hallazgos.append((nivel, rel, linea, m.group(0).strip(), motivo))
    return hallazgos


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    hallazgos = revisar()
    for nivel, rel, linea, texto, motivo in hallazgos:
        print(f"{nivel:8} {rel}:{linea}  «{texto}»  — {motivo}")
    errores = sum(1 for h in hallazgos if h[0] == "ERROR")
    revisar_n = len(hallazgos) - errores
    print(f"\nClaim Gate: {errores} ERROR · {revisar_n} REVISAR")
    estricto = "--estricto" in sys.argv
    sys.exit(1 if errores or (estricto and revisar_n) else 0)
