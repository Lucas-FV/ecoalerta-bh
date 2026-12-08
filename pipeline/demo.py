"""Demo local: roda o ciclo a cada 30 min e serve o site em http://127.0.0.1:8080."""

import logging
import sys
import threading
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from pipeline import ciclo

ENDERECO = ("127.0.0.1", 8080)
INTERVALO_S = 30 * 60
SITE = ciclo.RAIZ / "web" / "dist"

log = logging.getLogger("ecoalerta.demo")


class Servidor(ThreadingHTTPServer):
    # No Windows, reutilizar a porta deixaria duas demos abertas ao mesmo tempo.
    allow_reuse_address = sys.platform != "win32"


class Site(SimpleHTTPRequestHandler):
    extensions_map = SimpleHTTPRequestHandler.extensions_map | {
        ".js": "text/javascript",
        ".geojson": "application/geo+json",
    }

    def translate_path(self, path: str) -> str:
        if path.split("?")[0] == "/previsoes.geojson":
            return str(ciclo.DESTINO)
        return super().translate_path(path)

    def log_message(self, *_args) -> None:
        """Sem registro de acessos (RNF11)."""


def rodar_ciclo() -> None:
    try:
        ciclo.executar()
    except Exception:
        # O arquivo anterior envelhece e o site passa a mostrar "Dados indisponíveis".
        log.exception("Ciclo falhou")


def repetir(parar: threading.Event) -> None:
    while not parar.wait(INTERVALO_S):
        rodar_ciclo()


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    if not (SITE / "index.html").exists():
        log.error("Site não compilado. Use: scripts/tarefas.ps1 demo")
        return 1
    try:
        servidor = Servidor(ENDERECO, partial(Site, directory=str(SITE)))
    except OSError:
        log.error("A porta %d já está em uso. Feche a outra demo e tente de novo.", ENDERECO[1])
        return 1

    rodar_ciclo()
    parar = threading.Event()
    threading.Thread(target=repetir, args=(parar,), daemon=True).start()
    url = f"http://{ENDERECO[0]}:{ENDERECO[1]}"
    log.info("Demo no ar em %s (Ctrl+C encerra)", url)
    if "--sem-navegador" not in sys.argv:
        webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        parar.set()
        servidor.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
