# EcoAlerta BH — Requisitos

Fonte: Especificação de Requisitos e Relato da Prática de AI4RE (docs/originais/).

## Escopo

Aplicação web pública e responsiva que estima o risco de alagamento em Belo Horizonte para as próximas 3 horas. A cidade é dividida em áreas (células de grade ou trechos de vias). A cada ciclo (~30 min) um modelo supervisionado calcula a probabilidade de alagamento de cada área, que vira um de três níveis: **Seguro**, **Atenção** ou **Perigo**. As previsões são pré-computadas; o site só consulta resultados. As ocorrências históricas da Defesa Civil são os rótulos de treino.

Prioridades: **M** = obrigatório; **S** = desejável; **C** = se houver tempo.

**Fora do escopo:** app nativo, notificações push, rotas alternativas, cadastro de usuários, integração oficial com Defesa Civil ou BHTrans, Região Metropolitana, sensores próprios.

## Requisitos funcionais

### Consulta e visualização (cidadão)

| ID | Requisito | Prior. |
|---|---|---|
| RF01 | Mapa interativo de BH com o nível de risco de cada área, indicado por cor, ícone e rótulo textual. | M |
| RF02 | Busca por logradouro ou bairro, com autocompletar restrito aos limites de BH. | M |
| RF03 | Nível de risco (Seguro, Atenção ou Perigo) do local pesquisado, atual e para as próximas 3 horas. | M |
| RF04 | Explicação em linguagem simples dos fatores do risco (ex.: "Solo saturado: 85 mm de chuva nas últimas 72h"). | M |
| RF05 | Data e hora da última atualização dos dados de chuva e da previsão. | M |
| RF06 | Aviso permanente de que é estimativa probabilística, com links para canais oficiais (Defesa Civil 199, Bombeiros 193, SMS 40199). | M |
| RF07 | Página "Sobre o modelo" com dados usados, funcionamento, métricas e limitações. | M |
| RF08 | Uso da localização atual do dispositivo, mediante permissão do usuário. | S |
| RF09 | Lista das áreas atualmente classificadas como "Perigo". | S |

### Dados e modelo de IA

| ID | Requisito | Prior. |
|---|---|---|
| RF10 | Coletar periodicamente os dados das estações pluviométricas do Portal de Dados Abertos da PBH (e fontes complementares, se necessário). | M |
| RF11 | Coletar previsão de precipitação de API meteorológica pública (ex.: Open-Meteo ou INMET). | M |
| RF12 | Importar dados estáticos: relevo (modelo digital de elevação), hidrografia, limites de bairros e regionais, histórico de ocorrências da Defesa Civil. | M |
| RF13 | Validar os dados ingeridos (faltantes, outliers, estações inativas) e calcular variáveis derivadas (chuva acumulada 1h/24h/72h, declividade, distância a cursos d'água). | M |
| RF14 | Modelo baseline por regras (limiares de chuva + áreas historicamente afetadas) para comparação e fallback. | M |
| RF15 | Modelo supervisionado de classificação (ex.: LightGBM ou Random Forest) com tratamento de desbalanceamento de classes. | M |
| RF16 | Gerar previsões para todas as áreas em ciclos periódicos (ex.: 30 min), convertendo a probabilidade nos três níveis por limiares configuráveis. | M |
| RF17 | Relatório de avaliação do modelo por regional administrativa de BH. | M |
| RF18 | Pipeline reprodutível de retreinamento com novas ocorrências e versionamento do modelo. | S |

### Operação

| ID | Requisito | Prior. |
|---|---|---|
| RF19 | Exibir "Dados indisponíveis" quando os dados estiverem desatualizados além de um limite configurável, **nunca "Seguro" por padrão**. | M |
| RF20 | API REST pública, somente leitura, para consulta de risco por coordenada ou bairro. | C |

## Requisitos não funcionais

| ID | Categoria | Critério verificável | Prior. |
|---|---|---|---|
| RNF01 | Desempenho | Consulta de risco em até 2 s (p95); página inicial em até 3 s em 4G simulado (Lighthouse). | M |
| RNF02 | Escalabilidade | 500 usuários simultâneos com erro < 1% (k6 ou Locust), com previsões pré-computadas e cache. | M |
| RNF03 | Atualidade | Nova previsão publicada em até 30 min após a chegada de novos dados de chuva. | M |
| RNF04 | Usabilidade | Mobile-first, funcional a partir de 360 px; risco de um endereço em até 3 toques. | M |
| RNF05 | Acessibilidade | Critérios básicos da WCAG 2.1 AA; cor não pode ser o único indicador de risco. | M |
| RNF06 | Qualidade do modelo | Superar o baseline em PR-AUC e em recall da classe "Perigo" em teste temporal (treino com anos anteriores, teste com o mais recente). | M |
| RNF07 | Custo do erro | Na calibração, falsos negativos em "Perigo" são mais graves que falsos positivos. | M |
| RNF08 | Equidade | Medir e reportar o recall por regional; disparidades acima de 15 p.p. devem ser justificadas ou mitigadas. | M |
| RNF09 | Transparência | Publicar Model Card (propósito, dados, métricas, limitações) e documentação das fontes de dados. | M |
| RNF10 | Rastreabilidade | Cada previsão registra a versão do modelo e o horário dos dados de entrada. | M |
| RNF11 | Privacidade (LGPD) | Sem cadastro, sem armazenar localização do usuário, sem cookies de rastreamento, logs anonimizados. | M |
| RNF12 | Segurança | HTTPS obrigatório, limite de requisições na API, credenciais fora do repositório. | M |
| RNF13 | Manutenibilidade | Testes automatizados (cobertura ≥ 60% no backend), integração contínua, treino reproduzível com dependências fixadas. | S |
| RNF14 | Implantação e custo | Serviços em contêineres Docker, deploy documentado, camadas gratuitas de nuvem. | M |

## Decisões vindas da prática de AI4RE

- **Falha segura (RF19):** sem dados válidos o sistema nunca mostra "Seguro".
- **Equidade mensurável (RNF08):** recall por regional, não um "evitar vieses" genérico.
- **Baseline e custo do erro (RF14, RNF07):** sem baseline não se demonstra que a IA agrega valor; deixar de alertar é pior que alarme falso.
- **Relatos de usuários de aplicativos ficam fora do treino:** reintroduziriam o viés de notificação de bairros com mais usuários.
- **Toda fonte de dados sugerida por IA precisa ser verificada no portal de origem:** na prática de AI4RE um modelo inventou "sensores de nível d'água da PBH", que não existem.
