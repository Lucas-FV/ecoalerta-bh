"""Ciclo de previsão: coleta a chuva, aplica as regras e publica o GeoJSON."""

import json
import logging
import os
from datetime import UTC, datetime, timedelta, timezone
from functools import cache
from pathlib import Path

from ecoalerta.baseline import VERSAO, indice_3h, indice_atual
from ecoalerta.config import Config, carregar_config
from ecoalerta.explicacao import explicar
from ecoalerta.features import DadosInvalidos, calcular_chuva, suscetibilidade
from ecoalerta.niveis import nivel
from pipeline.open_meteo import SerieChuva, coletar

RAIZ = Path(__file__).resolve().parents[1]
MALHA = RAIZ / "ecoalerta" / "dados" / "malha.geojson"
DESTINO = RAIZ / "data" / "publicado" / "previsoes.geojson"
BRASILIA = timezone(timedelta(hours=-3))
# Grade de consulta sobre BH; o modelo meteorológico tem resolução de ~9 km.
PONTOS = [
    (lat, lon)
    for lat in (-19.78, -19.85, -19.92, -19.99, -20.06)
    for lon in (-44.06, -43.99, -43.92, -43.85)
]

log = logging.getLogger("ecoalerta.ciclo")


@cache
def ler_malha() -> list[dict]:
    return json.loads(MALHA.read_text(encoding="utf-8"))["features"]


def _centro(geometria: dict) -> tuple[float, float]:
    """Centro aproximado (lat, lon); basta para achar o ponto de chuva mais próximo."""
    poligonos = geometria["coordinates"]
    anel = poligonos[0] if geometria["type"] == "Polygon" else poligonos[0][0]
    return sum(p[1] for p in anel) / len(anel), sum(p[0] for p in anel) / len(anel)


def _prever_area(area: dict, series: list[SerieChuva], hora: datetime, config: Config) -> dict:
    lat, lon = _centro(area["geometry"])
    serie = min(series, key=lambda s: (s.latitude - lat) ** 2 + (s.longitude - lon) ** 2)
    chuva = calcular_chuva(serie.horas, hora)
    dados = area["properties"]
    terreno = suscetibilidade(dados["dist_agua_m"], dados["declividade_pct"], dados["altura_rel_m"])
    indice = indice_3h(chuva, terreno, config.baseline)
    return {
        "status": "ok",
        "nivel_atual": nivel(indice_atual(chuva, terreno, config.baseline), config),
        "nivel_3h": nivel(indice, config),
        "probabilidade_3h": round(indice, 3),
        "fatores": explicar(chuva, dados["dist_agua_m"], terreno, config.baseline),
    }


def gerar(agora: datetime, config: Config) -> dict:
    try:
        series = coletar(PONTOS, agora, config.open_meteo)
    except DadosInvalidos as erro:
        log.error("Dados indisponíveis: %s", erro)
        series = []
    return montar(series, agora, config)


def montar(series: list[SerieChuva], agora: datetime, config: Config) -> dict:
    """Aplica as regras a todas as áreas. Sem séries, tudo fica "indisponivel"."""
    hora = agora.astimezone(UTC).replace(minute=0, second=0, microsecond=0)
    features = []
    for area in ler_malha():
        # Ponto de partida seguro: só deixa de ser "indisponivel" com dados válidos (RF19).
        previsao = {
            "status": "indisponivel",
            "nivel_atual": None,
            "nivel_3h": None,
            "probabilidade_3h": None,
            "fatores": [],
        }
        if series:
            try:
                previsao = _prever_area(area, series, hora, config)
            except DadosInvalidos:
                pass
        identificacao = {c: area["properties"][c] for c in ("area_id", "bairro", "regional")}
        features.append(
            {
                "type": "Feature",
                "geometry": area["geometry"],
                "properties": identificacao | previsao,
            }
        )

    validas = sum(f["properties"]["status"] == "ok" for f in features)
    log.info("%d de %d áreas com previsão", validas, len(features))
    return {
        "type": "FeatureCollection",
        "gerado_em": agora.astimezone(BRASILIA).isoformat(timespec="seconds"),
        "chuva_observada_ate": hora.astimezone(BRASILIA).isoformat() if validas else None,
        "previsao_meteo_ate": (
            (hora + timedelta(hours=3)).astimezone(BRASILIA).isoformat() if validas else None
        ),
        "versao_modelo": VERSAO,
        "limite_idade_min": config.limite_idade_min,
        "features": features,
    }


def publicar(colecao: dict, destino: Path = DESTINO) -> None:
    """Troca o arquivo de uma vez, para o site nunca ler um GeoJSON pela metade."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = destino.with_suffix(f".{os.getpid()}.tmp")
    temporario.write_text(
        json.dumps(colecao, ensure_ascii=False, separators=(",", ":"), allow_nan=False),
        encoding="utf-8",
    )
    os.replace(temporario, destino)


def executar() -> None:
    publicar(gerar(datetime.now(UTC), carregar_config()))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    executar()
