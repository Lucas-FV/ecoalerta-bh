from dataclasses import replace

import pytest

from ecoalerta.config import carregar_config
from ecoalerta.niveis import nivel

CONFIG = replace(carregar_config(), limiar_atencao=0.3, limiar_perigo=0.6)


@pytest.mark.parametrize(
    ("indice", "esperado"),
    [
        (0.0, "Seguro"),
        (0.2999, "Seguro"),
        (0.3, "Atencao"),
        (0.5999, "Atencao"),
        (0.6, "Perigo"),
        (1.0, "Perigo"),
    ],
)
def test_cti_07_fronteira_dos_limiares(indice, esperado):
    assert nivel(indice, CONFIG) == esperado


def test_cti_08_limiares_vem_da_configuracao():
    assert nivel(0.5, CONFIG) == "Atencao"
    assert nivel(0.5, replace(CONFIG, limiar_perigo=0.5)) == "Perigo"


@pytest.mark.parametrize("indice", [float("nan"), float("inf"), -0.1, 1.1])
def test_indice_invalido_nunca_vira_seguro(indice):
    with pytest.raises(ValueError):
        nivel(indice, CONFIG)
