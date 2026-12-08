import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import requests
from jsonschema import Draft202012Validator, FormatChecker

from ecoalerta.config import carregar_config
from pipeline import ciclo, open_meteo, temporal

AGORA = datetime(2026, 12, 8, 21, 20, tzinfo=UTC)
HORA = AGORA.replace(minute=0)
CONFIG = carregar_config()
ESQUEMA = Path(__file__).resolve().parent.parent / "contracts" / "previsao.schema.json"
VALIDADOR = Draft202012Validator(
    json.loads(ESQUEMA.read_text(encoding="utf-8")), format_checker=FormatChecker()
)


def simular(monkeypatch, *, passada=0.0, prevista=0.0, idade_rodada_h=9, previsao=None):
    """Troca a rede por respostas no formato do Open-Meteo. Chuva em mm por hora."""
    horas = [HORA + timedelta(hours=h) for h in range(-73, 6)]
    ponto = {
        "latitude": -19.92,
        "longitude": -43.94,
        "hourly": {
            "time": [int(h.timestamp()) for h in horas],
            "precipitation": [passada if h <= HORA else prevista for h in horas],
        },
    }

    def responder(url, parametros=None):
        if url == CONFIG.open_meteo.url_rodada:
            inicio = AGORA - timedelta(hours=idade_rodada_h)
            return {"last_run_initialisation_time": int(inicio.timestamp())}
        return [ponto] * len(ciclo.PONTOS) if previsao is None else previsao

    monkeypatch.setattr(open_meteo, "_json", responder)
    return ponto


def gerar_e_validar() -> tuple[dict, list[dict]]:
    colecao = ciclo.gerar(AGORA, CONFIG)
    assert [e.message for e in VALIDADOR.iter_errors(colecao)] == []
    areas = [f["properties"] for f in colecao["features"]]
    assert len(areas) == len(ciclo.ler_malha())
    return colecao, areas


def conferir_tudo_indisponivel():
    colecao, areas = gerar_e_validar()
    assert {a["status"] for a in areas} == {"indisponivel"}
    assert {a["nivel_atual"] for a in areas} == {a["nivel_3h"] for a in areas} == {None}
    assert colecao["chuva_observada_ate"] is None


def test_cti_06_previsao_para_todas_as_areas_no_contrato(monkeypatch):
    simular(monkeypatch, passada=1, prevista=8)
    colecao, areas = gerar_e_validar()
    assert {a["status"] for a in areas} == {"ok"}
    assert len({a["area_id"] for a in areas}) == len(areas)
    assert colecao["versao_modelo"] == "baseline-v0.1.0"
    assert colecao["chuva_observada_ate"] == "2026-12-08T18:00:00-03:00"
    assert colecao["previsao_meteo_ate"] == "2026-12-08T21:00:00-03:00"


def test_cti_09_tempestade_gera_perigo(monkeypatch):
    simular(monkeypatch, passada=2, prevista=25)
    _, areas = gerar_e_validar()
    assert "Perigo" in {a["nivel_3h"] for a in areas}
    perigo = next(a for a in areas if a["nivel_3h"] == "Perigo")
    assert perigo["fatores"][0]["texto"] == "Chuva prevista: 75 mm nas próximas 3h"
    assert perigo["fatores"][1]["texto"] == "Chuva recente: 2,0 mm na última hora"
    assert perigo["fatores"][2]["texto"] == "Solo saturado: 144 mm de chuva nas últimas 72h"


def test_cti_10_sem_chuva_tudo_seguro(monkeypatch):
    simular(monkeypatch)
    _, areas = gerar_e_validar()
    assert {a["nivel_atual"] for a in areas} == {a["nivel_3h"] for a in areas} == {"Seguro"}


def test_cti_12_rodada_velha_fica_indisponivel(monkeypatch):
    simular(monkeypatch, idade_rodada_h=CONFIG.open_meteo.limite_idade_rodada_h + 1)
    conferir_tudo_indisponivel()


def test_cti_13_fonte_fora_do_ar_fica_indisponivel(monkeypatch):
    tentativas = []

    def falhar(*_args, **_kwargs):
        tentativas.append(1)
        raise requests.ConnectionError

    monkeypatch.setattr(open_meteo, "ESPERAS_S", (0, 0))
    monkeypatch.setattr(open_meteo.requests, "get", falhar)
    conferir_tudo_indisponivel()
    assert len(tentativas) == 3


@pytest.mark.parametrize("previsao", [[], {"error": True}, [{}], None])
def test_cti_13_resposta_inesperada_fica_indisponivel(monkeypatch, previsao):
    simular(monkeypatch, previsao=[None] if previsao is None else previsao)
    conferir_tudo_indisponivel()


@pytest.mark.parametrize("valor", [None, -1.0, 999.0, float("nan")])
@pytest.mark.parametrize("deslocamento", [-71, 0, 3])
def test_hora_invalida_fica_indisponivel(monkeypatch, valor, deslocamento):
    ponto = simular(monkeypatch)
    ponto["hourly"]["precipitation"][73 + deslocamento] = valor
    conferir_tudo_indisponivel()


def test_pontos_faltando_fica_indisponivel(monkeypatch):
    ponto = simular(monkeypatch)
    simular(monkeypatch, previsao=[ponto])
    conferir_tudo_indisponivel()


def test_modo_demonstracao_segue_o_contrato_e_e_identificado(monkeypatch):
    colecao = temporal.gerar(CONFIG)
    assert [e.message for e in VALIDADOR.iter_errors(colecao)] == []
    assert colecao["demonstracao"] is True
    assert colecao["gerado_em"] == "2022-01-09T18:00:00-03:00"
    assert temporal.DESTINO != ciclo.DESTINO
    simular(monkeypatch)
    assert "demonstracao" not in ciclo.gerar(AGORA, CONFIG)
