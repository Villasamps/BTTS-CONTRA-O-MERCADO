# BTTS CONTRA O MERCADO — Laboratório v1.0

Laboratório de pesquisa independente para estudar o lado de maior odd no mercado BTTS SIM/NÃO.

## Estado
- Estrutura técnica inicial: implementada.
- Regras de pesquisa: documentadas.
- Testes automatizados: incluídos.
- Base histórica real: ainda precisa ser colocada em `data/raw/`.
- Resultados financeiros e gatilhos: não aprovados.

## Instalação
Requer Python 3.10+; não usa dependências externas.

```bash
python -m unittest discover -s tests -v
```

## Uso
Coloque os CSVs originais, sem editar, em `data/raw/`. O sistema aceita arquivos com colunas:
`Date, country, league, Season, HomeTeam, AwayTeam, FTHG, FTAG,
bts_yes_open, bts_no_open, bts_yes_close, bts_no_close`.

Execute:

```bash
python -m btts_market.cli audit data/raw --out reports
python -m btts_market.cli analyze data/raw --out reports
```

Os CSVs não são sobrescritos. Os relatórios são derivados e podem ser regenerados.

## Regras fundamentais
1. Menor odd = favorito de mercado; maior odd = lado contrário.
2. Abertura e fechamento são analisados separadamente.
3. Empates de odds ficam fora da taxa de quebra e são reportados à parte.
4. Ausência de odds nunca é convertida em zero nem estimada.
5. Quebra é acerto do lado contrário, não sinônimo de BTTS SIM.
6. Taxa de quebra não é ROI.
7. ROI usa a odd efetiva do lado contrário e stake fixa.
8. Não há progressão de stake.
9. Descoberta e validação temporal são separadas.
10. Nenhum gatilho operacional está aprovado.

## Limitação dos dados históricos
Os documentos anteriores descrevem seis CSVs/31.250 linhas/20.699 elegíveis e uma planilha posterior com sete CSVs/37.032 linhas/25.121 elegíveis. Esses números não são tratados como reconciliados. O inventário real será calculado quando os CSVs originais forem fornecidos.
