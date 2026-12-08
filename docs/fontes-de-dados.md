# EcoAlerta BH — Fontes de dados

Toda fonte usada pelo sistema precisa estar aqui, **com URL conferida**. Uma fonte só passa para `verificada` depois que o arquivo real foi baixado e os campos foram lidos do arquivo (não de documentação ou memória). Ninguém usa uma fonte que esteja `a verificar`.

Na prática de AI4RE, um modelo de IA inventou uma fonte ("sensores de nível d'água da PBH") que não existe. Esta tabela existe para isso não se repetir.

| Dataset | Fonte candidata | URL exata do recurso | Licença | Período coberto | Campos usados | Extraído em | Status |
|---|---|---|---|---|---|---|---|
| Chuva observada (estações) | Portal de Dados Abertos da PBH | https://dados.pbh.gov.br/dataset/estacao-hidrometeorologica (não aberta) | — | — | — | — | indisponível (403) |
| Ocorrências de alagamento (rótulos) | Portal de Dados Abertos da PBH / Defesa Civil de BH | nenhum conjunto localizado | — | — | — | — | indisponível (403; não localizada) |
| Limites de bairros | Portal de Dados Abertos da PBH (Bairro Popular) | https://dados.pbh.gov.br, arquivo `20240902_bairro_popular.csv` | não consta nos arquivos; conferir na página do conjunto | retrato de 2024-09-02 | `NOME`, `GEOMETRIA` | 2026-12-08 | verificada |
| Limites de regionais | Portal de Dados Abertos da PBH (Região Administrativa) | https://dados.pbh.gov.br, arquivo `20250204_regional.csv` | não consta nos arquivos; conferir na página do conjunto | retrato de 2025-02-04 | `NOME`, `GEOMETRIA` | 2026-12-08 | verificada |
| Logradouros (índice de busca) | Portal de Dados Abertos da PBH | arquivo `20260202_trecho_logradouro.csv` (não aberto) | — | — | — | — | indisponível (403) |
| Hidrografia | Portal de Dados Abertos da PBH (Curso D'Água) | https://dados.pbh.gov.br/dataset/curso-dagua2, arquivo `20261103_curso_dagua.csv` | não consta nos arquivos; conferir na página do conjunto | retrato de 2026-11-03 | `GEOMETRIA` | 2026-12-08 | verificada |
| Relevo (modelo digital de elevação) | Copernicus DEM GLO-30 | https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_S20_00_W044_00_DEM/Copernicus_DSM_COG_10_S20_00_W044_00_DEM.tif (e S20 W045, S21 W044, S21 W045) | Gratuito para o público, sob a licença COP-DEM do Copernicus | estático | altitude em metros (1 banda, WGS 84) | 2026-12-08 | verificada |
| Previsão de chuva | Open-Meteo | https://api.open-meteo.com/v1/forecast | CC BY 4.0; API gratuita só para uso não comercial, menos de 10.000 chamadas por dia | tempo real | `hourly.time`, `hourly.precipitation` (mm) | 2026-12-08 | verificada |
| Previsão de chuva (histórico; usado no modo temporal) | Open-Meteo Historical Forecast | https://historical-forecast-api.open-meteo.com/v1/forecast | CC BY 4.0; uso não comercial | desde 2021 ou 2022, conforme o modelo (documentação) | `hourly.time`, `hourly.precipitation` (mm) | 2026-12-08 | verificada, com risco de vazamento (ver registro) |
| Previsão de chuva (reserva) | INMET | https://apitempo.inmet.gov.br (sem resposta) | — | — | — | — | indisponível (conexão encerrada) |
| Limites (município, regionais, bairros) e cursos d'água (substituídos pelos da PBH) | OpenStreetMap, via Overpass | https://overpass-api.de/api/interpreter  | ODbL, com atribuição | retrato de 2026-12-08 | `tags.name`, `tags.admin_level` (8, 9, 10), `geometry` | 2026-12-08 | verificada; hoje só no mapa de fundo |

## Registro de verificação

Para cada fonte verificada, acrescentar abaixo: data, quem verificou, comando usado para baixar, tamanho do arquivo, primeiras linhas/colunas reais e qualquer limitação encontrada (ex.: ocorrências sem horário, estações desativadas em certos anos).

### 2026-12-08: PBH

- `curl https://dados.pbh.gov.br/`, `ckan.pbh.gov.br` e `bhmap.pbh.gov.br`: HTTP 403, página "Acesso Bloqueado" do serviço GoCache. A API do catálogo e o `robots.txt` respondem igual. Nenhum arquivo foi baixado.
- As páginas citadas na tabela vieram de um buscador. Servem só de pista: nenhum campo foi conferido.
- Pelo resumo do buscador, "Estação Hidrometeorológica" localiza estações que medem chuva e nível dos córregos, e parece ser um cadastro, não uma série de medições. A confirmar no arquivo.

### 2026-12-08: Copernicus DEM GLO-30

- `curl -o <arquivo> https://copernicus-dem-30m.s3.amazonaws.com/<nome>/<nome>.tif`, quadrículas S20 e S21, W044 e W045 (o extremo sul de BH passa da latitude -20). As duas S20 têm 43.926.928 e 42.095.917 bytes.
- 3600 × 3600 pixels de 1 segundo de arco (cerca de 30 m), EPSG:4326.
- Limitação: é um modelo de superfície, então inclui prédios e árvores. Isso distorce a declividade em área urbana densa.

### 2026-12-08: Open-Meteo

- Previsão: `curl "https://api.open-meteo.com/v1/forecast?latitude=-19.82,-19.96&longitude=-43.95,-43.99&hourly=precipitation&forecast_hours=6&timezone=America%2FSao_Paulo"` (882 bytes). Aceita vários pontos numa chamada; horários locais, sem fuso no texto.
- Limitação: o ponto devolvido pode ficar a alguns quilômetros do pedido, então áreas vizinhas recebem a mesma chuva.
- Histórico: a API respondeu para 2018, 2021, 2022 e 2024 (um dia de cada). A documentação só indica cobertura a partir de 2021 ou 2022.
- **Risco de vazamento:** o histórico emenda as primeiras horas de cada rodada do modelo. Para um instante t, a chuva de t+1 a t+3 pode vir de uma rodada posterior a t. Não usar no treino sem obter as rodadas individuais.

### 2026-12-08: INMET

- `apitempo.inmet.gov.br`, `apiprevmet3.inmet.gov.br` e `portal.inmet.gov.br`: conexão encerrada pelo servidor em duas tentativas. Nenhum arquivo baixado.

### 2026-12-08: OpenStreetMap

- Duas consultas por POST: limites (3.887.407 bytes) e cursos d'água (1.039.320 bytes). Substituídas pelos arquivos da PBH em 2026-12-08; as consultas estão no histórico do git.
- 1 município, 9 regionais e 463 limites de nível 10, dos quais 456 bairros entram no índice. Os cursos d'água incluem trechos canalizados. Coordenadas em WGS 84.
- Conferência: a área do município montado é de 330,9 km².
- Limitação: base colaborativa, não oficial. Alguns bairros podem faltar; nesse caso a área recebe o nome do bairro mais próximo.

### 2026-12-08: Open-Meteo na demo

- A demo usa `models=ecmwf_ifs` e lê `last_run_initialisation_time` em https://api.open-meteo.com/data/ecmwf_ifs/static/meta.json para saber a idade real dos dados.
- As horas passadas são estimativas do modelo, não medições. No GeoJSON elas aparecem em `chuva_observada_ate`; o site as chama de "chuva estimada".

### 2026-12-08: bairros, regionais e cursos d'água da PBH

- Baixados manualmente pelo navegador para `data/raw/pbh/`, com os dicionários `bairro_popular.pdf`, `regional.pdf` e `curso_dagua.pdf`. O acesso automático ao portal segue bloqueado.
- Os três são CSV em UTF-8, separados por `;`, com a geometria em WKT na coluna `GEOMETRIA`.
- `20240902_bairro_popular.csv` (1.816.715 bytes): 493 bairros; colunas `ID`, `CODIGO`, `NOME`, `AREA_KM2`, `PERIMETR_M`, `GEOMETRIA`. Três geometrias inválidas, corrigidas na leitura.
- `20250204_regional.csv` (664.559 bytes): **10 regionais, com o Hipercentro separado do Centro-Sul**; colunas `ID_REG`, `COD_REG`, `SIGLA`, `NOME`, `AREA_KM2`, `PERIMETR_M`, `GEOMETRIA`. Nomes em maiúsculas no arquivo.
- `20261103_curso_dagua.csv` (2.527.658 bytes): 4.533 trechos, 910 km, inclusive canais fechados; colunas `ID_CURDG`, `NOME`, `CODIGO_FLORESTAL`, `TIPO_CANAL`, `APP`, `CLASSIF_HIDROLOGICA`, `GEOMETRIA`. O dicionário cita `TEMPORALIDADE`, que não existe no CSV.
- Sistema de coordenadas: não declarado nos arquivos. EPSG:31983 coincide em 99,6% com o contorno do OpenStreetMap, contra 98,5% do SAD69 (EPSG:29193). A malha é convertida para EPSG:4326.
- A rede da PBH é mais densa que a do OpenStreetMap: a distância mediana até a água caiu de 476 m para 147 m. Por isso a escala de proximidade nas regras passou de 600 m para 300 m.

### 2026-12-08: temporal de 09/01/2022

- `ecoalerta/dados/temporal-2022-01-09.json`: resposta da API histórica do Open-Meteo (`models=ecmwf_ifs`, 06 a 10/01/2022, 20 pontos).
- Registro da chuva: 126,8 mm em 24 h até a manhã de 09/01/2022 e 227,7 mm em 72 h, na estação Santo Agostinho do INMET, segundo a [Climatempo no Terra](https://www.terra.com.br/noticias/climatempo/belo-horizonte-previsao-ainda-e-de-muita-chuva-por-mais-48-h,f02324b642a719dce357019c4da2b587rplnjicp.html).
- O dia foi escolhido por ser forte também nos dados do Open-Meteo. No recorde de 24/01/2020 ([171,8 mm em 24 h](https://www.wunderground.com/cat6/Southeastern-Brazil-Reeling-Record-Rains-Deadly-Floods)), o Open-Meteo estima de 47 a 70 mm, e as regras não chegariam a "Perigo" em nenhuma área.
