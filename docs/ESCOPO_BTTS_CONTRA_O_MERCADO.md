# BTTS CONTRA O MERCADO

## Identidade
Projeto independente, com desenvolvimento próprio de dados, motor estatístico,
metodologia, testes, previsões e auditoria.

## Separação obrigatória
Este projeto não integra nem depende dos antigos agentes BTTS 1, 2, 3, 4 e 5,
das listas desses agentes ou do Auditor Central do projeto anterior.

Não fazem parte da arquitetura deste projeto:
- Integração dos agentes antigos;
- Consolidação das cinco listas;
- Banco compartilhado entre os agentes antigos;
- Sincronização de dados pertencentes ao projeto anterior.

## Estrutura própria
O projeto utiliza sua própria base histórica, seu motor estatístico e seus
relatórios. A base operacional tem corte temporal a partir de 01/01/2020,
mantendo os dados históricos originais preservados.

## Princípios de validação
1. Separar frequência histórica de previsão preditiva.
2. Não usar o resultado da partida para construir uma previsão retrospectiva.
3. Em testes preditivos, utilizar somente dados disponíveis antes da partida.
4. Preservar previsões originais e seus horários de registro.
5. Calcular acertos e erros conforme o mercado efetivamente previsto.
6. Não inventar xG, xGA, odds ou dados ausentes.
7. Não declarar rentabilidade sem odds, regras de entrada e critérios de liquidação.
8. Não alterar a metodologia oficial silenciosamente.
9. Documentar limitações, erros e resultados dos testes.

## Foco de desenvolvimento
- Qualidade e integridade da base;
- Motor estatístico independente;
- Método BTTS próprio;
- Backtest temporal sem vazamento de informação;
- Registro pré-jogo;
- Auditoria pós-jogo;
- Análise de assertividade e rentabilidade;
- Documentação e reprodutibilidade.
