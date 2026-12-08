from dataclasses import replace

import pytest

from ecoalerta.config import carregar_config


def test_config_do_repositorio_e_valida():
    config = carregar_config()
    assert config.limite_idade_min == 60
    assert config.malha_tamanho_m == 500


@pytest.mark.parametrize(
    "mudanca",
    [
        {"limiar_atencao": 0.0},
        {"limiar_atencao": 0.9},
        {"limiar_perigo": 1.1},
        {"limite_idade_min": 0},
        {"malha_tamanho_m": -1},
    ],
)
def test_config_invalida_e_recusada(mudanca):
    with pytest.raises(ValueError):
        replace(carregar_config(), **mudanca)
