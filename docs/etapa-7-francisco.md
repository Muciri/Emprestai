# Etapa 7: histórias 9 e 1 a 4

Parte do Francisco. Um pull request por passo, cada um com regra, tela, testes e entrada no `PROMPTS.md`.

## Passos

| Passo | O que | Branch |
|---|---|---|
| 1 | Base: login, saída, página inicial e acesso por perfil | `feat/base-perfis` |
| 2 | História 9: administrador define prazo e limite de cada categoria | `feat/regras-categoria` |
| 3 | História 1: equipamentos disponíveis por categoria e período | `feat/disponiveis` |
| 4 | História 2: pedido de empréstimo, com a recusa por conflito | `feat/pedido` |
| 5 | Histórias 3 e 4: meus empréstimos, atraso e cancelamento | `feat/meus-emprestimos` |

A base vem primeiro porque as histórias do Murilo (5 a 8 e 10) também usam o login e o controle de acesso.

## Decisões

- Pedido pendente já reserva o equipamento. Pendente, aprovado e em andamento bloqueiam o período, e quem pede primeiro fica. Assim a aprovação (história 5) não precisa checar datas de novo.
- Empréstimo em andamento e atrasado bloqueia qualquer período, porque o item ainda não voltou.
- Manutenção aberta não tem data de fim, então bloqueia qualquer período até ser liberada.
- Equipamento fora de uso nunca aparece nem pode ser pedido.
- A retirada não pode ser antes de hoje.
- O prazo conta os dias entre a retirada e a devolução: retirada no dia 10 e devolução no dia 17 são 7 dias.
- O prazo e o limite valem como estavam na categoria no momento do pedido. O model já guarda isso em `prazo_maximo_aplicado` e `limite_itens_aplicado`.
- Atrasado é o empréstimo em andamento com a devolução prevista antes de hoje. A regra fica no model, porque a história 5 também usa.
- Cancelar só vale para pedido pendente ou aprovado. Depois da entrega, o pedido só termina pela devolução.
- Página de outro perfil responde 403. Pedido de outra pessoa responde 404, para não revelar que existe.
