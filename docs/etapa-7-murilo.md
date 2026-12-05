# Etapa 7: histórias 5 a 8 e 10

## Decisões

- O limite de itens na entrega conta somente empréstimos em andamento da mesma categoria do pedido.
- A entrega usa o limite guardado no pedido quando ele foi criado, sem ser afetado por alterações posteriores na categoria.

- O período dos empréstimos atrasados filtra pela data prevista de devolução.
- O uso do equipamento é contado por empréstimos com entrega registrada cuja data de entrega cai no período. Em andamento e devolvidos contam como entregues; outros status ficam fora.
- Os equipamentos são ordenados pela quantidade de empréstimos em ordem decrescente. Empates são ordenados por nome e código de patrimônio.
- A entrega também é recusada se o equipamento estiver fora de uso ou tiver uma manutenção aberta. Depois da liberação da manutenção, pedidos aprovados podem ser entregues.

- A relação opcional entre manutenção e devolução permanece: o gestor pode abrir uma manutenção diretamente, e a devolução danificada segue podendo criar manutenção vinculada.
- Cada abertura cria um novo período; o encerramento atualiza somente a manutenção aberta, preservando os períodos anteriores.
- O histórico é consultado por equipamento em uma tela própria, pois o projeto ainda não tinha tela de detalhes de equipamento.
- Devolução em bom estado libera o equipamento; devolução danificada ou com defeito abre manutenção até a liberação do item.
