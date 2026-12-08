"""Coleta de chuva do Open-Meteo, numa única chamada em lote por ciclo.

As horas passadas também vêm do modelo meteorológico: são estimativas, não medições.
"""

import time
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import requests

from ecoalerta.config import OpenMeteo
from ecoalerta.features import DadosInvalidos

# Pausas entre tentativas, para falhas passageiras e limite por minuto.
ESPERAS_S = (5, 60)


@dataclass(frozen=True)
class SerieChuva:
    latitude: float
    longitude: float
    horas: dict[datetime, float | None]


def _json(url: str, parametros: dict | None = None):
    for espera in (*ESPERAS_S, None):
        try:
            resposta = requests.get(url, params=parametros, timeout=30)
            resposta.raise_for_status()
            return resposta.json()
        except requests.RequestException:
            if espera is None:
                raise
            time.sleep(espera)


def interpretar(resposta: list[dict]) -> list[SerieChuva]:
    return [
        SerieChuva(
            p["latitude"],
            p["longitude"],
            {
                datetime.fromtimestamp(t, UTC): mm
                for t, mm in zip(p["hourly"]["time"], p["hourly"]["precipitation"], strict=True)
            },
        )
        for p in resposta
    ]


def coletar(
    pontos: list[tuple[float, float]], agora: datetime, config: OpenMeteo
) -> list[SerieChuva]:
    """Levanta DadosInvalidos se a fonte falhar ou se a última rodada do modelo for velha."""
    try:
        rodada = datetime.fromtimestamp(
            _json(config.url_rodada)["last_run_initialisation_time"], UTC
        )
        if agora - rodada > timedelta(hours=config.limite_idade_rodada_h):
            raise DadosInvalidos(
                f"última rodada do modelo meteorológico é de {rodada:%d/%m %H:%M} UTC"
            )
        resposta = _json(
            config.url_previsao,
            {
                "latitude": ",".join(str(lat) for lat, _ in pontos),
                "longitude": ",".join(str(lon) for _, lon in pontos),
                "hourly": "precipitation",
                "models": config.modelo,
                "past_hours": 74,
                "forecast_hours": 6,
                "timeformat": "unixtime",
                "timezone": "GMT",
            },
        )
        series = interpretar(resposta)
    except (requests.RequestException, KeyError, TypeError, ValueError) as erro:
        raise DadosInvalidos(f"falha no Open-Meteo ({type(erro).__name__})") from erro
    if len(series) != len(pontos):
        raise DadosInvalidos("Open-Meteo não devolveu todos os pontos pedidos")
    return series
