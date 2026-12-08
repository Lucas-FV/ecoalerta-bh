"""Gera a malha de áreas e o índice de bairros com os dados da PBH e o Copernicus DEM.

Só precisa rodar de novo se os limites ou o tamanho da malha mudarem: o resultado é versionado.
Os CSVs da PBH precisam ser baixados à mão para data/raw/pbh/ (ver docs/fontes-de-dados.md).
O relevo, se faltar, é baixado para data/raw/copernicus-dem/.
"""

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import requests
from PIL import Image
from scipy.ndimage import uniform_filter
from shapely import box

from ecoalerta.config import carregar_config

RAIZ = Path(__file__).resolve().parents[1]
BRUTOS = RAIZ / "data" / "raw"
DEM = "https://copernicus-dem-30m.s3.amazonaws.com/{nome}/{nome}.tif"
WGS84 = 4326
FONTE = (
    "Processado de: Portal de Dados Abertos da PBH (Bairro Popular 2024-09-02, Regional "
    "2025-02-04, Curso D'Água 2026-11-03) e Copernicus DEM GLO-30"
)
# Os CSVs da PBH não declaram o sistema; conferido contra o contorno do OpenStreetMap.
EPSG_PBH = 31983
# Recorte do relevo: BH com folga para a vizinhança de 1 km.
OESTE, SUL, LESTE, NORTE = -44.10, -20.10, -43.82, -19.74


def baixar(destino: Path, url: str) -> Path:
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        resposta = requests.get(url, timeout=300)
        resposta.raise_for_status()
        destino.write_bytes(resposta.content)
    return destino


def ler_pbh(arquivo: str, epsg: int) -> gpd.GeoDataFrame:
    tabela = pd.read_csv(BRUTOS / "pbh" / arquivo, sep=";", encoding="utf-8")
    geometria = gpd.GeoSeries.from_wkt(tabela["GEOMETRIA"], crs=EPSG_PBH).make_valid()
    return gpd.GeoDataFrame({"nome": tabela["NOME"]}, geometry=geometria).to_crs(epsg)


def ler_relevo() -> np.ndarray:
    """Altitude recortada; linha 0 no norte, passo de 1 segundo de arco."""
    faixas = []
    for sul in (20, 21):
        lado = []
        for oeste in (45, 44):
            nome = f"Copernicus_DSM_COG_10_S{sul}_00_W0{oeste}_00_DEM"
            arquivo = baixar(BRUTOS / "copernicus-dem" / f"{nome}.tif", DEM.format(nome=nome))
            with Image.open(arquivo) as imagem:
                lado.append(np.asarray(imagem))
        faixas.append(np.hstack(lado))
    mosaico = np.vstack(faixas)  # canto noroeste em (-45, -19)
    linhas = slice(round((-19 - NORTE) * 3600), round((-19 - SUL) * 3600))
    colunas = slice(round((OESTE + 45) * 3600), round((LESTE + 45) * 3600))
    return mosaico[linhas, colunas]


def atributos_relevo(malha: gpd.GeoDataFrame) -> dict[str, list[float]]:
    # A média de 5x5 pixels (~150 m) atenua prédios e árvores do modelo de superfície.
    altitude = uniform_filter(ler_relevo().astype(float), 5)
    passo_y = 111_320 / 3600
    passo_x = passo_y * np.cos(np.radians(19.92))
    gy, gx = np.gradient(altitude, passo_y, passo_x)
    declividade = np.hypot(gx, gy) * 100
    # Altura em relação à média de ~2 km em volta: negativa em fundo de vale.
    relativa = altitude - uniform_filter(altitude, 65)

    saida: dict[str, list[float]] = {"altitude_m": [], "declividade_pct": [], "altura_rel_m": []}
    for oeste, sul, leste, norte in malha.to_crs(WGS84).bounds.itertuples(index=False):
        recorte = (
            slice(int((NORTE - norte) * 3600), int((NORTE - sul) * 3600) + 1),
            slice(int((oeste - OESTE) * 3600), int((leste - OESTE) * 3600) + 1),
        )
        saida["altitude_m"].append(round(float(np.median(altitude[recorte])), 1))
        saida["declividade_pct"].append(round(float(np.median(declividade[recorte])), 1))
        saida["altura_rel_m"].append(round(float(np.median(relativa[recorte])), 1))
    return saida


