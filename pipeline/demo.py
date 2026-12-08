"""Servidor local do site.

Refaz a previsão a cada 30 min e abre http://127.0.0.1:8080. Com --temporal, usa a porta
8081 e abre direto na reprodução do temporal.
"""

import argparse
import logging
import sys
import threading
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from pipeline import ciclo, temporal

INTERVALO_S = 30 * 60
SITE = ciclo.RAIZ / "web" / "dist"
PREVISOES = {"/previsoes.geojson": ciclo.DESTINO, "/temporal.geojson": temporal.DESTINO}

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
        arquivo = PREVISOES.get(path.split("?")[0])
        return str(arquivo) if arquivo else super().translate_path(path)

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
    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument("--temporal", action="store_true")
    argumentos.add_argument("--sem-navegador", action="store_true")
    opcoes = argumentos.parse_args()

    porta = 8081 if opcoes.temporal else 8080
    if not (SITE / "index.html").exists():
        log.error("Site não compilado. Use: scripts/tarefas.ps1 demo")
        return 1
    try:
        servidor = Servidor(("127.0.0.1", porta), partial(Site, directory=str(SITE)))
    except OSError:
        log.error("A porta %d já está em uso. Feche a outra demo e tente de novo.", porta)
        return 1

    parar = threading.Event()
    temporal.executar()
    rodar_ciclo()
    threading.Thread(target=repetir, args=(parar,), daemon=True).start()
    url = f"http://127.0.0.1:{porta}/" + ("?modo=temporal" if opcoes.temporal else "")
    log.info("Site no ar em %s (Ctrl+C encerra)", url)
    if not opcoes.sem_navegador:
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
