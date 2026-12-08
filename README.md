# EcoAlerta BH

Demo que estima o risco de alagamento em cada área de Belo Horizonte para as próximas 3 horas.

![Mapa de Belo Horizonte com o nível de risco de cada regional](docs/tela.png)

## Como rodar

No Windows, com Python 3 (comando `py`), Node.js 22 e internet:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/tarefas.ps1 demo
```

O navegador abre em <http://127.0.0.1:8080>. A primeira execução instala as dependências dentro da pasta do projeto. A previsão é refeita a cada 30 minutos enquanto o terminal ficar aberto; `Ctrl+C` encerra.

## Como funciona

1. Consulta a chuva recente e a prevista no Open-Meteo.
2. Combina a chuva com o terreno de cada área de 500 m, por regras fixas.
3. Converte o índice em **Seguro**, **Atenção** ou **Perigo**, pelos limiares de `config/ecoalerta.toml`.

Se a fonte falhar ou os dados estiverem velhos, o site mostra **Dados indisponíveis**, nunca "Seguro".

## Limitações

- As regras não foram calibradas nem avaliadas: não encontramos ocorrências de alagamento com data, hora e local disponíveis publicamente. O modelo supervisionado depende delas.
- A chuva vem de um modelo meteorológico com resolução de cerca de 9 km, não de pluviômetros. Temporais localizados podem passar despercebidos.
- **Não use para decisões de segurança.** Em emergência: Defesa Civil 199 ou Bombeiros 193.

## Desenvolvimento

`scripts/tarefas.ps1` também aceita `setup`, `lint`, `test` e `ciclo`. Para refazer a malha de áreas: `.venv\Scripts\python scripts\gerar_malha.py`.

## Dados

Chuva: [Open-Meteo](https://open-meteo.com/) (CC BY 4.0). Limites e cursos d'água: © colaboradores do [OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL). Relevo: Copernicus DEM GLO-30. Detalhes em [docs/fontes-de-dados.md](docs/fontes-de-dados.md).
