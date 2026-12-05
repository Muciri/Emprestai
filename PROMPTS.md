# Registro de prompts

Pedidos que produziram regra de negócio, modelo de dados, telas, testes ou configuração da esteira. Cada entrada traz a data, o integrante, a ferramenta, o pedido como foi enviado e o resultado informado por quem pediu.

## 2026-12-03 - Francisco - Claude Code - pre-commit

Prompt:
> configure o pre-commit da etapa 3, conforme a seção 6 do trabalho: ruff,
> pip-audit, commits convencionais, django check, migrações pendentes e cobertura
> mínima de 95%. Use o uv, numa branch nova, sem commitar. Depois me explique o
> que cada hook faz.

Resultado: aceito como veio.

## 2026-12-03 - Francisco - Claude Code - pipeline

Prompt:
> crie o pipeline da etapa 4, numa branch nova, sem commitar

Resultado: aceito como veio.

## 2026-12-03 - Murilo - Codex - Docker Compose

Prompt:
> Configure o Docker Compose neste projeto Django que utiliza UV.
>
> Requisitos:
>
> - Crie um `Dockerfile` adequado ao projeto, utilizando UV para gerenciar e instalar as dependências.
> - Crie um `compose.yaml` com os serviços Django e PostgreSQL.
> - Configure as variáveis de ambiente necessárias em um `.env`, incluindo a conexão com o banco.
> - Faça com que o Django execute as migrations automaticamente ao iniciar o container.
> - Garanta que o PostgreSQL esteja pronto antes de iniciar a aplicação.
> - Configure os volumes necessários para persistência dos dados do banco e para facilitar o desenvolvimento.
> - Crie ou atualize o `.dockerignore`.
> - Mantenha as convenções e a estrutura já existentes no projeto, evitando alterações desnecessárias.
>
> **Documentação obrigatória:**  registre o prompt e a resposta no `PROMPTS.md`, seguindo exatamente o padrão, a estrutura e as especificações de documentação requeridos. Não ignore essa etapa.
>
> Antes de finalizar, verifique se a configuração está coerente com as dependências, configurações e estrutura atuais do projeto.

Resultado: configuração do Docker Compose criada conforme solicitado.

## 2026-12-03 - Francisco - Claude Code - models

Prompt:
> -danificado e com defeito separados, os dois indo para manutenção
> -sem ativa na categoria
>
> crie os models da etapa 6 numa branch nova, sem commitar. Devolução com as
> condições bom, danificado e com defeito; categoria sem campo ativa. Com testes
> unitários.

Resultado: aceito como veio.

## 2026-12-04 - Francisco - Claude Code - etapa 7, base de login e perfis

Prompt:
> o proximo passo hoje é fazer a etapa 7 "Historias 9 e 1 a 4"

Respostas às perguntas do assistente: pedido pendente reserva o equipamento; a base de login e perfis fica comigo, no primeiro PR. Plano em `docs/etapa-7-francisco.md`.

Resultado: aceito como veio.

## 2026-12-04 - Francisco - Claude Code - história 9, regras da categoria

Prompt:
> faça a história 9 numa branch nova, sem commitar. O administrador lista as
> categorias, cria novas e altera o prazo máximo e o limite de itens de cada uma,
> numa tela só dele, com link no menu. A alteração vale só para os pedidos feitos
> depois dela. Escreva testes unitários do formulário e testes de integração do
> critério e do acesso negado aos outros perfis, conferindo a resposta e o banco.

Resultado: aceito como veio.

## 2026-12-04 - Francisco - Claude Code - história 1, equipamentos disponíveis

Prompt:
> Faça a história 1 numa branch nova feat/disponiveis, sem commitar. O solicitante
> consulta os equipamentos disponíveis filtrando por categoria e por período
> (retirada e devolução). Coloque a regra de disponibilidade no model, como um
> método do queryset de Equipamento, para a história 2 reaproveitar. Não aparecem
> como disponíveis os equipamentos fora de uso, em manutenção aberta, emprestados
> ou com pedido pendente, aprovado ou em andamento que cruze o período; um
> empréstimo em andamento e atrasado bloqueia qualquer período. Sem período
> informado, vale o dia de hoje. A tela fica só para o solicitante, com link no
> menu e um link "Pedir" em cada equipamento. Escreva testes unitários da regra,
> um caso para cada motivo de indisponibilidade e o caso de fronteira das datas, e
> testes de integração da tela, incluindo o filtro e o acesso negado aos outros
> perfis, conferindo a resposta. Depois me explique o que mudou.

