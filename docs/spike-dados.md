# Spike de dados

Gerado por `scripts/spike/relatorio.py`. Só descreve arquivos baixados de verdade.

## Situação das fontes

| Dataset | Fonte | Status |
|---|---|---|
| Chuva observada (estações) | Portal de Dados Abertos da PBH | indisponível (403) |
| Ocorrências de alagamento (rótulos) | Portal de Dados Abertos da PBH / Defesa Civil de BH | indisponível (403; não localizada) |
| Limites de bairros | Portal de Dados Abertos da PBH (Bairro Popular) | verificada |
| Limites de regionais | Portal de Dados Abertos da PBH (Região Administrativa) | verificada |
| Logradouros (índice de busca) | Portal de Dados Abertos da PBH | indisponível (403) |
| Hidrografia | Portal de Dados Abertos da PBH (Curso D'Água) | verificada |
| Relevo (modelo digital de elevação) | Copernicus DEM GLO-30 | verificada |
| Previsão de chuva | Open-Meteo | verificada |
| Previsão de chuva (histórico; usado no modo temporal) | Open-Meteo Historical Forecast | verificada, com risco de vazamento (ver registro) |
| Previsão de chuva (reserva) | INMET | indisponível (conexão encerrada) |
| Limites (município, regionais, bairros) e cursos d'água (substituídos pelos da PBH) | OpenStreetMap, via Overpass | verificada; hoje só no mapa de fundo |

## Relevo

- `Copernicus_DSM_COG_10_S20_00_W044_00_DEM.tif`: longitude -44 a -43, latitude -20 a -19, altitude de 410 a 1737 m
- `Copernicus_DSM_COG_10_S20_00_W045_00_DEM.tif`: longitude -45 a -44, latitude -20 a -19, altitude de 576 a 1273 m
- `Copernicus_DSM_COG_10_S21_00_W044_00_DEM.tif`: longitude -44 a -43, latitude -21 a -20, altitude de 364 a 2082 m
- `Copernicus_DSM_COG_10_S21_00_W045_00_DEM.tif`: longitude -45 a -44, latitude -21 a -20, altitude de 655 a 1507 m

## Previsão de chuva

- `historico-2018-01-10.json`: 2018-01-10T00:00 a 2018-01-10T23:00 (America/Sao_Paulo), 24 horas, 0% faltantes
- `historico-2021-01-10.json`: 2021-01-10T00:00 a 2021-01-10T23:00 (America/Sao_Paulo), 24 horas, 0% faltantes
- `historico-2022-01-10.json`: 2022-01-10T00:00 a 2022-01-10T23:00 (America/Sao_Paulo), 24 horas, 0% faltantes
- `historico-2024-01-10.json`: 2024-01-10T00:00 a 2024-01-10T23:00 (America/Sao_Paulo), 24 horas, 0% faltantes
- `previsao.json`: 2026-12-08T17:00 a 2026-12-08T22:00 (America/Sao_Paulo), 6 horas, 0% faltantes
- `previsao.json`: 2026-12-08T17:00 a 2026-12-08T22:00 (America/Sao_Paulo), 6 horas, 0% faltantes

## Ocorrências e chuva observada

Nenhum arquivo obtido. Não é possível calcular ocorrências por ano ou regional, nem dizer se elas têm local e horário utilizáveis.
