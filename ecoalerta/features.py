"""Variáveis usadas pelo modelo. Treino e produção devem chamar estas funções."""

import math
from dataclasses import dataclass
from datetime import datetime, timedelta

CHUVA_HORARIA_MAXIMA = 200.0  # mm; acima disso é fisicamente implausível


class DadosInvalidos(Exception):
    """Dados ausentes, velhos ou implausíveis: o resultado deve ser "indisponivel"."""


@dataclass(frozen=True)
class Chuva:
    """Acumulados em mm. Os três primeiros só usam horas já encerradas."""

    ultima_1h: float
    ultimas_24h: float
    ultimas_72h: float
    prevista_3h: float


def calcular_chuva(serie: dict[datetime, float | None], hora: datetime) -> Chuva:
    """`serie[h]` é a chuva na hora que termina em h; `hora` é a última hora cheia."""

    def soma(inicio: int, fim: int) -> float:
        valores = [serie.get(hora + timedelta(hours=h)) for h in range(inicio, fim + 1)]
        if any(
            v is None or not math.isfinite(v) or not 0 <= v <= CHUVA_HORARIA_MAXIMA for v in valores
        ):
            raise DadosInvalidos("chuva horária ausente ou implausível")
        return sum(valores)

    return Chuva(soma(0, 0), soma(-23, 0), soma(-71, 0), soma(1, 3))


def suscetibilidade(dist_agua_m: float, declividade_pct: float, altura_rel_m: float) -> float:
    """0 (encosta longe de córrego) a 1 (fundo de vale plano junto a curso d'água)."""

    def limitar(valor: float) -> float:
        return min(1.0, max(0.0, valor))

    agua = limitar(1 - dist_agua_m / 600)
    plano = limitar(1 - declividade_pct / 20)
    vale = limitar(0.5 - altura_rel_m / 40)
    return 0.5 * agua + 0.2 * plano + 0.3 * vale