Resultado: aceito com ajustes: o link Pedir ficou para a história 2, que cria a tela de pedido.

## 2026-12-04 - Francisco - Claude Code - história 2, pedido de empréstimo

Prompt:
> Faça a história 2 numa branch nova feat/pedido, sem commitar. O solicitante pede
> o empréstimo de um equipamento informando as datas de retirada e de devolução, a
> partir do link "Pedir" em cada item da tela de disponíveis, com o equipamento e o
> período já preenchidos. As regras ficam no clean() do model Emprestimo: recusar
> quando o equipamento não está disponível em algum dia do período
> (reaproveitando Equipamento.objects.disponiveis), quando a retirada é antes de
> hoje e quando o período passa do prazo máximo da categoria. A mensagem de recusa
> diz o motivo ao solicitante. O pedido nasce pendente. Escreva testes unitários de
> cada recusa e do caminho aceito, e testes de integração pela tela do caminho
> aceito e da recusa por conflito de datas, conferindo a mensagem e que nenhum
> pedido foi criado, além do acesso negado aos outros perfis. Depois me explique o
> que mudou.

Resultado: aceito como veio.

## 2026-12-04 - Francisco - Claude Code - histórias 3 e 4, meus empréstimos e cancelamento

Prompt:
> Faça as histórias 3 e 4 numa branch nova feat/meus-emprestimos, sem commitar. O
> solicitante vê a lista dos seus próprios pedidos e empréstimos, com equipamento,
> período, prazo de devolução e situação, e os atrasados aparecem destacados. A
> regra de atraso fica no model Emprestimo (em andamento com devolução prevista
> antes de hoje), como propriedade e como filtro do queryset, para a história 5
> reaproveitar. Na mesma tela, o solicitante cancela um pedido pendente ou
> aprovado; a regra fica num método cancelar() do model, que recusa com mensagem
> quando o equipamento já foi entregue ou o pedido já terminou. Depois de pedir um
> empréstimo, o solicitante passa a ser levado para essa tela. Escreva testes
> unitários do atraso e do cancelamento, aceito e recusado, e testes de integração
> da lista, do destaque, do cancelamento aceito e recusado pela tela, conferindo a
> mensagem e o banco, e do acesso: outro solicitante não vê nem cancela o pedido de
> ninguém (404), e os outros perfis recebem 403. Depois me explique o que mudou.

Resultado: aceito como veio.

## 2026-12-04 - Murilo - Codex - história 5, decisão de pedidos

Prompt:
> Implemente a História 5: como gestor do acervo, quero aprovar ou negar os pedidos de empréstimo. Crie a regra de negócio nos models, as telas e URLs para listar e decidir pedidos pendentes e os testes unitários e de integração, seguindo os padrões já usados no projeto. Apenas gestores podem tomar essas decisões. Ao aprovar, recuse o pedido se o solicitante tiver algum equipamento com devolução em atraso e informe qual item está pendente. Permita negar um pedido e registre quem aprovou ou negou, usando os campos existentes quando fizer sentido.
>
> Atualize também o README e o `PROMPTS.md` conforme as instruções do projeto.

Resultado: aceito com ajustes: a revisão do PR #13 pediu rotas separadas para aprovar e negar, os testes do model em arquivo próprio e a limpeza desta entrada.

## 2026-12-04 - Murilo - Codex - ajustes da revisão do PR 13

