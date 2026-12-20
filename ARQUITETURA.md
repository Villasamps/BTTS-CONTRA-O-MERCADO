# Arquitetura enxuta

```text
CSVs originais (imutáveis)
        |
        v
Ingestão + hashes + inventário
        |
        v
Validação de esquema / elegibilidade / duplicidades
        |
        v
Classificação SIM/NÃO em abertura e fechamento
        |
        +--> Faixas de odds e spread
        +--> Movimento / troca de favorito
        +--> Competição e temporada
        +--> Simulação financeira
        +--> Calibração e probabilidades sem margem
        |
        v
Validação cronológica fora da amostra
        |
        v
Relatório e diário de decisões
```

## Componentes
- `ingest.py`: lê fontes, calcula SHA-256, conta ausências, odds inválidas, elegibilidade e chaves duplicadas.
- `core.py`: classificação de favorito/contrário, BTTS observado, margem, probabilidade normalizada e P/L.
- `analysis.py`: relatórios de abertura/fechamento, grupos e movimento.
- `validation.py`: divisão cronológica e verificação de sobreposição.
- `cli.py`: comandos reprodutíveis.
- `tests/`: testes unitários dos cálculos centrais.

## Não construir agora
Painel web, API de odds, scraping de casas, banco de dados remoto, agentes autônomos, integração com planilhas e execução de apostas. Só considerar depois de validar a base e a hipótese.
