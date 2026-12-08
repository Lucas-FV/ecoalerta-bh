"""Leitura e validação de config/ecoalerta.toml."""

import tomllib
from dataclasses import dataclass
from pathlib import Path

CAMINHO_PADRAO = Path(__file__).resolve().parent.parent / "config" / "ecoalerta.toml"


@dataclass(frozen=True)
class Config:
    limiar_atencao: float
    limiar_perigo: float
    limite_idade_min: int
    malha_tamanho_m: int
    malha_epsg: int

    def __post_init__(self) -> None:
        if not 0 < self.limiar_atencao < self.limiar_perigo <= 1:
            raise ValueError("limiares devem obedecer 0 < atenção < perigo <= 1")
        if self.limite_idade_min <= 0:
            raise ValueError("limite_idade_min deve ser positivo")
        if self.malha_tamanho_m <= 0:
            raise ValueError("tamanho_m da malha deve ser positivo")


def carregar_config(caminho: Path = CAMINHO_PADRAO) -> Config:
    with caminho.open("rb") as arquivo:
        dados = tomllib.load(arquivo)
    return Config(
        limiar_atencao=dados["niveis"]["limiar_atencao"],
        limiar_perigo=dados["niveis"]["limiar_perigo"],
        limite_idade_min=dados["dados"]["limite_idade_min"],
        malha_tamanho_m=dados["malha"]["tamanho_m"],
        malha_epsg=dados["malha"]["epsg"],
    )
