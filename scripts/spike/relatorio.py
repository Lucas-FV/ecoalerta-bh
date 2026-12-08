"""Gera docs/spike-dados.md a partir do que existe de fato em data/raw/."""

import json
import re
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parents[2]
BRUTOS = RAIZ / "data" / "raw"


def linhas_relevo() -> list[str]:
    linhas = []
    for arquivo in sorted((BRUTOS / "copernicus-dem").glob("*.tif")):
        with Image.open(arquivo) as imagem:
            minimo, maximo = imagem.getextrema()
            _, _, _, oeste, norte, _ = imagem.tag_v2[33922]
            passo_x, passo_y, _ = imagem.tag_v2[33550]
            leste, sul = oeste + imagem.width * passo_x, norte - imagem.height * passo_y
        linhas.append(
            f"- `{arquivo.name}`: longitude {oeste:g} a {leste:g}, latitude {sul:g} a {norte:g}, "
            f"altitude de {minimo:.0f} a {maximo:.0f} m"
        )
    return linhas


def linhas_open_meteo() -> list[str]:
    linhas = []
    for arquivo in sorted((BRUTOS / "open-meteo").glob("*.json")):
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        for ponto in dados if isinstance(dados, list) else [dados]:
            horas, chuva = ponto["hourly"]["time"], ponto["hourly"]["precipitation"]
            faltantes = sum(v is None for v in chuva) / len(chuva)
            linhas.append(
                f"- `{arquivo.name}`: {horas[0]} a {horas[-1]} ({ponto['timezone']}), "
                f"{len(horas)} horas, {faltantes:.0%} faltantes"
            )
    return linhas


def linhas_status() -> list[str]:
    texto = (RAIZ / "docs" / "fontes-de-dados.md").read_text(encoding="utf-8")
    linhas = ["| Dataset | Fonte | Status |", "|---|---|---|"]
    for linha in texto.splitlines():
        if re.match(r"\| (?!Dataset|-)", linha):
            celulas = [c.strip() for c in linha.strip("|").split("|")]
            linhas.append(f"| {celulas[0]} | {celulas[1]} | {celulas[-1]} |")
    return linhas


def main() -> None:
    partes = [
        "# Spike de dados",
        "Gerado por `scripts/spike/relatorio.py`. Só descreve arquivos baixados de verdade.",
        "## Situação das fontes",
        "\n".join(linhas_status()),
        "## Relevo",
        "\n".join(linhas_relevo() or ["Nenhum arquivo baixado."]),
        "## Previsão de chuva",
        "\n".join(linhas_open_meteo() or ["Nenhum arquivo baixado."]),
        "## Ocorrências e chuva observada",
        "Nenhum arquivo obtido. Não é possível calcular ocorrências por ano ou regional, "
        "nem dizer se elas têm local e horário utilizáveis.",
    ]
    destino = RAIZ / "docs" / "spike-dados.md"
    destino.write_text("\n\n".join(partes) + "\n", encoding="utf-8", newline="\n")
    print(f"Relatório gravado em {destino.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
