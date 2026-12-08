"""Conversão do índice de risco (0 a 1) em nível."""

import math

from ecoalerta.config import Config


def nivel(indice: float, config: Config) -> str:
    # NaN falharia em toda comparação e cairia em "Seguro".
    if not math.isfinite(indice) or not 0 <= indice <= 1:
        raise ValueError(f"índice de risco inválido: {indice}")
    if indice >= config.limiar_perigo:
        return "Perigo"
    if indice >= config.limiar_atencao:
        return "Atencao"
    return "Seguro"
