# Etapa 7: histórias 5 a 8 e 10

## Decisões

- O limite de itens na entrega conta somente empréstimos em andamento da mesma categoria do pedido.
- A entrega usa o limite guardado no pedido quando ele foi criado, sem ser afetado por alterações posteriores na categoria.

- A relação opcional entre manutenção e devolução permanece: o gestor pode abrir uma manutenção diretamente, e a devolução danificada segue podendo criar manutenção vinculada.
- Cada abertura cria um novo período; o encerramento atualiza somente a manutenção aberta, preservando os períodos anteriores.
- O histórico é consultado por equipamento em uma tela própria, pois o projeto ainda não tinha tela de detalhes de equipamento.