# Dados processados

Arquivos pequenos que o ciclo precisa para rodar sem os dados brutos. Detalhes em `docs/fontes-de-dados.md`.

| Arquivo | Conteúdo | Fonte |
|---|---|---|
| `malha.geojson` | Áreas de 500 m com bairro, regional, distância a cursos d'água, altitude, declividade e altura relativa | [Portal de Dados Abertos da PBH](https://dados.pbh.gov.br/) e Copernicus DEM GLO-30 |
| `temporal-2022-01-09.json` | Chuva horária de 06 a 10/01/2022 | [Open-Meteo](https://open-meteo.com/), CC BY 4.0 |

`malha.geojson` e `web/public/bairros.json` são gerados por `scripts/gerar_malha.py`.
