"""Modo demonstração: reproduz o temporal de 09/01/2022 com dados reais do Open-Meteo.

A resposta da API de previsões históricas está em ecoalerta/dados/ e cobre 06 a 10/01/2022.
A chuva "prevista" vem de rodadas que podem ser posteriores ao instante reproduzido: serve
para mostrar a interface, não para medir o acerto das regras.
"""

import json
from datetime import datetime

from ecoalerta.config import Config, carregar_config
from pipeline.ciclo import BRASILIA, RAIZ, montar, publicar
from pipeline.open_meteo import interpretar

DADOS = RAIZ / "ecoalerta" / "dados" / "temporal-2022-01-09.json"
INSTANTE = datetime(2022, 1, 9, 18, tzinfo=BRASILIA)
# Arquivo próprio: a demonstração nunca sobrescreve a previsão real.
DESTINO = RAIZ / "data" / "publicado" / "temporal.geojson"


def gerar(config: Config) -> dict:
    series = interpretar(json.loads(DADOS.read_text(encoding="utf-8")))
    return montar(series, INSTANTE, config) | {"demonstracao": True}


def executar() -> None:
    publicar(gerar(carregar_config()), DESTINO)


if __name__ == "__main__":
    executar()
