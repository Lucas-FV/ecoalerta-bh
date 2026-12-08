# EcoAlerta BH — Casos de teste

Fonte: Plano de Execução dos Testes (docs/originais/). Critérios do modelo em docs/plano-do-modelo.md.

Convenção: o teste automatizado de um caso leva o ID no nome, ex.: `test_cti_07_fronteira_dos_limiares` (pytest) ou `test('CTU-13 dados indisponíveis', ...)` (Playwright).

Coluna **Auto?**: `sim` = automatizável no repositório; `manual` = exige pessoas ou ferramenta externa (registrar o resultado em docs/resultados-manuais.md).

## Integração do modelo (CTI)

A integração é aprovada quando o fluxo dados → modelo → previsão publicada → API → interface produz o nível correto, rastreável e atualizado, e quando qualquer falha resulta em "Dados indisponíveis", nunca em "Seguro".

| ID | Caso | Pré-condição / entrada | Resultado esperado | Req. | Auto? |
|---|---|---|---|---|---|
| CTI-01 | Coleta periódica de chuva | Portal da PBH disponível; ciclo agendado | Dados de todas as estações ativas gravados com horário de coleta | RF10 | sim (com fixture/mocks) |
| CTI-02 | Coleta da previsão meteorológica | API de previsão disponível | Chuva prevista para as próximas 3h gravada por área | RF11 | sim |
| CTI-03 | Carga dos dados estáticos | Relevo, hidrografia, bairros, regionais e ocorrências | Toda área associada a bairro, regional, altitude, declividade e distância a cursos d'água | RF12 | sim |
| CTI-04 | Validação de dados ingeridos | Lote com valor faltante, outlier e estação inativa | Registros inválidos sinalizados e tratados; relatório de qualidade gerado | RF13 | sim |
| CTI-05 | Cálculo das variáveis derivadas | Série de chuva conhecida (ex.: 85 mm em 72h) | Acumulados 1h, 24h e 72h idênticos ao cálculo manual | RF13 | sim |
| CTI-06 | Previsões para todas as áreas | Dados válidos e modelo carregado | Uma previsão por área, sem faltar áreas, probabilidade entre 0 e 1 | RF16 | sim |
| CTI-07 | Probabilidade → nível | Probabilidades nas fronteiras dos limiares | Nível correto de cada lado do limiar | RF16 | sim |
| CTI-08 | Alteração de limiares | Limiares alterados na configuração | Próximo ciclo usa os novos limiares sem mudança de código | RF16 | sim |
| CTI-09 | Tempestade sintética | Chuva intensa em área historicamente afetada | Área classificada como "Perigo" no ciclo seguinte | RF15, RF16 | sim |
| CTI-10 | Cenário sem chuva | 72h sem chuva em toda a cidade | Todas as áreas em "Seguro" | RF15, RF16 | sim |
| CTI-11 | Prazo de publicação | Chegada de novo lote de chuva | Nova previsão publicada em até 30 min | RNF03 | sim (tempo do ciclo) |
| CTI-12 | Dados desatualizados | Fonte de chuva sem atualização além do limite | Áreas exibem "Dados indisponíveis", nunca "Seguro" | RF19 | sim |
| CTI-13 | Falha da API de previsão | API meteorológica fora do ar | Ciclo registra a falha e aplica a falha segura; nenhum "Seguro" padrão | RF11, RF19 | sim |
| CTI-14 | Falha do modelo supervisionado | Arquivo do modelo ausente ou corrompido | Usa o baseline como fallback e registra o evento | RF14 | sim |
| CTI-15 | Rastreabilidade | Qualquer previsão publicada | Registro contém versão do modelo e horário dos dados de entrada | RNF10 | sim |
| CTI-16 | Explicação dos fatores | Previsão "Perigo" com solo saturado | Texto simples coerente com as variáveis de maior contribuição | RF04 | sim |
| CTI-17 | Troca de versão do modelo | Nova versão aprovada | Previsões registram a nova versão; reversão para a anterior funciona | RF18, RNF10 | sim |
| CTI-18 | Reprodutibilidade do treino | Mesmo dataset, código e dependências fixadas | Modelo com as mesmas métricas do treino original | RF18, RNF13 | sim |
| CTI-19 | Replay de tempestade histórica | Dias reais com ocorrências no ano de teste, incluindo Av. Vilarinho e Av. Teresa Cristina | Áreas com ocorrência em "Atenção" ou "Perigo" antes do horário registrado | RNF06 | sim (com dados reais) |
| CTI-20 | API por coordenada e bairro | Coordenada e bairro válidos | Resposta com nível, horário dos dados e versão do modelo | RF20 | sim |
| CTI-21 | Consulta fora de BH | Coordenada fora do município | Erro claro: local não coberto | RF02, RF20 | sim |
| CTI-22 | Tempo de resposta | 100 consultas variadas | p95 ≤ 2 s | RNF01 | sim |
| CTI-23 | Carga e pico | 500 usuários simultâneos, incluindo pico de 0 a 500 em 1 min (k6) | Erro < 1%, servido pelas previsões pré-computadas e cache | RNF02 | sim (k6) |
| CTI-24 | Segurança da API | Requisições acima do limite; acesso via HTTP | Limite aplicado; redirecionamento para HTTPS | RNF12 | sim / deploy |
| CTI-25 | Logs sem dados pessoais | Consultas com localização | Logs sem coordenadas do usuário nem identificadores | RNF11 | sim |
| CTI-26 | Deploy em contêineres | Ambiente novo seguindo a documentação | Todos os serviços sobem via Docker e o fluxo completo funciona | RNF14 | sim (docker compose) |

