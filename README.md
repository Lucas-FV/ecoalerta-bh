# EcoAlerta BH

Demo que estima o risco de alagamento em cada área de Belo Horizonte para as próximas 3 horas.

![Mapa de Belo Horizonte com o nível de risco de cada regional](docs/tela.png)

**Site:** <https://lucas-fv.github.io/ecoalerta-bh/> · [demonstração de temporal](https://lucas-fv.github.io/ecoalerta-bh/?modo=temporal)

## Como usar

1. Busque seu bairro ou toque numa área do mapa.
2. Veja o nível agora e nas próximas 3 horas, e o motivo.
3. Em "Perigo", evite a área e não atravesse ruas alagadas. Em emergência, ligue 199 ou 193.

De longe, o mapa mostra o pior nível de cada regional. Aproxime para ver as áreas de 500 m.

## Como rodar no seu computador

No Windows, com Python 3 (comando `py`), Node.js 22 e internet. A primeira execução instala as dependências dentro da pasta do projeto. `Ctrl+C` encerra.

**Previsão de agora**, refeita a cada 30 minutos, em <http://127.0.0.1:8080>:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/tarefas.ps1 demo
```

**Modo demonstração**, com o temporal de 09/01/2022, em <http://127.0.0.1:8081/?modo=temporal>:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/tarefas.ps1 temporal
```

Os dois podem ficar abertos ao mesmo tempo.

## Publicação

O workflow [`publicar.yml`](.github/workflows/publicar.yml) roda o ciclo e publica no GitHub Pages a cada 30 minutos (minutos 7 e 37). O GitHub pode atrasar ou pular execuções agendadas. Se a previsão passar de 60 minutos, o site mostra "Dados indisponíveis" até a próxima execução. Para atualizar na hora: aba Actions, "Publicar", "Run workflow".

## Modo demonstração

![Reprodução do temporal de 09/01/2022, com a faixa de aviso no topo](docs/tela-temporal.png)

Reproduz a situação das 18h de **09/01/2022**. Uma faixa no topo de todas as páginas avisa que não é a previsão de hoje.

- **Dados usados:** chuva histórica do [Open-Meteo](https://open-meteo.com/en/docs/historical-forecast-api) (modelo ECMWF IFS).
- **Chuva registrada:** 126,8 mm em 24 horas até a manhã daquele dia, medidos pelo INMET na estação Santo Agostinho ([Climatempo/Terra](https://www.terra.com.br/noticias/climatempo/belo-horizonte-previsao-ainda-e-de-muita-chuva-por-mais-48-h,f02324b642a719dce357019c4da2b587rplnjicp.html)).

Serve para apresentar o sistema, não como prova de acerto: a chuva "prevista" vem de dados processados depois, e o dia foi escolhido por ser forte também no Open-Meteo.

## Como funciona

1. Consulta a chuva recente e a prevista no Open-Meteo.
2. Combina a chuva com o terreno de cada área de 500 m, por regras fixas.
3. Converte o índice em **Seguro**, **Atenção** ou **Perigo**, pelos limiares de `config/ecoalerta.toml`.

Se a fonte falhar ou os dados estiverem velhos, o site mostra **Dados indisponíveis**, nunca "Seguro".

## Limitações

- As regras não foram calibradas nem avaliadas: não encontramos ocorrências de alagamento com data, hora e local disponíveis publicamente. O modelo supervisionado depende delas.
- A chuva vem de um modelo meteorológico com resolução de cerca de 9 km, não de pluviômetros. Temporais fortes podem passar despercebidos: no recorde de 24/01/2020, com [171,8 mm medidos em 24 horas](https://www.wunderground.com/cat6/Southeastern-Brazil-Reeling-Record-Rains-Deadly-Floods), o Open-Meteo estima de 47 a 70 mm, e as regras não chegariam a "Perigo".
- **Não use para decisões de segurança.** Em emergência: Defesa Civil 199 ou Bombeiros 193.

## Desenvolvimento

`scripts/tarefas.ps1` também aceita `setup`, `lint`, `test` e `ciclo`. Para refazer a malha de áreas, com os CSVs da PBH em `data/raw/pbh/`: `.venv\Scripts\python scripts\gerar_malha.py`.

## Dados

Chuva: [Open-Meteo](https://open-meteo.com/) (CC BY 4.0). Bairros, regionais e cursos d'água: [Portal de Dados Abertos da PBH](https://dados.pbh.gov.br/). Mapa de fundo: © colaboradores do [OpenStreetMap](https://www.openstreetmap.org/copyright). Relevo: Copernicus DEM GLO-30. Detalhes em [docs/fontes-de-dados.md](docs/fontes-de-dados.md).
