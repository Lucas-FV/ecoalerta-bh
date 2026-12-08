# EcoAlerta BH — Arquitetura

Fonte: Especificação da Publicação do Software e Roadmap, adaptada para um desenvolvedor só e para rodar **primeiro localmente**. A publicação na nuvem é a última fase e é opcional.

> **Demo atual:** roda sem banco, API ou Docker. `pipeline/demo.py` executa o ciclo a cada 30 min e serve o site e o GeoJSON; o modo temporal (`?modo=temporal`) reproduz um dia passado, e seu GeoJSON leva `"demonstracao": true`, que obriga a faixa de aviso no site. Na versão pública, o GitHub Actions faz o ciclo e publica no GitHub Pages (`.github/workflows/publicar.yml`). O baseline por regras preenche `probabilidade_3h` com um índice de 0 a 1 não calibrado. O restante deste documento descreve o sistema completo.

## Princípio

Nenhuma previsão é calculada na requisição do usuário. A cada ciclo de 30 min o pipeline gera um **arquivo GeoJSON** com o risco de todas as áreas; o site só lê esse arquivo. Assim o pico de acessos numa tempestade não depende de servidor de aplicação (RNF02).

```
Fontes de dados ──► Pipeline + modelo ──► Postgres/PostGIS + previsoes.geojson ──► Site estático
(PBH, Open-Meteo,    (Python, a cada        (histórico e rastreabilidade;          (React + Leaflet)
 bases estáticas)     30 min)                arquivo servido como estático)        API FastAPI opcional
```

## Pastas

```text
ecoalerta-bh/
├── docs/                    # requisitos, casos de teste, plano do modelo, arquitetura
├── contracts/               # previsao.schema.json + exemplo.geojson
├── ecoalerta/               # pacote Python compartilhado (features, níveis, baseline, explicações, config)
├── pipeline/                # coleta, validação, ciclo de previsão, publicação do GeoJSON
├── model/                   # treino, avaliação, relatórios por regional, model card
├── api/                     # FastAPI (RF20)
├── web/                     # React + Vite + TypeScript + Leaflet; e2e Playwright
├── loadtest/                # k6
├── infra/                   # Dockerfiles, docker-compose.yml
├── scripts/                 # utilitários (spike de dados, checagens)
├── data/                    # dados baixados (no .gitignore; só data/README.md versionado)
└── .github/workflows/       # CI
```

O pacote `ecoalerta/` existe para que treino e produção calculem as variáveis com **o mesmo código** (prevenção de vazamento).

## Tecnologias

| Camada | Local (fases 0–7) | Nuvem (fase 8, opcional, custo zero) |
|---|---|---|
| Interface | React + Vite + TypeScript, Leaflet + OpenStreetMap; busca por índice local de bairros/logradouros extraído da base da PBH (sem API de geocodificação externa) | Cloudflare Pages |
| Arquivo de previsões | `web/public/previsoes.geojson` (ou servido pelo nginx do compose) | Cloudflare R2 com cache de 5 min na CDN |
| Pipeline | Python 3.12 (pandas, GeoPandas), comando `scripts/tarefas.ps1 ciclo` / agendamento local | Google Cloud Run Jobs + Cloud Scheduler nos minutos :07 e :37 |
| API | FastAPI + slowapi (limite por IP) | Cloud Run (0 a 3 instâncias) |
| Banco | Postgres + PostGIS no docker compose | Supabase (500 MB; retenção de 90 dias das previsões) |
| Modelo | scikit-learn, LightGBM, SHAP, MLflow local; artefato versionado `model/artifacts/modelo-vX.Y.Z` | mesmo artefato embutido na imagem do job |
| CI | GitHub Actions: ruff, pytest (cobertura ≥ 60%), build do web, Playwright | + build das imagens e deploy |
| Operação | logs estruturados sem dados pessoais | Cloud Logging, UptimeRobot, Cloudflare Web Analytics (sem cookies) |

Fontes externas: Portal de Dados Abertos da PBH (chuva, limites territoriais, ocorrências) e Open-Meteo (previsão; gratuito para uso não comercial com atribuição CC BY 4.0; uma chamada em lote por ciclo). INMET como reserva. **Todas precisam ser verificadas antes do uso** (docs/fontes-de-dados.md).

## Contrato do GeoJSON

É a fronteira entre pipeline e interface. Fica em `contracts/previsao.schema.json` (JSON Schema) com um `contracts/exemplo.geojson` de 5+ áreas falsas, usado pelo front até o pipeline real existir.

```json
{
  "type": "FeatureCollection",
  "gerado_em": "2026-12-15T14:07:00-03:00",
  "chuva_observada_ate": "2026-12-15T14:00:00-03:00",
  "previsao_meteo_ate": "2026-12-15T17:00:00-03:00",
  "versao_modelo": "modelo-v1.0.0",
  "limite_idade_min": 60,
  "features": [{
    "type": "Feature",
    "geometry": { "type": "Polygon", "coordinates": [] },
    "properties": {
      "area_id": "A-0412",
      "bairro": "Venda Nova",
      "regional": "Venda Nova",
      "status": "ok",
      "nivel_atual": "Atencao",
      "nivel_3h": "Perigo",
      "probabilidade_3h": 0.71,
      "fatores": [
        { "codigo": "solo_saturado", "texto": "Solo saturado: 85 mm de chuva nas últimas 72h" }
      ]
    }
  }]
}
```

- `status`: `ok` | `indisponivel`. Com `indisponivel`, `nivel_*` e `probabilidade_3h` são `null`.
- Níveis: `Seguro` | `Atencao` | `Perigo` (sem acento no dado; o front exibe "Atenção").
- **Falha segura em duas barreiras (RF19):** o pipeline marca `indisponivel` quando os dados estão velhos ou faltando; o front também calcula a idade de `gerado_em` e mostra "Dados indisponíveis" se passar de `limite_idade_min`, mesmo que o arquivo diga `ok`.

## Configuração

Tudo configurável em `config/ecoalerta.toml` (limiares de Atenção/Perigo, limite de idade dos dados, tamanho da malha, URLs das fontes). Segredos só em `.env` (fora do git) com `.env.example` versionado.

## Riscos

| Risco | Mitigação |
|---|---|
| Fonte fora do ar durante a chuva | Fonte reserva (INMET); sem dados válidos → "Dados indisponíveis" (RF19) |
| Cobrança inesperada na nuvem | Só camadas gratuitas, alerta de orçamento US$ 1, máximo de instâncias; recursos de nuvem são criados só manualmente |
| Pausa do plano gratuito do Supabase | Escrita a cada ciclo; backup diário |
| Uso indevido da API | HTTPS, limite de requisições, somente leitura, sem dados pessoais |