## Interação com o usuário (CTU)

A interface é aprovada quando o cidadão identifica o risco de um endereço em até 3 toques, entende que é uma estimativa e sabe a quem recorrer, inclusive em 360 px e com tecnologias assistivas.

| ID | Caso | Passos / entrada | Resultado esperado | Req. | Auto? |
|---|---|---|---|---|---|
| CTU-01 | Mapa de risco | Abrir a página inicial | Mapa de BH com cada área indicada por cor, ícone e rótulo textual | RF01, RNF05 | sim |
| CTU-02 | Busca por logradouro | Digitar parte de um nome de rua | Autocompletar sugere só endereços de BH | RF02 | sim |
| CTU-03 | Busca por bairro | Digitar e selecionar um bairro | Mapa centraliza no bairro e mostra o nível | RF02, RF03 | sim |
| CTU-04 | Busca fora de BH | Digitar endereço de Contagem | Nenhuma sugestão fora do município; mensagem de local não coberto | RF02 | sim |
| CTU-05 | Risco atual e 3 horas | Selecionar um local | Nível atual e para as próximas 3 horas | RF03 | sim |
| CTU-06 | Explicação simples | Detalhe de uma área em "Perigo" | Fatores em frase simples, ex.: "Solo saturado: 85 mm de chuva nas últimas 72h" | RF04 | sim |
| CTU-07 | Data e hora | Abrir qualquer resultado | Horário da última atualização da chuva e da previsão visível | RF05 | sim |
| CTU-08 | Aviso e canais oficiais | Navegar por todas as telas | Aviso sempre visível, com Defesa Civil 199, Bombeiros 193 e SMS 40199 | RF06 | sim |
| CTU-09 | Página "Sobre o modelo" | Acessar a página | Dados usados, funcionamento, métricas, limitações e Model Card | RF07, RNF09 | sim |
| CTU-10 | Localização permitida | "Usar minha localização" e permitir | Risco da posição atual exibido | RF08 | sim |
| CTU-11 | Localização negada | Negar a permissão | Mensagem orientando a busca manual; nenhum erro | RF08 | sim |
| CTU-12 | Lista de áreas em "Perigo" | Abrir a lista | Todas as áreas em "Perigo"; lista vazia com mensagem adequada | RF09 | sim |
| CTU-13 | Dados indisponíveis | Simular dados desatualizados | Área mostra "Dados indisponíveis" com explicação, nunca "Seguro" | RF19 | sim |
| CTU-14 | Risco em até 3 toques | Celular 360 px: acessa, busca "Av. Vilarinho", lê nível e explicação | Nível e explicação em até 3 toques | RNF04 | sim |
| CTU-15 | Layout 360 px | Todas as telas em 360 px | Sem rolagem horizontal; textos e botões legíveis e tocáveis | RNF04 | sim |
| CTU-16 | Cor não é o único indicador | Escala de cinza / simulação de daltonismo | Nível identificável por ícone e rótulo | RNF05 | sim |
| CTU-17 | Leitor de tela e teclado | NVDA/TalkBack e só teclado | Busca, resultado e avisos acessíveis e anunciados | RNF05 | parcial (teclado sim; leitor manual) |
| CTU-18 | Contraste e varredura | axe e Lighthouse | Nenhuma violação crítica da WCAG 2.1 AA | RNF05 | sim |
| CTU-19 | Desempenho da página inicial | Lighthouse em 4G simulado | Carregamento em até 3 s | RNF01 | sim |
| CTU-20 | Sem cadastro e rastreamento | Usar o site e inspecionar cookies e armazenamento | Nenhum cadastro, nenhum cookie de rastreamento, localização não salva | RNF11 | sim |
| CTU-21 | Compreensão dos níveis | Participantes explicam Seguro/Atenção/Perigo | ≥ 80% interpretam corretamente | RF03, RF04 | manual |
| CTU-22 | Caráter probabilístico | Participantes dizem se a previsão é garantida | ≥ 80% reconhecem estimativa e citam um canal oficial | RF06 | manual |
| CTU-23 | Confiança na explicação | Nota de 1 a 5 para a explicação | Média ≥ 4 em clareza | RF04 | manual |
| CTU-24 | Satisfação geral | Questionário SUS | SUS ≥ 70 | RNF04 | manual |

## Critérios de saída

- Todos os casos automatizáveis ligados a requisitos M passando.
- Modelo superior ao baseline (RNF06) e disparidade por regional dentro de 15 p.p. ou justificada (RNF08).
- Nenhum defeito crítico aberto. **Defeito crítico:** exibir "Seguro" sem dados válidos, impedir a consulta de risco ou expor dados pessoais.

## Ferramentas

pytest (cobertura ≥ 60%), scikit-learn, LightGBM, SHAP, Playwright, axe, Lighthouse, k6, GitHub Actions, Docker.
