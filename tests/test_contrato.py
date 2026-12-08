import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from ecoalerta.config import carregar_config

CONTRATOS = Path(__file__).resolve().parent.parent / "contracts"
ESQUEMA = json.loads((CONTRATOS / "previsao.schema.json").read_text(encoding="utf-8"))
VALIDADOR = Draft202012Validator(ESQUEMA, format_checker=FormatChecker())


@pytest.fixture
def exemplo() -> dict:
    return json.loads((CONTRATOS / "exemplo.geojson").read_text(encoding="utf-8"))


def area_com_status(colecao: dict, status: str) -> dict:
    return next(
        f["properties"] for f in colecao["features"] if f["properties"]["status"] == status
    )


def test_exemplo_segue_o_esquema(exemplo):
    Draft202012Validator.check_schema(ESQUEMA)
    assert [e.message for e in VALIDADOR.iter_errors(exemplo)] == []


def test_exemplo_cobre_todos_os_niveis(exemplo):
    areas = [f["properties"] for f in exemplo["features"]]
    assert len(areas) >= 6
    assert len({a["area_id"] for a in areas}) == len(areas)
    assert {a["nivel_3h"] for a in areas} == {"Seguro", "Atencao", "Perigo", None}


def test_exemplo_coerente_com_os_limiares(exemplo):
    config = carregar_config()
    assert exemplo["limite_idade_min"] == config.limite_idade_min
    for area in (f["properties"] for f in exemplo["features"]):
        p = area["probabilidade_3h"]
        if p is None:
            continue
        esperado = (
            "Perigo"
            if p >= config.limiar_perigo
            else "Atencao"
            if p >= config.limiar_atencao
            else "Seguro"
        )
        assert area["nivel_3h"] == esperado


@pytest.mark.parametrize("campo", ["nivel_atual", "nivel_3h"])
def test_area_indisponivel_nunca_tem_nivel(exemplo, campo):
    area_com_status(exemplo, "indisponivel")[campo] = "Seguro"
    assert not VALIDADOR.is_valid(exemplo)


@pytest.mark.parametrize("campo", ["nivel_atual", "nivel_3h", "probabilidade_3h"])
def test_area_ok_exige_nivel_e_probabilidade(exemplo, campo):
    area_com_status(exemplo, "ok")[campo] = None
    assert not VALIDADOR.is_valid(exemplo)


@pytest.mark.parametrize("campo", ["chuva_observada_ate", "previsao_meteo_ate"])
def test_sem_horario_dos_dados_tudo_fica_indisponivel(exemplo, campo):
    exemplo[campo] = None
    assert not VALIDADOR.is_valid(exemplo)
    for feature in exemplo["features"]:
        feature["properties"].update(
            status="indisponivel", nivel_atual=None, nivel_3h=None, probabilidade_3h=None
        )
    assert VALIDADOR.is_valid(exemplo)


def test_data_sem_fuso_e_recusada(exemplo):
    exemplo["gerado_em"] = "2026-12-15T14:07:00"
    assert not VALIDADOR.is_valid(exemplo)
