"""Frases-modelo que explicam o nível (RF04)."""

from ecoalerta.config import Baseline
from ecoalerta.features import Chuva


def _mm(valor: float) -> str:
    return f"{valor:.0f}" if valor >= 10 else f"{valor:.1f}".replace(".", ",")


def explicar(chuva: Chuva, dist_agua_m: float, terreno: float, ref: Baseline) -> list[dict]:
    """Até 3 fatores, com a chuva que mais pesou primeiro."""
    if max(chuva.ultimas_72h, chuva.prevista_3h) < 0.1:
        texto = "Sem chuva nas últimas 72h e nenhuma prevista para as próximas 3h"
        return [{"codigo": "sem_chuva", "texto": texto}]

    candidatos = [
        (
            chuva.prevista_3h / ref.ref_chuva_prevista_3h,
            "chuva_prevista",
            f"Chuva prevista: {_mm(chuva.prevista_3h)} mm nas próximas 3h",
        ),
        (
            chuva.ultima_1h / ref.ref_chuva_1h,
            "chuva_recente",
            f"Chuva recente: {_mm(chuva.ultima_1h)} mm na última hora",
        ),
    ]
    fatores = [
        {"codigo": codigo, "texto": texto}
        for peso, codigo, texto in sorted(candidatos, reverse=True)
        if peso >= 0.05
    ]
    if not fatores:
        texto = "Pouca ou nenhuma chuva agora e nas próximas 3h"
        return [
            {"codigo": "pouca_chuva", "texto": texto},
            {
                "codigo": "chuva_acumulada",
                "texto": f"Chuva acumulada: {_mm(chuva.ultimas_72h)} mm nas últimas 72h",
            },
        ]
    if chuva.ultimas_72h >= 0.5 * ref.ref_chuva_72h:
        texto = f"Solo saturado: {_mm(chuva.ultimas_72h)} mm de chuva nas últimas 72h"
        fatores.append({"codigo": "solo_saturado", "texto": texto})
    elif chuva.ultimas_24h >= 0.5 * ref.ref_chuva_24h:
        texto = f"Solo encharcado: {_mm(chuva.ultimas_24h)} mm de chuva nas últimas 24h"
        fatores.append({"codigo": "solo_encharcado", "texto": texto})
    if dist_agua_m <= 300 and terreno >= 0.5:
        texto = "Terreno baixo ou plano, perto de um curso d'água"
        fatores.append({"codigo": "perto_de_curso_dagua", "texto": texto})
    return fatores[:3]
