# Etapa 7: histórias 5 a 8 e 10

## Decisões

- O limite de itens na entrega conta somente empréstimos em andamento da mesma categoria do pedido.
- A entrega usa o limite guardado no pedido quando ele foi criado, sem ser afetado por alterações posteriores na categoria.

- O período dos empréstimos atrasados filtra pela data prevista de devolução.
- O uso do equipamento é contado por empréstimos com entrega registrada cuja data de entrega cai no período. Em andamento e devolvidos contam como entregues; outros status ficam fora.
- Os equipamentos são ordenados pela quantidade de empréstimos em ordem decrescente. Empates são ordenados por nome e código de patrimônio.