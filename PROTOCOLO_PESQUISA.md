# Protocolo de Pesquisa — BTTS Contra o Mercado

## Pergunta central
Em que condições o lado de maior odd no par BTTS SIM/NÃO consegue superar o lado favorito do mercado e, quando isso ocorre, a odd disponível compensa o risco?

## Conceitos
- Favorito: menor odd entre SIM e NÃO no mesmo snapshot.
- Contrário: maior odd.
- Quebra: o resultado real corresponde ao lado contrário.
- Confirmação: o resultado real corresponde ao favorito.
- Empate: odds iguais dentro da tolerância numérica definida; não entra no denominador de favorito definido.
- SIM real: FTHG > 0 e FTAG > 0.
- NÃO real: pelo menos um dos dois marcou zero.

## Snapshots
Abertura e fechamento nunca são misturados. São dois estudos paralelos. O fechamento pode ser usado como referência de eficiência final, mas não deve ser tratado como informação disponível na abertura.

## Métricas mínimas
Contagem, taxa de quebra, taxa de confirmação, odds média do contrário, taxa de equilíbrio, lucro líquido por stake fixa, ROI, margem implícita, probabilidades sem margem e intervalo de confiança.

## Hipóteses secundárias
1. A taxa de quebra depende da odd do favorito.
2. A taxa de quebra depende do spread entre as odds.
3. O comportamento muda quando SIM ou NÃO é favorito.
4. A abertura difere do fechamento.
5. Mudança de favorito entre abertura e fechamento é informativa.
6. Os efeitos variam por competição e temporada.

## Proteções contra vieses
- Definir cortes antes de avaliar resultados confirmatórios.
- Relatar denominadores e amostras pequenas.
- Corrigir ou ao menos sinalizar múltiplas comparações.
- Separar descoberta de validação temporal.
- Não usar informação pós-jogo em variáveis pré-jogo.
- Não escolher retrospectivamente apenas jogos vencedores.
- Não converter taxa de quebra em rentabilidade.
- Não chamar correlação de causalidade.
- Não afirmar intenção das casas.

## Limitações atuais
Os CSVs descritos no Registro-Mestre não têm bookmaker nem timestamp individual de captura. A comparabilidade de preços precisa ser esclarecida. Uma cotação agregada não é necessariamente executável por um apostador.

## Critério para qualquer gatilho futuro
Nenhum gatilho será aprovado apenas por taxa de acerto. Exigir:
- resultado positivo líquido após margem e preço realista;
- tamanho de amostra suficiente;
- estabilidade entre temporadas/competições;
- desempenho em período fora da amostra;
- intervalo de incerteza compatível com a hipótese;
- ausência de dependência de um único campeonato ou faixa estreita;
- registro prospectivo antes do evento.
