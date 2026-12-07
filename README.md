# Emprestaí

Emprestaí é um sistema web para controlar o empréstimo de equipamentos compartilhados, como câmeras, notebooks, drones e projetores. Ele registra quem retirou cada item, até quando, e em que condição o item foi devolvido.

O sistema tem três tipos de usuário: o **solicitante**, que pede e devolve equipamentos; o **gestor do acervo**, que aprova pedidos e registra entregas, devoluções e manutenções; e o **administrador**, que define as regras de cada categoria e acompanha os relatórios.

## Histórias de usuário

As histórias vêm da [proposta aprovada](https://docs.google.com/document/d/1eQxsiXS6rBRTg36jnzwn9O0aA2sFy_-WwxozFB8fTWg/edit), que também está em [`docs/proposta-rad.pdf`](docs/proposta-rad.pdf).

1. Como solicitante, quero consultar os equipamentos disponíveis por categoria e período, para escolher o que posso retirar.
   - **Critério:** equipamentos emprestados, em manutenção ou fora de uso não aparecem como disponíveis.

2. Como solicitante, quero pedir o empréstimo de um equipamento informando as datas de retirada e de devolução, para garantir o uso quando eu precisar dele.
   - **Critério de recusa:** o pedido é recusado quando o equipamento já está emprestado, reservado ou em manutenção em qualquer dia do período pedido.

3. Como solicitante, quero acompanhar meus empréstimos, com os prazos de devolução, para devolver cada item no dia certo.
   - **Critério:** empréstimos com prazo vencido aparecem destacados como atrasados.

4. Como solicitante, quero cancelar um pedido que ainda não foi entregue, para liberar o equipamento para outras pessoas.
   - **Critério:** depois que o equipamento foi entregue, o pedido deixa de poder ser cancelado e só pode ser encerrado pela devolução.

5. Como gestor do acervo, quero aprovar ou negar os pedidos de empréstimo, para controlar quem leva o patrimônio.
   - **Critério de recusa:** a aprovação é recusada quando o solicitante tem algum equipamento com devolução em atraso, e a mensagem informa qual item está pendente.

6. Como gestor do acervo, quero registrar a entrega do equipamento ao solicitante, para saber quem está com cada item e desde quando.
   - **Critério de recusa:** a entrega é recusada quando o solicitante já está com o número máximo de itens emprestados ao mesmo tempo, definido para a categoria.

7. Como gestor do acervo, quero registrar a devolução informando a condição do equipamento, para que o item volte ao acervo ou siga para manutenção se estiver danificado.
   - **Critério:** um equipamento devolvido com defeito fica indisponível para novos pedidos até ser liberado.

8. Como gestor do acervo, quero enviar um equipamento para manutenção e liberá-lo quando voltar, para que ninguém pegue um item que não está em condições de uso.
   - **Critério:** o histórico do equipamento mostra cada período em que ele ficou em manutenção.

9. Como administrador, quero definir, para cada categoria, o prazo máximo de empréstimo e o limite de itens por solicitante, para adequar as regras ao valor de cada tipo de equipamento.
   - **Critério:** a alteração vale para os pedidos feitos depois dela, sem mudar os empréstimos em andamento.

10. Como administrador, quero ver um relatório dos empréstimos em atraso e dos equipamentos mais usados, para cobrar devoluções e decidir o que repor.
    - **Critério:** o relatório pode ser filtrado por categoria e por período.

### Situação

- Implementadas: 1, 2, 3, 4, 5, 6, 7, 8, 9 e 10
- Ainda não implementadas, em desenvolvimento: nenhuma

### Demonstração

As cinco histórias mostradas na apresentação são a 2, a 5, a 6, a 7 e a 10. Elas cobrem o ciclo do empréstimo: o pedido, a aprovação, a entrega, a devolução e o relatório, com as três recusas.

## Como rodar

```sh
docker compose up
```

| Serviço | Porta | Acesso |
|---|---|---|
| web (Django) | 8000 | http://localhost:8000/ |
| db (PostgreSQL) | 5432 | só entre os contêineres |

As migrações e a carga de dados iniciais rodam sozinhas ao subir. O `.env` é opcional: para trocar usuário ou senha do banco, copie o `.env.example` para `.env`.

### Contas de demonstração

Estas contas e os dados associados são criados automaticamente para desenvolvimento e demonstração. Não use estas credenciais em produção.

| Perfil | Usuário | Senha |
|---|---|---|
| Solicitante | `demo_solicitante` | `Demo-Solicitante-123!` |
| Gestor do acervo | `demo_gestor` | `Demo-Gestor-123!` |
| Administrador | `demo_admin` | `Demo-Admin-123!` |
| Solicitante com atraso | `demo_atrasado` | `Demo-Atrasado-123!` |

O comando `uv run manage.py carregar_dados_iniciais` também pode ser executado manualmente. Ele preserva registros existentes com os mesmos nomes, códigos patrimoniais e usuários.

### Roteiro da demonstração

Para voltar os dados ao estado inicial: `docker compose down -v` e `docker compose up`.

1. História 2: entre como `demo_solicitante`. Em `/disponiveis/`, filtre de hoje até amanhã, clique em "Pedir" na CAM-001 e, na tela do pedido, troque as datas para daqui a 3 e 4 dias. O pedido é recusado com a mensagem de que a câmera já está reservada.
2. História 5: entre como `demo_gestor`, abra `/pedidos-pendentes/` e tente aprovar o pedido de demo_atrasado. A mensagem informa que o Notebook de campo está pendente de devolução em atraso.
3. História 6: como gestor, abra `/emprestimos-aprovados/` e tente entregar o notebook NB-003 aprovado para demo_solicitante. A entrega é recusada porque a conta já atingiu o limite de 1 item da categoria Notebooks.
4. História 7: como gestor, abra `/emprestimos-em-andamento/` e registre a devolução de um item. O projetor de demonstração está aprovado para concluir uma entrega e devolução sem recusa.
5. História 10: entre como `demo_admin`, abra `/relatorio/` e consulte os empréstimos atrasados e os equipamentos mais usados, filtrando por categoria e período.

## Telas por perfil

Cada pessoa entra em `/entrar/` e vê no menu só as telas do seu perfil. Uma tela de outro perfil responde 403, e um pedido de outra pessoa responde 404.

| Perfil | Tela | Endereço | História |
|---|---|---|---|
| Solicitante | Equipamentos disponíveis, com filtro por categoria e período e o link "Pedir" | `/disponiveis/` | 1 e 2 |
| Solicitante | Meus empréstimos, com os atrasados destacados e o cancelamento | `/meus-emprestimos/` | 3 e 4 |
| Gestor do acervo | Pedidos pendentes, com ações para aprovar ou negar | `/pedidos-pendentes/` | 5 |
| Gestor do acervo | Empréstimos aprovados, com registro da entrega | `/emprestimos-aprovados/` | 6 |
| Gestor do acervo | Empréstimos em andamento, com registro de devolução | `/emprestimos-em-andamento/` | 7 |
| Gestor do acervo | Manutenções, com registro, liberação e histórico por equipamento | `/manutencoes/` | 8 |
| Gestor do acervo | Equipamentos, com cadastro, edição e marcação de fora de uso | `/equipamentos/` | Cadastro de apoio |
| Administrador | Categorias, com o prazo máximo e o limite de itens de cada uma | `/categorias/` | 9 |
| Administrador | Relatório de atrasos e equipamentos mais usados, com filtros por categoria e período | `/relatorio/` | 10 |

## Recusas

| História | O que é recusado | Onde está | Testes |
|---|---|---|---|
| 2 | Pedido de um equipamento emprestado, reservado ou em manutenção em algum dia do período | `Emprestimo.clean()`, que usa `Equipamento.objects.disponiveis()`, em `acervo/models.py` | `acervo/tests/unit/test_pedido.py` e `acervo/tests/integration/test_pedido.py` |
| 5 | Aprovação para quem tem devolução em atraso | `Emprestimo.aprovar()`, que consulta `Emprestimo.objects.atrasados()`, em `acervo/models.py` | `acervo/tests/unit/test_decisao_pedido.py` e `acervo/tests/integration/test_pedidos_pendentes.py` |
| 6 | Entrega acima do limite de itens por solicitante registrado no pedido | `Emprestimo.registrar_entrega()`, em `acervo/models.py` | `acervo/tests/unit/test_entrega.py` e `acervo/tests/integration/test_entrega.py` |

Na história 2, o pedido pendente já reserva o equipamento, e a mensagem diz o motivo da recusa: fora de uso, em manutenção, ou já emprestado ou reservado. O mesmo `clean()` também recusa retirada antes de hoje e período maior que o prazo máximo da categoria.

## Testes e cobertura

```sh
uv run manage.py test --shuffle
uv run coverage run manage.py test --shuffle
uv run coverage report
```

O `uv run coverage html` gera o relatório detalhado em `htmlcov/`. Os testes ficam em `acervo/tests/unit/`, que testam models e formulários direto, sem passar por URL, e em `acervo/tests/integration/`, que fazem a requisição pelo `Client` do Django até o banco. Os testes de autorização conferem a resposta e também o banco.

Cobertura atual: 100% (04/12/2026).

## Qualidade

Cada integrante instala os hooks uma vez:

```sh
uv sync
uv run pre-commit install --install-hooks
```

O `pip-audit` lê o `pyproject.toml` (argumento `.`), como no exemplo da especificação. É o caminho mais simples, sem arquivo gerado para manter. Em troca, ele audita as faixas declaradas, e não as versões exatas do `uv.lock`.

O pipeline em `.github/workflows/ci.yml` roda a cada push e pull request. Como o `pre-commit run --all-files` não passa pelo hook `commit-msg`, um passo separado lista com `git rev-list` os commits que chegaram e aplica o mesmo hook em cada mensagem. Os commits de merge ficam de fora dessa checagem. A cobertura aparece no resumo da execução.

## Integrantes

- Francisco Viana Maia Neto ([franciscovmn](https://github.com/franciscovmn))
- Murilo Maciel Rodrigues ([Muciri](https://github.com/Muciri))
