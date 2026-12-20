# Inventário de conhecimento consolidado

## Núcleo específico do projeto
- Hipótese: o lado de maior odd pode ter padrões de quebra sob determinadas condições de preço, competição e movimento.
- A menor odd é apenas uma referência probabilística relativa, não garantia.
- O objetivo é pesquisar comportamento do mercado, não simplesmente prever BTTS.
- Taxa de quebra, acurácia, probabilidade implícita, EV e ROI são medidas diferentes.
- Odds abertura e fechamento precisam de análises independentes.
- Margem do par = 1/odd_SIM + 1/odd_NAO - 1.
- Probabilidade proporcional sem margem = inversa da odd dividida pela soma das duas inversas.
- A taxa de quebra precisa ser comparada com o ponto de equilíbrio da odd realmente apostável.
- Descoberta e validação fora da amostra precisam ser cronológicas.
- Sem bookmaker e timestamp, não presumir preço executável ou comparável.

## Documentos e estudos encontrados
1. Registro_Mestre_BTTS_Contra_o_Mercado_v0.1.docx — documento conceitual; descreve 6 CSVs, 31.250 linhas e 20.699 elegíveis preliminares.
2. BTTS_CONTRA_O_MERCADO_BANCO_CENTRAL_v1.1_VALIDADO.xlsx — planilha posterior que declara 7 CSVs, 37.032 linhas e 25.121 elegíveis; números ainda precisam de reprodução independente nos CSVs.
3. Buhagiar, Cortis & Newall (2018), "Why do some soccer bettors lose more money than others?" — evidencia favorite-longshot bias no futebol e observa que odds de casas foram melhores preditoras de longshots que favoritos no Brier Score; não é estudo específico do mercado BTTS.
4. Daunhawer, Schoch & Kosub, "Biases in the Football Betting Market" — analisa favorite-longshot e away-favorite bias em múltiplas casas; resultados mostram que estratégias ingênuas não bastam para superar o mercado em geral, embora possam reduzir perdas em alguns recortes. Não é estudo específico de BTTS.
5. Documentos antigos do ANALISTA BTTS PRO e protocolos SIM/NÃO — úteis como aprendizado sobre registro imutável, evidência, refutação e calibração, mas não transferir pesos V3.0 para o laboratório de mercado.

## Aprendizados que devem ser preservados
- Registrar previsão antes do evento e não reescrever após o resultado.
- Distinguir observado, estimado, hipótese e dado indisponível.
- Procurar evidência contrária à hipótese inicial.
- Reportar confiança e qualidade de evidência separadamente da direção.
- Preservar o histórico de versões e decisões.
- Não escolher filtros retrospectivamente sem marcar como exploratórios.

## Conflitos a resolver
- 6 fontes/31.250/20.699 versus 7 fontes/37.032/25.121.
- Premier League aparece na planilha posterior mas não no inventário original de seis CSVs.
- Odds BTTS vazias nas linhas iniciais amostradas da planilha, apesar dos totais de elegibilidade declarados.
- Contagens de quebras reportadas em análises antigas precisam de recálculo a partir dos dados-fonte.
