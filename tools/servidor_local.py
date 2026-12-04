"""
Servidor local de vista previa que imita Azure Static Web Apps: sirve /ruta como /ruta.html y
aplica las redirecciones 301 de staticwebapp.config.json. No ejecuta la API (/api/lead).

Uso (desde la raíz del repo):  python tools/servidor_local.py [puerto]
"""
import http.server
import json
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
RUTAS = {r["route"]: r for r in json.loads((RAIZ / "staticwebapp.config.json").read_text(encoding="utf-8"))["routes"] if "redirect" in r}


class Manejador(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(RAIZ), **k)

    def do_GET(self):
        ruta = self.path.split("?")[0].split("#")[0]
        if ruta in RUTAS:
            self.send_response(301)
            self.send_header("Location", RUTAS[ruta]["redirect"])
            self.end_headers()
            return
        destino = RAIZ / ruta.lstrip("/")
        if ruta != "/" and not destino.exists() and (RAIZ / (ruta.lstrip("/") + ".html")).exists():
            self.path = ruta + ".html" + self.path[len(ruta):]
        super().do_GET()


if __name__ == "__main__":
    puerto = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    print(f"http://localhost:{puerto}")
    http.server.ThreadingHTTPServer(("", puerto), Manejador).serve_forever()