def maior_sobreposicao(malha: gpd.GeoDataFrame, regioes: gpd.GeoDataFrame) -> list[str]:
    """Nome da região que mais cobre cada área; sem cobertura, a mais próxima."""
    nomes = []
    for geometria in malha.geometry:
        cobertura = regioes.intersection(geometria).area
        indice = cobertura.idxmax() if cobertura.max() > 0 else regioes.distance(geometria).idxmin()
        nomes.append(regioes.at[indice, "nome"])
    return nomes


def indice_bairros(
    malha: gpd.GeoDataFrame, bairros: gpd.GeoDataFrame, regionais: gpd.GeoDataFrame
) -> list[dict]:
    """Áreas de cada bairro: as cobertas em 10% ou mais e sempre a de maior cobertura."""
    centros = bairros.representative_point().to_crs(WGS84)
    regional = maior_sobreposicao(bairros, regionais)
    indice = []
    for i, bairro in bairros.iterrows():
        cobertura = malha.intersection(bairro.geometry).area
        areas = malha[(cobertura >= 0.1 * malha.area) | (malha.index == cobertura.idxmax())]
        indice.append(
            {
                "nome": bairro.nome,
                "regional": regional[i],
                "centro": [round(centros[i].y, 5), round(centros[i].x, 5)],
                "areas": areas["area_id"].tolist(),
            }
        )
    return sorted(indice, key=lambda b: b["nome"])


def main() -> None:
    config = carregar_config()
    epsg, lado = config.malha_epsg, config.malha_tamanho_m
    regionais = ler_pbh("20250204_regional.csv", epsg)
    regionais["nome"] = regionais["nome"].str.title()
    bairros = ler_pbh("20240902_bairro_popular.csv", epsg)
    # Simplificar o contorno em até 5 m reduz o arquivo publicado.
    municipio = regionais.union_all().simplify(5)

    oeste, sul, leste, norte = municipio.bounds
    quadrados = [
        box(x, y, x + lado, y + lado)
        for y in np.arange(norte // lado * lado, sul - lado, -lado)
        for x in np.arange(oeste // lado * lado, leste, lado)
    ]
    malha = gpd.GeoDataFrame(geometry=quadrados, crs=epsg)
    malha["geometry"] = malha.intersection(municipio)
    # Lascas de borda desapareceriam ao arredondar as coordenadas.
    malha = malha[malha.area >= 1000].reset_index(drop=True)
    malha.insert(0, "area_id", [f"A-{i:04}" for i in range(1, len(malha) + 1)])
    malha["bairro"] = maior_sobreposicao(malha, bairros)
    malha["regional"] = maior_sobreposicao(malha, regionais)

    agua = ler_pbh("20261103_curso_dagua.csv", epsg).union_all()
    malha["dist_agua_m"] = malha.representative_point().distance(agua).round().astype(int)
    malha = malha.assign(**atributos_relevo(malha))

    destino = RAIZ / "ecoalerta" / "dados" / "malha.geojson"
    publicada = malha.to_crs(WGS84)
    # ~1 m de precisão; buffer(0) descarta linhas que o arredondamento cria na borda.
    publicada["geometry"] = publicada.geometry.set_precision(1e-5).buffer(0)
    colecao = {"type": "FeatureCollection", "fonte": FONTE}
    colecao["features"] = [
        {"type": "Feature", "properties": f["properties"], "geometry": f["geometry"]}
        for f in publicada.iterfeatures(drop_id=True)
    ]
    texto = json.dumps(colecao, ensure_ascii=False, separators=(",", ":"), default=float)
    # Uma área por linha, para o diff continuar legível.
    texto = texto.replace('{"type":"Feature",', '\n{"type":"Feature",')
    destino.write_text(texto + "\n", encoding="utf-8", newline="\n")
    indice = json.dumps(
        indice_bairros(malha, bairros, regionais), ensure_ascii=False, separators=(",", ":")
    )
    (RAIZ / "web" / "public" / "bairros.json").write_text(
        indice + "\n", encoding="utf-8", newline="\n"
    )
    print(f"{len(malha)} areas, {len(bairros)} bairros, {municipio.area / 1e6:.1f} km2")


if __name__ == "__main__":
    main()