Prompt:
> Na branch feat/gestao-pedidos-emprestimo (PR #13, história 5), corrija os pontos da revisão sem mudar o comportamento que já está certo:
>
> 1. Em acervo/views.py, a view decidir_pedido nega o pedido para qualquer valor de decisao diferente de "aprovar", então um POST para /pedidos/5/xyz/ nega o pedido 5. Troque a rota genérica pedidos/<int:pk>/<str:decisao>/ por duas rotas, pedidos/<int:pk>/aprovar/ (name aprovar_pedido) e pedidos/<int:pk>/negar/ (name negar_pedido), cada uma com a sua view, as duas com @perfil(Usuario.Tipo.GESTOR) e @require_POST. Atualize o template pedidos_pendentes.html e os testes de integração para usar os novos nomes. Acrescente um teste mostrando que um POST para /pedidos/<pk>/xyz/ responde 404 e não muda o status do pedido no banco.
> 2. Mova os testes unitários de aprovar() e negar() de acervo/tests/unit/test_meus_emprestimos.py para um arquivo novo, acervo/tests/unit/test_decisao_pedido.py. Em test_meus_emprestimos.py devem ficar só os testes das histórias 3 e 4. Atualize o caminho na tabela "Recusas" do README.
> 3. No PROMPTS.md, na entrada da história 5, apague as sobras de cópia &#x20; e ⏹ do prompt. Troque o resultado pelo texto indicado e acrescente uma entrada nova com este prompt e resultado "aceito como veio.".
>
> Siga o AGENTS.md: regra no model, testes em unit/ e integration/, sem travessão nem traço médio. No fim, rode uv run manage.py test --shuffle e uv run pre-commit run --all-files, os dois precisam passar com cobertura acima de 95%. Não faça commit. Me explique o que mudou.

Resultado: aceito como veio.

## 2026-12-04 - Murilo - Codex - história 6, registro de entrega

Prompt:
> Implemente a História 6: como gestor do acervo, quero registrar a entrega de um equipamento ao solicitante. Siga os padrões e as regras existentes no projeto. Coloque a regra de negócio nos models, crie a tela e a URL para listar empréstimos aprovados e registrar a entrega, e restrinja essas ações ao perfil de gestor. Ao registrar a entrega, grave a data e hora e atualize o status do empréstimo para “em andamento”.
>
> A entrega deve ser recusada se o solicitante já estiver com o número máximo de equipamentos emprestados ao mesmo tempo, conforme o limite da categoria registrado no pedido. Conte apenas empréstimos em andamento que ainda não foram devolvidos. Ao verificar o limite, considere a regra congelada no pedido, sem ser afetada por alterações posteriores na categoria. Mostre uma mensagem clara indicando o limite atingido e a categoria.
>
> Escreva testes unitários e de integração bem definidos, separados em `acervo/tests/unit/` e `acervo/tests/integration/`, sem usar pytest ou testes pulados. Cubra pelo menos estes casos:
>
> - **Unitários da regra no model:** entrega de pedido aprovado abaixo do limite; entrega recusada quando o solicitante já atingiu o limite; limite calculado corretamente quando há empréstimos de outras categorias; empréstimos pendentes ou aprovados não contam como itens em posse; empréstimos devolvidos não contam; entrega repetida ou de pedido em status diferente de aprovado é recusada; ao atingir o limite, confirme que o status e `data_entrega` não foram alterados.
> - **Integração da tela:** gestor registra entrega com sucesso e o banco fica com status “em andamento”, `data_entrega` preenchida e responsável registrado, se houver campo para isso; tentativa acima do limite exibe a mensagem de recusa e mantém o empréstimo aprovado, sem data de entrega; solicitante e administrador recebem 403 ao tentar registrar entrega; requisições GET não alteram o banco; IDs inexistentes retornam 404; POST sem autenticação segue o padrão de login do projeto.
> - Em cada teste de autorização, confira tanto a resposta HTTP quanto o estado do banco. Use `setUpTestData` quando os dados puderem ser compartilhados com segurança e `TestCase` do Django.
>
> Atualize o README e o `PROMPTS.md` conforme as instruções do projeto.

Resultado: aceito com ajustes: o limite passou a contar só os itens da mesma categoria, como pede a proposta.

## 2026-12-04 - Murilo - Codex - ajustes da revisão do PR 14

Prompt:
> Na branch feat/registrar-entrega-equipamento (PR #14, história 6), aplique a revisão do PR:
>
> 1. Em Emprestimo.registrar_entrega(), o limite precisa contar só os empréstimos em andamento do solicitante da mesma categoria do pedido, porque a proposta diz que o limite é "definido para a categoria". Acrescente equipamento__categoria_id=self.equipamento.categoria_id ao filtro de em_posse. Troque o teste test_conta_emprestimos_de_outras_categorias por test_emprestimos_de_outras_categorias_nao_contam: com 2 drones em andamento e limite 2 em Câmeras, a entrega da câmera é aceita. Mantenha o teste de recusa com itens da mesma categoria. No teste de integração da recusa, confira que a mensagem aparece e que o banco não mudou.
> 2. Em acervo/templates/acervo/emprestimos_aprovados.html, acrescente a coluna "Retirada" com data_retirada_prevista|date:"d/m/Y".
> 3. Em acervo/tests/integration/test_pedidos_pendentes.py, acrescente um teste em que o gestor tenta negar, pela tela, um pedido que já foi aprovado. A mensagem de erro aparece e o status continua APROVADO no banco.
> 4. Crie docs/etapa-7-murilo.md com a seção "Decisões". Registre: o limite conta só os itens em andamento da mesma categoria do pedido, e vale o limite guardado no pedido, não o atual da categoria.
> 5. No PROMPTS.md, troque o resultado da entrada da história 6 pelo texto indicado e garanta a quebra de linha no fim do arquivo. Depois acrescente uma entrada com este prompt e o resultado que eu informar.
>
> Siga o AGENTS.md: regra no model, sem travessão nem traço médio. No fim, rode uv run manage.py test --shuffle e uv run pre-commit run --all-files, os dois passando. Não faça commit. Me explique o que mudou.

Resultado: aceito com ajustes.

## 2026-12-04 - Murilo - Codex - história 10, relatório de empréstimos

Prompt:
> Antes de começar, atualize o main e crie a branch:
> git checkout main
> git pull
> git checkout -b feat/relatorio-emprestimos
>
> Implemente a História 10: como administrador, quero ver um relatório dos empréstimos em atraso e dos equipamentos mais usados, para cobrar devoluções e decidir o que repor. O relatório deve poder ser filtrado por categoria e por período.
>
> Siga os padrões existentes no projeto. Coloque regras de consulta e agregação nos models ou em métodos de queryset, e mantenha as views responsáveis por autorização, filtros e apresentação. Restrinja a página ao perfil de administrador, usando o decorador perfil. Crie uma URL com nome fixo e acrescente o link do relatório ao menu do administrador.
>
> O relatório deve apresentar:
> - Empréstimos em atraso, com solicitante, equipamento, categoria, data prevista de devolução e dias de atraso.
> - Equipamentos mais usados no período, com nome, código de patrimônio, categoria e quantidade de empréstimos.
> - Filtro por categoria e período, com controles claros na tela e opção para consultar todas as categorias.
>
> Defina período de forma consistente com os dados existentes e aplique o mesmo filtro às duas partes do relatório. Não conte pedidos pendentes, negados ou cancelados como uso. Considere apenas empréstimos que chegaram a ser entregues. Se a proposta ou os dados do projeto não definirem claramente como o período deve afetar os empréstimos em atraso, ou como contar e ordenar os equipamentos mais usados, pare e me pergunte antes de escolher uma regra. Registre as decisões em docs/etapa-10.md, na seção Decisões.
>
> Escreva testes unitários e de integração próprios desta história:
> - acervo/tests/unit/test_relatorio.py
> - acervo/tests/integration/test_relatorio.py
>
> Use TestCase do Django, sem pytest e sem testes pulados. Cubra, no mínimo:
> - Empréstimos atrasados são incluídos quando atendem aos filtros e excluídos quando não estão atrasados.
> - Filtros por categoria e período funcionam nos empréstimos em atraso.
> - O relatório calcula os dias de atraso usando a data atual do Django e a data prevista de devolução.
> - Equipamentos usados são contados corretamente, inclusive quando há mais de um empréstimo do mesmo equipamento.
> - Pedidos pendentes, negados e cancelados não entram na contagem de uso.
> - Filtros por categoria e período afetam a contagem de uso.
> - Equipamentos sem empréstimos no período não aparecem; a ordenação dos mais usados é determinística em caso de empate.
> - Administrador acessa o relatório e vê os dados e filtros esperados.
> - Solicitante e gestor recebem 403, e os testes conferem que o banco não foi alterado.
> - Requisições GET não alteram o banco; categoria ou período inválidos são tratados conforme o padrão dos formulários do projeto.
> - IDs inexistentes respondem 404 apenas se a nova rota aceitar um identificador; caso contrário, não se aplica.
> - Pessoa não autenticada segue o padrão de redirecionamento ao login.
> - Cada caminho de erro das views também tem teste.
>
> Use setUpTestData quando os dados puderem ser compartilhados com segurança. Nos testes de autorização, confira tanto a resposta HTTP quanto o estado do banco. Busque cobertura de 100% e confira as linhas pendentes com uv run coverage report -m.
>
> Atualize o README: marque a História 10 como implementada em Situação e acrescente a tela do relatório em Telas por perfil. Registre o prompt enviado no PROMPTS.md conforme as instruções do projeto, mantendo Resultado: para eu preencher.
>
> Não use travessão nem traço médio em código, textos ou documentos. Ao final, rode uv run ruff format ., depois uv run manage.py test --shuffle e uv run pre-commit run --all-files. Os três comandos precisam passar. Não faça commit
>
> Respostas de esclarecimento: 1: devolução prevista. 2: data de entrega.

Resultado: aceito como veio.
