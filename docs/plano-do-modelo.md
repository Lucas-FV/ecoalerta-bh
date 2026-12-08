# EcoAlerta BH — Plano do modelo de IA

Fonte: Seção 2 do Plano de Execução dos Testes (docs/originais/).

**Regra de produção:** uma versão do modelo só vai para produção se superar o baseline por regras em PR-AUC e em recall da classe "Perigo" no teste temporal, sem disparidade de recall acima de 15 p.p. entre regionais sem justificativa (RNF06, RNF08). Quem aprova é o responsável pelo projeto (Lucas), nunca um processo automático.

## 1. Datasets

| Dataset | Fonte | Uso no modelo | Req. |
|---|---|---|---|
| Ocorrências de alagamento | Histórico da Defesa Civil de BH | Rótulos (área + data/hora com alagamento) | RF12 |
| Chuva observada | Estações pluviométricas do Portal de Dados Abertos da PBH | Chuva acumulada 1h/24h/72h | RF10 |
| Previsão de chuva | API pública (Open-Meteo ou INMET) | Chuva prevista para as próximas 3h | RF11 |
| Relevo | Modelo digital de elevação | Altitude e declividade da área | RF12 |
| Hidrografia | Base cartográfica de cursos d'água | Distância ao curso d'água mais próximo | RF12 |
| Limites territoriais | Bairros e regionais da PBH | Regional de cada área (equidade) | RF12, RNF08 |

Critérios de seleção:

- Só fontes públicas, documentadas e **verificadas manualmente no portal de origem antes do uso**.
- Período histórico com cobertura simultânea de ocorrências e de chuva observada; anos sem estações ativas suficientes ficam fora.
- Relatos de usuários de aplicativos ficam fora do treino (viés de notificação).
- Cada fonte registrada em docs/fontes-de-dados.md com origem, data de extração e licença (RNF09).

## 2. Tratamento dos dados

1. **Validação (RF13):** faltantes, outliers (ex.: chuva horária fisicamente implausível) e estações inativas, com relatório por execução.
2. **Imputação:** falhas curtas de uma estação preenchidas por vizinhas ponderadas pela distância; falhas longas tornam a estação indisponível no período.
3. **Associação espacial:** cada área recebe a chuva da estação mais próxima ou interpolada, além de altitude, declividade, distância a cursos d'água e regional.
4. **Variáveis derivadas:** chuva acumulada 1h, 24h e 72h; chuva prevista 3h; declividade; distância à hidrografia.
5. **Rotulagem:** área positiva numa janela de 3h se houver ocorrência registrada nela; o resto é negativo.
6. **Desbalanceamento (RF15):** pesos de classe ou subamostragem de negativos, **só no conjunto de treino**.
7. **Sem vazamento:** nenhuma variável usa informação posterior ao instante da previsão; as variáveis são calculadas com **o mesmo código** do ciclo de produção.

## 3. Divisão temporal

Nunca aleatória.

- **Treino:** anos mais antigos.
- **Validação:** ano seguinte; ajusta hiperparâmetros e os limiares de Atenção e Perigo.
- **Teste:** ano mais recente; usado **uma única vez** na avaliação final (RNF06).
- Validação cruzada dentro do treino em janelas deslizantes; períodos de um mesmo evento de chuva não são divididos entre conjuntos.

## 4. Métricas e critérios de aceite

| Métrica | Critério | Req. |
|---|---|---|
| PR-AUC no teste temporal | Maior que a do baseline | RNF06 |
| Recall da classe "Perigo" | Maior que o do baseline | RNF06 |
| Custo do erro na calibração | Limiares escolhidos minimizando uma função de custo em que falso negativo em "Perigo" pesa mais que falso positivo | RNF07 |
| Recall por regional | Diferença máxima de 15 p.p., ou justificada/mitigada | RNF08 |
| Calibração (Brier e curva de confiabilidade) | Probabilidade coerente com a frequência observada | RF16 |
| Precisão e F1 por nível | Reportadas no Model Card | RNF09 |

## 5. Validação antes de produção

1. **Comparação com o baseline (RF14):** relatório lado a lado com PR-AUC, recall de "Perigo" e matriz de confusão.
2. **Relatório por regional (RF17, RNF08):** recall, precisão e taxa de falsos negativos para cada uma das 10 regionais de BH (as 9 tradicionais e o Hipercentro, conforme o arquivo da PBH).
3. **Robustez:** estação faltante, chuva extrema acima do histórico, dados atrasados — o modelo não pode colapsar para "Seguro".
4. **Testes metamórficos:** mais chuva acumulada na mesma área nunca reduz o nível; áreas mais altas e mais distantes de cursos d'água, com a mesma chuva, não podem ter risco maior sem explicação.
5. **Retrospectiva de eventos:** tempestades relevantes do ano de teste, incluindo Av. Vilarinho e Av. Teresa Cristina; as áreas atingidas precisam estar em "Perigo" antes da ocorrência.
6. **Explicabilidade (RF04):** por amostragem, os fatores exibidos correspondem às variáveis de maior contribuição (SHAP).
7. **Revisão humana e versionamento (RF18, RNF10):** o humano aprova; a versão recebe número único registrado em cada previsão; havendo regressão, mantém-se a anterior.
8. **Monitoramento:** novas ocorrências comparadas com as previsões para acompanhar o recall real; alimentam o retreinamento.

## 6. Explicações (RF04)

Montadas por **frases-modelo** preenchidas a partir dos fatores SHAP de maior contribuição, **sem LLM**, para não haver frases inventadas. Ex.: `solo_saturado` → "Solo saturado: {chuva_72h:.0f} mm de chuva nas últimas 72h".
