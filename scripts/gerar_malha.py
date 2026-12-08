"""Gera a malha de áreas e o índice de bairros a partir do OpenStreetMap e do Copernicus DEM.

Só precisa rodar de novo se os limites ou o tamanho da malha mudarem: o resultado é versionado.
Os downloads ausentes são feitos para data/raw/.
"""

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import requests
from PIL import Image
from scipy.ndimage import uniform_filter
from shapely import box
from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union

from ecoalerta.config import carregar_config

RAIZ = Path(__file__).resolve().parents[1]
BRUTOS = RAIZ / "data" / "raw"
OVERPASS = "https://overpass-api.de/api/interpreter"
DEM = "https://copernicus-dem-30m.s3.amazonaws.com/{nome}/{nome}.tif"
WGS84 = 4326
# Recorte do relevo: BH com folga para a vizinhança de 1 km.
OESTE, SUL, LESTE, NORTE = -44.10, -20.10, -43.82, -19.74


def baixar(destino: Path, url: str, consulta: str | None = None) -> Path:
    if not destino.exists():
        destino.parent.mkdir(parents=True, exist_ok=True)
        agente = {"User-Agent": "ecoalerta-demo/0.1"}
        if consulta:
            resposta = requests.post(url, data={"data": consulta}, headers=agente, timeout=200)
        else:
            resposta = requests.get(url, headers=agente, timeout=300)
        resposta.raise_for_status()
        destino.write_bytes(resposta.content)
    return destino


def ler_osm(nome: str) -> list[dict]:
    consulta = (RAIZ / "scripts" / f"{nome}.overpassql").read_text(encoding="utf-8")
    arquivo = baixar(BRUTOS / "osm" / f"{nome}.json", OVERPASS, consulta)
    return json.loads(arquivo.read_text(encoding="utf-8"))["elements"]


def linha(pontos: list[dict]) -> LineString:
    return LineString([(p["lon"], p["lat"]) for p in pontos])


def poligono(elemento: dict):
    """Monta o polígono de uma relação (ou via fechada) do OpenStreetMap."""
    if elemento["type"] == "way":
        return unary_union(list(polygonize([linha(elemento["geometry"])])))

    def unir(papeis: set[str]):
        vias = [
            linha(m["geometry"])
            for m in elemento["members"]
            if m["type"] == "way" and m["role"] in papeis and len(m.get("geometry", [])) > 1
        ]
        return unary_union(list(polygonize(unary_union(vias)))) if vias else box(0, 0, 0, 0)

    return unir({"outer", ""}).difference(unir({"inner"}))


def limites(elementos: list[dict], nivel: str, epsg: int) -> gpd.GeoDataFrame:
    itens = [e for e in elementos if e["tags"].get("admin_level") == nivel]
    tabela = gpd.GeoDataFrame(
        {"nome": [e["tags"].get("name") for e in itens]},
        geometry=[poligono(e) for e in itens],
        crs=WGS84,
    ).to_crs(epsg)
    return tabela[tabela["nome"].notna() & (tabela.area > 0)].reset_index(drop=True)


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


def indice_bairros(malha: gpd.GeoDataFrame, bairros: gpd.GeoDataFrame) -> list[dict]:
    """Áreas de cada bairro: as cobertas em 10% ou mais e sempre a de maior cobertura."""
    centros = bairros.representative_point().to_crs(WGS84)
    indice = []
    for i, bairro in bairros.iterrows():
        cobertura = malha.intersection(bairro.geometry).area
        areas = malha[(cobertura >= 0.1 * malha.area) | (malha.index == cobertura.idxmax())]
        indice.append(
            {
                "nome": bairro.nome,
                "regional": malha.at[cobertura.idxmax(), "regional"],
                "centro": [round(centros[i].y, 5), round(centros[i].x, 5)],
                "areas": areas["area_id"].tolist(),
            }
        )
    return sorted(indice, key=lambda b: b["nome"])


def main() -> None:
    config = carregar_config()
    epsg, lado = config.malha_epsg, config.malha_tamanho_m
    elementos = ler_osm("limites")
    municipio = limites(elementos, "8", epsg).geometry.iloc[0]
    regionais = limites(elementos, "9", epsg)
    regionais["nome"] = regionais["nome"].str.removeprefix("Regional ")
    bairros = limites(elementos, "10", epsg)
    bairros = bairros[bairros.representative_point().within(municipio)]
    bairros = bairros.dissolve("nome").reset_index()

    oeste, sul, leste, norte = municipio.bounds
    quadrados = [
        box(x, y, x + lado, y + lado)
        for y in np.arange(norte // lado * lado, sul - lado, -lado)
        for x in np.arange(oeste // lado * lado, leste, lado)
    ]
    malha = gpd.GeoDataFrame(geometry=quadrados, crs=epsg)
    malha["geometry"] = malha.intersection(municipio)
    # Lascas de borda viram pontos ou linhas ao arredondar as coordenadas.
    malha = malha[malha.area >= 1000].reset_index(drop=True)
    malha.insert(0, "area_id", [f"A-{i:04}" for i in range(1, len(malha) + 1)])
    malha["bairro"] = maior_sobreposicao(malha, bairros)
    malha["regional"] = maior_sobreposicao(malha, regionais)

    cursos = gpd.GeoSeries([linha(e["geometry"]) for e in ler_osm("cursos-dagua")], crs=WGS84)
    agua = cursos.to_crs(epsg).union_all()
    malha["dist_agua_m"] = malha.representative_point().distance(agua).round().astype(int)
    malha = malha.assign(**atributos_relevo(malha))

    destino = RAIZ / "ecoalerta" / "dados" / "malha.geojson"
    malha.to_crs(WGS84).to_file(destino, driver="GeoJSON", COORDINATE_PRECISION=5, RFC7946="YES")
    indice = json.dumps(indice_bairros(malha, bairros), ensure_ascii=False, separators=(",", ":"))
    (RAIZ / "web" / "public" / "bairros.json").write_text(indice + "\n", encoding="utf-8")
    print(f"{len(malha)} areas, {len(bairros)} bairros, {municipio.area / 1e6:.1f} km2")


if __name__ == "__main__":
    main()
