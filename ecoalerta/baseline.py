"""Baseline por regras (RF14): chuva, solo encharcado e terreno.

O resultado é um índice de 0 a 1, não uma probabilidade calibrada. Sem histórico de
ocorrências, a suscetibilidade do terreno ocupa o lugar das áreas historicamente afetadas.
"""

from ecoalerta.config import Baseline
from ecoalerta.features import Chuva

VERSAO = "baseline-v0.1.0"


def _indice(evento: float, chuva: Chuva, terreno: float, ref: Baseline) -> float:
    solo = min(
        1.0, max(chuva.ultimas_24h / ref.ref_chuva_24h, chuva.ultimas_72h / ref.ref_chuva_72h)
    )
    return min(1.0, evento * (1 + 0.5 * solo) * (0.6 + 0.6 * terreno))


def indice_atual(chuva: Chuva, terreno: float, ref: Baseline) -> float:
    return _indice(chuva.ultima_1h / ref.ref_chuva_1h, chuva, terreno, ref)


def indice_3h(chuva: Chuva, terreno: float, ref: Baseline) -> float:
    evento = max(chuva.ultima_1h / ref.ref_chuva_1h, chuva.prevista_3h / ref.ref_chuva_prevista_3h)
    return _indice(evento, chuva, terreno, ref)
