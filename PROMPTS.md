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

## 2026-12-04 - Murilo - Codex - dados iniciais de demonstração

Prompt:
> Antes de começar, atualize a branch `main` e crie uma branch para esta tarefa:
> git checkout main
> git pull
> git checkout -b chore/dados-iniciais
>
> Implemente um comando de gerenciamento Django para carregar dados iniciais do Emprestaí e faça com que ele rode automaticamente no Docker Compose, para que o sistema fique pronto para uso após `docker compose up`.
>
> Primeiro, confira os models, as telas e as convenções existentes no projeto. Crie dados úteis para demonstração, como categorias, equipamentos e contas dos três perfis. Use nomes, senhas e exemplos claramente identificados como demonstração, sem incluir dados pessoais reais. O comando deve poder ser executado mais de uma vez sem duplicar registros nem sobrescrever alterações feitas nos dados existentes.
>
> Configure o Compose para executar o comando após as migrações e antes de iniciar o servidor web. Preserve a inicialização correta do banco e aguarde sua disponibilidade conforme o padrão já usado no projeto. `docker compose up` deve continuar sendo o único comando necessário para iniciar o sistema.
>
> Escreva testes para o comando, cobrindo a criação dos dados esperados e uma segunda execução sem duplicações ou sobrescrita de dados existentes. Siga os padrões de testes do projeto, com `TestCase` do Django, separando testes unitários e de integração conforme apropriado. Confira também a configuração do Compose e documente no README as contas e credenciais de demonstração, deixando claro que são apenas para desenvolvimento e demonstração.
>
> Registre o prompt no `PROMPTS.md` conforme as instruções do projeto, deixando a linha “Resultado:” para eu preencher. Não faça commit. Ao final, rode os comandos de qualidade e testes definidos no `AGENTS.md` e explique o que foi alterado e os resultados.

Resultado: aceito com ajustes: a revisão pediu volume de dados e o cenário das três recusas, que vieram nos ajustes do PR 18.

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

## 2026-12-04 - Murilo - Codex - história 8, gestão de manutenção

Prompt:
> Antes de começar, atualize o main e crie a branch: git checkout main && git pull && git checkout -b feat/gerenciar-manutencao-equipamento.
>
> Implemente a História 8: como gestor do acervo, quero enviar um equipamento para manutenção e liberá-lo quando voltar, para que ninguém pegue um item que não está em condições de uso. Critério da proposta: o histórico do equipamento mostra cada período em que ele ficou em manutenção.
>
> Regra no model. Analise o model Manutencao existente e implemente os métodos necessários para gerenciar o ciclo de manutenção:
> - Registrar o envio de um equipamento para manutenção, criando um novo registro de Manutencao vinculado ao equipamento, com o motivo e o gestor responsável pelo registro.
> - Liberar um equipamento quando retornar da manutenção, encerrando o registro de manutenção aberto e registrando a data da liberação.
> - Não permita abrir uma nova manutenção para um equipamento que já possui uma manutenção em aberto. Lance ValidationError com mensagem clara.
> - Não permita liberar uma manutenção que já esteja encerrada. Lance ValidationError com mensagem clara.
> - Cada período de manutenção deve gerar um registro próprio. Nunca sobrescreva ou exclua manutenções anteriores.
> - Considere que uma manutenção pode ser registrada diretamente pelo gestor, sem estar vinculada a uma devolução. Preserve também o funcionamento das manutenções criadas automaticamente pela História 7, quando um equipamento é devolvido danificado ou com defeito. Caso seja necessário ajustar a relação com Devolucao, faça a migração correspondente.
> - Utilize transaction.atomic() quando houver operações que precisem ser realizadas em conjunto.
>
> Disponibilidade. Não permita que equipamentos com manutenção em aberto apareçam em Equipamento.objects.disponiveis(). Analise a implementação atual e preserve o comportamento já existente. Confirme isso com testes, inclusive após a liberação: o equipamento deve voltar a aparecer como disponível, desde que não tenha outro impedimento.
>
> Telas e URLs, só para o gestor (use o decorador perfil, como nas outras views):
> - manutencoes/ (name manutencoes): lista as manutenções, mostrando equipamento, motivo, data de início, data de liberação e situação. As manutenções abertas devem ficar identificadas e ter uma ação para liberar o equipamento.
> - Disponibilize uma ação para enviar um equipamento para manutenção, com formulário para informar o motivo. Utilize um forms.ModelForm quando adequado, seguindo os padrões do projeto.
> - Disponibilize uma ação para liberar uma manutenção em aberto. Após a liberação, volte à listagem com mensagem de sucesso, ou apresente uma mensagem clara em caso de erro.
> - O histórico do equipamento deve mostrar todos os períodos em que ele ficou em manutenção, incluindo as datas de início e término. Aproveite a tela de detalhes do equipamento, caso já exista. Caso não exista, implemente uma forma adequada de consultar esse histórico.
> - Responda 404 para equipamentos ou manutenções inexistentes.
> - Acrescente o link "Manutenção" no menu do gestor no base.html.
>
> Testes, em arquivos próprios desta história: acervo/tests/unit/test_manutencao.py e acervo/tests/integration/test_manutencao.py.
> - Unitários: envio de equipamento para manutenção cria um registro aberto; não permite abrir duas manutenções simultâneas para o mesmo equipamento; liberação encerra a manutenção e registra a data; não permite liberar uma manutenção já encerrada; o equipamento some de Equipamento.objects.disponiveis() ao entrar em manutenção e volta a aparecer após a liberação; manutenções anteriores permanecem no histórico; manutenção criada diretamente pelo gestor não exige devolução; manutenção originada de devolução continua funcionando.
> - Integração: gestor consegue registrar uma manutenção e liberá-la; solicitante e administrador recebem 403 e o banco não muda; formulário inválido não altera o banco; equipamento inexistente responde 404; manutenção inexistente responde 404; anônimo é redirecionado ao login; a listagem mostra manutenções abertas e encerradas; o histórico mostra todos os períodos; tentativa de liberar duas vezes apresenta erro e não cria alterações indevidas.
> - Cada caminho de erro das views precisa de teste. A cobertura tem que ficar em 100%, então confira com uv run coverage report -m e cubra as linhas que aparecerem em Missing.
> - Não coloque testes em arquivos de outras histórias.
>
> Cuidados que vieram das revisões anteriores:
> 1. Antes de implementar, analise a estrutura atual do projeto, o AGENTS.md, o README e os documentos da etapa. Siga os padrões existentes e reutilize o que já foi desenvolvido.
> 2. Uma rota por ação, com nome fixo. Nada de <str:...> decidindo o que a view faz.
> 3. Siga o texto da proposta ao pé da letra. Se uma regra tiver mais de uma leitura possível, não escolha sozinho: pare e me pergunte. Registre cada decisão em docs/etapa-8-murilo.md, na seção Decisões.
> 4. Atualize o README: em Situação, a História 8 passa para implementadas; em Telas por perfil, acrescente as telas novas.
> 5. No PROMPTS.md, acrescente a entrada 2026-12-04 - Murilo - Codex - história 8, gestão de manutenção, com este prompt colado em texto puro. Ela não pode ter sobras de cópia como entidades HTML de espaço, ícones residuais ou marcadores de negrito. Deixe a linha Resultado: para eu preencher. O arquivo termina com uma quebra de linha.
> 6. Sem travessão nem traço médio em código, textos e documentos (regra do AGENTS.md).
> 7. No fim, rode uv run ruff format ., depois uv run manage.py test --shuffle e uv run pre-commit run --all-files. Os três precisam passar.
> 8. Não faça commit.

Resultado: aceito como veio.

## 2026-12-04 - Murilo - Codex - história 7, registro de devolução

Prompt:
> Antes de começar, atualize o main e crie a branch: git checkout main && git pull && git checkout -b feat/registrar-devolucao.
>
> Implemente a História 7: como gestor do acervo, quero registrar a devolução informando a condição do equipamento, para que o item volte ao acervo ou siga para manutenção se estiver danificado. Critério da proposta: um equipamento devolvido com defeito fica indisponível para novos pedidos até ser liberado.
>
> Regra no model. Crie Emprestimo.registrar_devolucao(gestor, condicao, observacoes=""):
> - Só aceita empréstimo EM_ANDAMENTO. Nos outros status, lance ValidationError com mensagem clara.
> - Cria a Devolucao com condicao, observacoes e recebido_por=gestor, e muda o status do empréstimo para DEVOLVIDO.
> - Se devolucao.precisa_manutencao for verdadeiro (danificado ou com defeito), crie uma Manutencao aberta, ligada ao equipamento e à devolução, com registrado_por=gestor e um motivo com a condição e as observações.
> - Tudo dentro de transaction.atomic(), para não ficar devolução sem status atualizado.
> - Não mexa em Equipamento.objects.disponiveis(): ele já esconde equipamento com manutenção aberta. Confirme isso com teste.
>
> Tela e URLs, só para o gestor (use o decorador perfil, como nas outras views):
> - emprestimos-em-andamento/ (name emprestimos_em_andamento): lista os empréstimos EM_ANDAMENTO com solicitante, equipamento, data da entrega e devolução prevista, com os atrasados destacados pela classe atrasado que já existe no base.html. Cada linha tem o link "Registrar devolução".
> - emprestimos/<int:pk>/devolver/ (name registrar_devolucao): GET mostra um formulário com condição e observações; POST registra e volta para a lista com mensagem de sucesso, ou mostra o erro. Use um forms.ModelForm de Devolucao com condicao e observacoes. Responda 404 para empréstimo inexistente.
> - Acrescente o link "Devoluções" no menu do gestor no base.html.
>
> Testes, em arquivos próprios desta história: acervo/tests/unit/test_devolucao.py e acervo/tests/integration/test_devolucao.py. Não coloque testes em arquivos de outras histórias.
> - Unitários: devolução em bom estado não abre manutenção e o equipamento volta a aparecer em Equipamento.objects.disponiveis(); devolução danificada e com defeito abre manutenção e o equipamento some de disponiveis(); devolução de empréstimo que não está EM_ANDAMENTO (aprovado, já devolvido) é recusada sem criar Devolucao nem Manutencao; devolução de empréstimo atrasado é aceita.
> - Integração: gestor registra devolução e o banco fica com status DEVOLVIDO, a Devolucao com recebido_por e, se danificado, a Manutencao aberta; solicitante e administrador recebem 403 e o banco não muda; formulário inválido (sem condição) não altera o banco; id inexistente responde 404; anônimo é redirecionado ao login; a lista mostra o atrasado destacado; o erro de devolver duas vezes aparece na tela e não cria registro a mais.
> - Cada caminho de erro das views precisa de teste. A cobertura tem que ficar em 100%, então confira com uv run coverage report -m e cubra as linhas que aparecerem em "Missing".
>
> Cuidados que vieram das revisões anteriores:
> 5. Uma rota por ação, com nome fixo. Nada de <str:...> decidindo o que a view faz.
> 6. Siga o texto da proposta ao pé da letra. Se uma regra tiver mais de uma leitura possível, não escolha sozinho: pare e me pergunte. Registre cada decisão em docs/etapa-7-murilo.md, na seção "Decisões".
> 7. Atualize o README: em "Situação", a 7 passa para implementadas; em "Telas por perfil", acrescente a linha da tela nova.
> 8. No PROMPTS.md, acrescente a entrada ## 2026-12-04 - Murilo - Codex - história 7, registro de devolução, com este prompt colado em texto puro, sem entidades HTML de espaço, ícones residuais ou marcadores de negrito. Deixe a linha "Resultado:" para eu preencher. O arquivo termina com uma quebra de linha.
> 9. Sem travessão nem traço médio em código, textos e documentos (regra do AGENTS.md).
> 10. No fim, rode uv run ruff format ., depois uv run manage.py test --shuffle e uv run pre-commit run --all-files. Os três precisam passar. Não faça commit. Me explique o que mudou e que decisões você tomou.

Resultado: aceito após ajustes. corrigido o teste do histórico para converter as datas com timezone.localtime(), evitando falhas após as 21h, e bloqueada a entrega de equipamentos fora de uso ou com manutenção aberta, com testes de recusa e de entrega após a liberação.

## 2026-12-05 - Murilo - Codex - ajustes da revisão do PR 16

Prompt:
> As duas correções do código estão certas:
> - O teste do histórico usa `timezone.localtime`, então não falha mais depois das 21h.
> - `registrar_entrega()` recusa equipamento fora de uso ou em manutenção, com teste do caminho recusado e do aceito depois de `liberar()`, conferindo o banco.
>
> Simulei o merge no `main`: 135 testes passam, a cobertura fica em 100% e o ruff não aponta nada.
>
> O problema ficou na resolução dos conflitos. O commit `ea57af2` copiou o código do #15 para a branch, em vez de fazer um merge do `main`, e isso quebra dois arquivos quando o PR entra:
>
> 1. README: a tabela "Telas por perfil" quebrou. As linhas da história 7 (`/emprestimos-em-andamento/`) e da 8 (`/manutencoes/`) sumiram, e no lugar delas entraram as duas linhas da "Situação" (`- Implementadas: ...`) no meio da tabela. A tabela precisa ter as duas telas.
> 2. PROMPTS.md: entrada duplicada e entrada faltando. Depois do merge, a entrada "história 7, registro de devolução" aparece duas vezes, uma vinda do `main` e outra copiada na branch. Também falta a entrada "ajustes da revisão do PR 16", com o prompt da correção e a linha "Resultado:".
>
> Como corrigir:
> 1. `git fetch origin && git merge origin/main -m "chore: traz a main para a branch de manutencao"`
> 2. Arrumar a tabela do README e a "Situação" (1 a 9 implementadas, falta a 10).
> 3. Deixar uma única entrada da história 7 no `PROMPTS.md` e acrescentar a dos ajustes do PR 16.
> 4. `uv run manage.py test --shuffle` e `uv run pre-commit run --all-files`, depois commit `docs: corrige readme e prompts apos merge da main` e push.

Resultado: aceito após ajustes: corrigida a tabela de telas por perfil, mantida uma única entrada da história 7 no PROMPTS.md e acrescentada esta entrada da revisão.

## 2026-12-05 - Murilo - Codex - ajustes da revisão do PR 18

Prompt:
> Na branch chore/dados-iniciais (PR #18), integre origin/main preservando as histórias 7, 8 e 10, as linhas do README e as entradas do PROMPTS.md. Amplie carregar_dados_iniciais com quatro categorias, cerca de dez equipamentos e contas de demonstração, incluindo demo_atrasado. Crie com get_or_create, usando datas relativas a timezone.localdate(), sem duplicar registros nem sobrescrever alterações. Prepare cenários das recusas das histórias 2, 5 e 6, um fluxo de empréstimo sem recusa, seis empréstimos devolvidos para o relatório e equipamentos em estados de manutenção variados. Teste as recusas e o fluxo pelos models, idempotência e consultas atrasados_no_periodo() e mais_usados(). Atualize o README com as credenciais e um roteiro das histórias 2, 5, 6, 7 e 10. Ajuste os resultados indicados no PROMPTS.md, remova o bloco css do prompt dos dados iniciais, acrescente esta entrada em texto puro com Resultado vazio e finalize com quebra de linha. Siga AGENTS.md, execute uv run ruff format ., uv run manage.py test --shuffle e uv run pre-commit run --all-files. Não faça commit.

Resultado: aceito após ajustes. ampliados os dados iniciais e atualizado o README com demo_atrasado e o roteiro da apresentação.

## 2026-12-05 - Murilo - Codex - segunda revisão do PR 18

Prompt:
> Na branch chore/dados-iniciais (PR #18), aplique a revisão do PR. Não faça merge nem rebase: só edite os arquivos.
>
> 1. Em carregar_dados_iniciais, crie o cenário de empréstimos, devoluções do histórico e manutenções só uma vez: se já existir algum empréstimo de usuário cujo username começa com demo_, pule essa parte. Categorias, equipamentos e contas continuam com get_or_create. Acrescente em acervo/tests/unit/test_dados_iniciais.py um teste que roda o comando, roda de novo com unittest.mock.patch("django.utils.timezone.localdate") devolvendo o dia seguinte e confere que as contagens de Emprestimo, Devolucao e Manutencao não mudaram.
> 2. Crie o equipamento NB-003 ("Notebook reserva", Notebooks) e use ele no pedido APROVADO do demo_solicitante que demonstra a recusa da história 6, no lugar do NB-001. Ajuste o teste da recusa.
> 3. Na manutenção encerrada da CAM-003, depois de criar, ajuste data_inicio para 5 dias atrás com Manutencao.objects.filter(pk=...).update(...), para o início ficar antes do fim. Nos empréstimos DEVOLVIDO do histórico, ajuste Devolucao.data_devolucao para a data da devolução prevista do empréstimo, também com update. Teste que a manutenção encerrada tem data_inicio < data_fim.
> 4. No README, em "Roteiro da demonstração": no começo, acrescente "Para voltar os dados ao estado inicial: docker compose down -v e docker compose up." Reescreva o passo da história 2: entrar como demo_solicitante, em /disponiveis/ filtrar de hoje até amanhã, clicar em "Pedir" na CAM-001 e, na tela do pedido, trocar as datas para daqui a 3 e 4 dias. O pedido é recusado com a mensagem de que a câmera já está reservada. No passo da história 6, troque o notebook pelo NB-003.
> 5. No PROMPTS.md, sem mudar o texto de nenhum prompt: garanta uma linha em branco antes de cada título ## e antes de cada linha Resultado:; volte ao texto do main para os resultados da história 10 e da revisão do PR 16; deixe Resultado vazio nas entradas dados iniciais de demonstração, história 8 e segunda revisão do PR 18. Remova a cerca css da entrada de dados iniciais. Escreva o arquivo com quebras LF, sem CR, e com quebra de linha final.
>
> Siga o AGENTS.md. Rode uv run ruff format ., uv run manage.py test --shuffle e uv run pre-commit run --all-files. Os três precisam passar. Mostre git diff origin/main -- PROMPTS.md e liste as linhas Resultado vazias. Não faça commit.

Resultado: aceito após ajustes: a criação do cenário agora é ignorada quando já existem empréstimos de contas demo.

## 2026-12-05 - Francisco - Claude Code - estilo das telas

Prompt:
> Etapa 9 do plano: estilo das telas. Siga o AGENTS.md e o docs/estilo-telas.md, que traz as regras de estilo, as heurísticas de Nielsen e de mobile, o texto da tela de login e a verificação. Trabalhe na branch feat/estilo-telas, criada a partir de origin/main atualizada (git fetch origin).
>
> 1. Tire o <style> de acervo/templates/base.html e crie acervo/static/acervo/estilo.css, carregado com {% load static %}. Sem CDN, sem framework CSS e sem JavaScript: o sistema precisa funcionar só com docker compose up, sem internet.
> 2. Estilize o que todas as telas usam, refaça a tela de login como o documento descreve e confira que a página 403 também fica com o estilo.
> 3. Não mexa em models, views, settings, regras de negócio nem no texto das mensagens. Mude a estrutura dos templates só no mínimo que o documento permite.
> 4. Crie acervo/tests/integration/test_estilo.py com o teste de integração descrito no documento: o CSS é encontrado pelo staticfiles e login, início e 403 trazem o link para ele.
> 5. Rode uv run ruff format ., uv run coverage run manage.py test --shuffle, uv run coverage report e uv run pre-commit run --all-files. Tudo precisa passar e a cobertura precisa continuar acima de 95%.
> 6. Acrescente uma entrada no fim do PROMPTS.md com o título "## 2026-12-05 - Francisco - Claude Code - estilo das telas", este pedido em texto puro, cada linha começando com "> ", e a linha "Resultado:" vazia. Não altere nenhuma entrada antiga. Linha em branco antes do título e antes de "Resultado:", quebras LF e quebra de linha no fim. Mostre git diff -- PROMPTS.md.
> 7. Não use travessão nem traço médio. Não faça commit nem push. No fim, explique o que mudou em cada arquivo e qual heurística cada decisão atende, diga qual teste quebra se alguém apagar o link do CSS do base.html e o que você não conseguiu verificar.

Resultado: aceito com ajustes: o assistente trocou {{ form.as_p }} por {{ form }} em dez templates para mostrar o erro abaixo do campo e colocou as mensagens dentro do main, além do mínimo pedido; a conferência no Chrome a 320px e 1024px corrigiu a borda do campo inválido e o alinhamento do menu. Não foi testado com docker compose nem no Safari, e a 320px as ações Aprovar e Negar só aparecem rolando a tabela.

## 2026-12-05 - Francisco - Claude Code - ajuste do estilo no celular

Prompt:
> Ajuste da etapa 9, estilo das telas no celular. Continue na branch feat/estilo-telas, sem criar outra, e siga o AGENTS.md e o docs/estilo-telas.md.
>
> Problema: a 320px, as colunas de ação das tabelas, como Aprovar e Negar em pedidos pendentes, só aparecem rolando a tabela para o lado. Em celular, a ação principal da tela não pode ficar escondida.
>
> 1. Em tela estreita (até 639px), faça as tabelas de listagem virarem uma lista de cartões: cada linha vira um bloco, cada célula mostra o nome da coluna antes do valor, e os botões e links de ação ficam visíveis sem rolar para o lado. Acima de 640px, a tabela continua como está.
> 2. Para isso, acrescente data-label="..." em cada <td> das tabelas, com o mesmo texto do <th> da coluna, e esconda o <thead> só visualmente no estreito, sem display: none. Não mude nenhum texto, view, model ou regra. Mantenha a linha de estado vazio (colspan) legível, o destaque de .atrasado e os alvos de toque de pelo menos 44px.
> 3. Atualize no docs/estilo-telas.md só a linha de mobile sobre tabelas, que hoje diz que elas rolam dentro delas, para dizer que no estreito as linhas viram cartões.
> 4. Confira no navegador as larguras 320px, 390px, 899px, 900px e 1024px, com os dados de demonstração: sem rolagem horizontal da página, ações visíveis em pedidos pendentes, entregas, devoluções, manutenções, meus empréstimos e disponíveis, e o login trocando de uma para duas colunas em 900px. Confira também com a emulação de movimento reduzido ligada. Diga o que não conseguiu conferir.
> 5. Rode uv run coverage run manage.py test --shuffle, uv run coverage report e uv run pre-commit run --all-files. Tudo precisa passar e a cobertura precisa continuar acima de 95%.
> 6. Acrescente uma entrada no fim do PROMPTS.md com o título "## 2026-12-05 - Francisco - Claude Code - ajuste do estilo no celular", este pedido em texto puro, cada linha começando com "> ", e a linha "Resultado:" vazia. Não altere nenhuma entrada antiga, inclusive o Resultado da entrada do estilo das telas. Linha em branco antes do título e antes de "Resultado:", quebras LF e quebra de linha no fim. Mostre git diff -- PROMPTS.md.
> 7. Não use travessão nem traço médio. Não faça commit nem push. No fim, explique o que mudou em cada arquivo, qual teste quebra se alguém apagar um data-label e o que não foi verificado.

Resultado: aceito com ajustes: os cartões resolveram as ações escondidas a 320px, mas a conferência extra em 640px e 768px achou ações escondidas e rolagem lateral em manutenções, corrigidas na entrada seguinte (largura dos cartões). Dois testes de meus empréstimos passaram a procurar a célula pelo data-label, e um teste novo confere que cada data-label bate com o cabeçalho da coluna.

## 2026-12-05 - Francisco - Claude Code - largura dos cartões

Prompt:
> Ajuste da etapa 9, largura dos cartões das tabelas. Continue na branch feat/estilo-telas, sem criar outra, e siga o AGENTS.md e o docs/estilo-telas.md.
>
> Problema: entre 640px e uns 700px, as ações de algumas tabelas ficam escondidas na rolagem de dentro da tabela, e entre 768px e uns 800px a página de manutenções rola para o lado, porque as seis colunas não cabem.
>
> 1. No acervo/static/acervo/estilo.css, troque o ponto de virada das tabelas: cartões até 899px e tabela a partir de 900px, a mesma largura em que o login passa para duas colunas. Mude só os pontos de virada das tabelas, nada mais.
> 2. No docs/estilo-telas.md, atualize só a linha das tabelas no mobile, para 899px e 900px.
> 3. Confira no navegador, nas dez telas de listagem com os dados de demonstração, as larguras 320px, 640px, 700px, 768px, 800px, 810px, 899px, 900px e 1024px: sem rolagem horizontal da página e com as ações visíveis. Diga o que não conseguiu conferir.
> 4. Rode uv run coverage run manage.py test --shuffle, uv run coverage report e uv run pre-commit run --all-files. Tudo precisa passar e a cobertura precisa continuar acima de 95%.
> 5. Acrescente uma entrada no fim do PROMPTS.md com o título "## 2026-12-05 - Francisco - Claude Code - largura dos cartões", este pedido em texto puro, cada linha começando com "> ", e a linha "Resultado:" vazia. Não altere nenhuma entrada antiga, inclusive os Resultados já preenchidos. Linha em branco antes do título e antes de "Resultado:", quebras LF e quebra de linha no fim. Mostre git diff -- PROMPTS.md.
> 6. Não use travessão nem traço médio. Não faça commit nem push. No fim, explique o que mudou em cada arquivo e o que não foi verificado.

Resultado: aceito como veio: os cartões passaram a valer até 899px e a tabela volta a partir de 900px. Nas dez telas e nove larguras conferidas no Chrome, nenhuma página rolou para o lado nem escondeu ação. A tabela de manutenções cabe justa a 900px com os dados de demonstração. Não testado com leitor de tela.

## 2026-12-06 - Francisco - Claude Code - select no Safari

Prompt:
> Correção do select no Safari, na branch do PR #19 (feat/estilo-telas). Siga o AGENTS.md e o docs/estilo-telas.md.
>
> Problema: no motor do Safari (WebKit), o select de categoria fica menor que os outros campos, porque o Safari ignora altura e espaçamento no select padrão.
>
> 1. No acervo/static/acervo/estilo.css, tire a aparência nativa dos select (appearance: none, com o prefixo -webkit-appearance) e desenhe a setinha no próprio CSS, com um SVG embutido em data URI, sem arquivo nem requisição externa. O select precisa ter a mesma altura (pelo menos 44px), borda, raio, padding e font-size (16px) dos outros campos, espaço à direita para a setinha e o mesmo :focus-visible. Se o input de data também ficar com altura diferente no WebKit, iguale também.
> 2. Só CSS. Não mexa em templates, views, forms nem testes.
> 3. Confira no Chrome que nada mudou a 320px, 390px, 899px e 900px. Se conseguir abrir um navegador com motor WebKit, confira nele as telas de disponíveis e do relatório. Se não conseguir, diga que não conferiu no WebKit.
> 4. Rode uv run coverage run manage.py test --shuffle, uv run coverage report e uv run pre-commit run --all-files. Tudo precisa passar e a cobertura precisa continuar acima de 95%.
> 5. Faça dois commits, em português e sem acentos, sem linha de coautoria e sem pular hook: "fix: ajusta o select no safari" (só o CSS) e "docs: registra o prompt do select no safari" (só o PROMPTS.md).
> 6. No PROMPTS.md, acrescente no fim a entrada "## 2026-12-06 - Francisco - Claude Code - select no Safari", com este pedido em texto puro, cada linha começando com "> ", e a linha "Resultado:" vazia. Não altere nenhuma entrada antiga, inclusive os Resultados vazios das entradas do estilo, que eu preencho.
> 7. Faça push na branch do PR #19, mas não faça merge. Não use travessão nem traço médio. No fim, explique o que mudou e o que não foi verificado.

Resultado: aceito como veio: o select de categoria usa appearance none e uma setinha desenhada no CSS, e fica com a mesma altura dos outros campos. Conferido no Safari de verdade e no Chrome.

## 2026-12-06 - Francisco - Claude Code - situacao e ordem em Meus emprestimos

Prompt:
> Ajuste da tela Meus empréstimos (história 3). Siga o AGENTS.md. Trabalhe na branch feat/meus-emprestimos-situacao, criada a partir de origin/main atualizada (git fetch origin).
>
> Problema: na tela Meus empréstimos, o status "Aprovado" parece dizer que o solicitante já está com o equipamento, mas significa só que o gestor aceitou e o equipamento está reservado, ainda sem entrega. Além disso, os empréstimos devolvidos aparecem no topo da lista, porque a ordem é pela data do pedido.
>
> 1. Em acervo/templates/acervo/meus_emprestimos.html, mostre "Aprovado, aguardando retirada" na coluna Situação quando o status for APROVADO. Mude só esse texto nesse template. Não mude o rótulo do status no model, porque outras telas usam "Aprovado".
> 2. Em acervo/views.py, na view meus_emprestimos, ordene por data de retirada prevista decrescente e, para desempatar, por pk decrescente. Não mude mais nada na view.
> 3. Testes em acervo/tests/integration/test_meus_emprestimos.py, que é o arquivo da história 3: um teste que confere o texto "Aprovado, aguardando retirada" para um pedido aprovado e que os outros status continuam com o texto de antes, e um teste que cria empréstimos com datas de retirada diferentes e confere a ordem da lista. Os testes existentes devem continuar passando sem mudar assertions. Se precisar mudar algum, explique o motivo.
> 4. Rode uv run coverage run manage.py test --shuffle, uv run coverage report e uv run pre-commit run --all-files. Tudo precisa passar e a cobertura precisa continuar acima de 95%.
> 5. Se conseguir abrir um navegador, entre como demo_solicitante, abra /meus-emprestimos/ a 390px e a 1024px e confira o texto novo, a ordem e o destaque de atraso. Se não conseguir, diga que não conferiu.
> 6. Acrescente uma entrada no fim do PROMPTS.md com o título "## 2026-12-06 - Francisco - Claude Code - situacao e ordem em Meus emprestimos", este pedido em texto puro, cada linha começando com "> ", e a linha "Resultado:" vazia, para eu preencher. Não altere nenhuma entrada antiga. Linha em branco antes do título e antes de "Resultado:", quebras LF e quebra de linha no fim. Mostre git diff -- PROMPTS.md.
> 7. Não use travessão nem traço médio. Não faça commit nem push. No fim, explique o que mudou em cada arquivo, qual teste quebra se alguém voltar a ordenar pela data do pedido e o que não foi verificado.

Resultado: aceito como veio: o status Aprovado aparece como "Aprovado, aguardando retirada" só em Meus empréstimos, e a lista passou a ordenar pela data de retirada, com desempate pelo pk. O assistente conferiu no Chrome e no WebKit a 390px e a 1024px. Ficaram de fora: um atrasado antigo pode aparecer abaixo de pedidos mais recentes, e o Sair quebra de linha a 1024px para o solicitante, o que já acontecia antes.
  
## 2026-12-06 - Francisco - Claude Code - inicio por perfil

Prompt:
> Início com resumo por perfil. Siga o AGENTS.md e, nas telas, o docs/estilo-telas.md. Trabalhe na branch feat/inicio-por-perfil, criada a partir de origin/main atualizada (git fetch origin).
>
> Problema: o Início só mostra a saudação e é a primeira tela depois do login. Ele deve mostrar, para cada perfil, um resumo do que precisa de atenção, com atalhos para as telas que já existem.
>
> 1. Em acervo/templates/acervo/inicio.html e na view inicio, mantenha a saudação "Olá, ..." e a frase "Você entrou como ..." exatamente como estão e acrescente, por perfil:
>    - Solicitante: "Com você agora" (empréstimos em andamento), "Em atraso" (com a classe atrasado quando maior que zero), "Aguardando decisão" (pendentes) e "Aprovados, aguardando retirada" (aprovados), cada número com link para /meus-emprestimos/, e o botão "Pedir um equipamento" para /disponiveis/. Só contam os empréstimos do próprio usuário.
>    - Gestor: "Pedidos pendentes" (link para pedidos_pendentes), "Entregas a fazer" (aprovados, link para emprestimos_aprovados), "Devoluções em andamento" (link para emprestimos_em_andamento), "Em atraso" (com destaque quando maior que zero, link para emprestimos_em_andamento) e "Equipamentos em manutenção" (manutenções em aberto, link para manutencoes).
>    - Administrador: "Empréstimos em atraso" (link para relatorio) e os atalhos "Categorias" e "Relatório".
> 2. Reaproveite as consultas que já existem, como Emprestimo.objects.atrasados(). Se precisar de consulta nova, ponha no queryset do model, sem regra de negócio nova e sem mudar models e migrations. Não mude as outras telas.
> 3. No estilo.css, siga o docs/estilo-telas.md: cartões de resumo em uma coluna no celular e em grade a partir de 640px, número grande, rótulo visível, alvos de pelo menos 44px, contraste de pelo menos 4,5:1 e nenhum estado só pela cor. Mude só o necessário.
> 4. Testes em acervo/tests/integration/test_inicio.py: para cada perfil, os números certos com dados criados no teste (inclusive o atraso), os links certos, a ausência dos números de outro perfil e de empréstimos de outro solicitante, o destaque de atraso só quando há atraso, e quem não entrou vai para o login. Se criar consulta nova no model, teste unitário dela. O test_base.py deve continuar passando sem mudança.
> 5. Não altere o README, eu atualizo no fim.
> 6. Confira no navegador, com as contas demo_solicitante, demo_atrasado, demo_gestor e demo_admin, a 320px, 390px, 900px e 1024px, no Chrome e no WebKit se tiver. Diga o que não conseguiu conferir.
> 7. Rode uv run ruff format ., uv run coverage run manage.py test --shuffle, uv run coverage report e uv run pre-commit run --all-files. Tudo precisa passar e a cobertura precisa continuar acima de 95%.
> 8. Acrescente no fim do PROMPTS.md a entrada "## 2026-12-06 - Francisco - Claude Code - inicio por perfil", com este pedido em texto puro, cada linha começando com "> ", e a linha "Resultado:" vazia. Não altere nenhuma entrada antiga. Linha em branco antes do título e antes de "Resultado:", quebras LF e quebra de linha no fim. Mostre git diff -- PROMPTS.md.
> 9. Não use travessão nem traço médio. Não faça commit nem push. No fim, explique o que mudou em cada arquivo, qual teste quebra se alguém mostrar os números de um perfil para outro e o que não foi verificado.

Resultado: aceito como veio: o Início mostra, para cada perfil, cartões de resumo com números e atalhos, reaproveitando as consultas existentes e sem criar regra, model nem migração. O assistente conferiu as quatro contas de demonstração a 320px, 390px, 900px e 1024px no Chrome e no WebKit. Decisões dele que mantive: "Pedir um equipamento" é um formulário GET para respeitar a regra de que link não parece botão, e o administrador também tem destaque de atraso. Não testado no Safari de verdade, no Firefox nem com leitor de tela.

## 2026-12-06 - Francisco - Claude Code - cadastro de equipamentos e busca na manutencao

Prompt:
> Cadastro de equipamentos pelo gestor do acervo e busca na manutenção. Siga o AGENTS.md e, nas telas, as regras de estilo do docs/estilo-telas.md. Trabalhe na branch feat/cadastro-equipamentos, criada a partir de origin/main atualizada (git fetch origin).
>
> Problema: hoje os equipamentos só entram pela carga de demonstração. O docs/plano.md, em Cuidados, diz que o gestor precisa cadastrar equipamentos sem ser superusuário. O cadastro é por unidade: cada equipamento físico é um registro com o seu código de patrimônio.
>
> 1. Telas, só para o gestor do acervo, com o decorador perfil como nas outras telas dele:
>    - /equipamentos/ (nome "equipamentos"): tabela com Código de patrimônio, Nome, Categoria e Situação ("Ativo" ou "Fora de uso"), em ordem de categoria e código, com o link "Novo equipamento" acima e o link "Editar" em cada linha. Cada td com data-label igual ao th e a linha vazia "Nenhum equipamento cadastrado." com colspan.
>    - /equipamentos/novo/ (nome "equipamento_novo") e /equipamentos/<pk>/ (nome "equipamento_editar"): uma view só, no mesmo formato de categoria_form, com a mensagem "Equipamento {equipamento} salvo." e volta para a lista.
>    - "Equipamentos" no menu do gestor, depois de Devoluções, com aria-current como os outros links.
> 2. EquipamentoForm em acervo/forms.py, um ModelForm com nome, codigo_patrimonio, categoria e fora_de_uso. Rótulos "Nome", "Código de patrimônio", "Categoria" e "Fora de uso", com as categorias em ordem alfabética. Texto de ajuda em fora_de_uso: "Equipamento fora de uso não aparece como disponível e não pode ser pedido nem entregue." Código repetido é recusado com a mensagem "Já existe um equipamento com este código de patrimônio.", porque a mensagem padrão do Django usaria o nome do campo do model.
> 3. Não crie regra de negócio nova nem mude models e migrations. Sem exclusão: equipamento com empréstimos ou manutenções não pode ser apagado (PROTECT), e para tirar um item de circulação o gestor marca "Fora de uso", que já faz o pedido e a entrega serem recusados.
> 4. No estilo.css, o checkbox de "Fora de uso" não pode herdar a largura total e a altura dos outros campos: caixa ao lado do rótulo, área clicável de pelo menos 44px de altura e o mesmo :focus-visible. Mude só o necessário para o checkbox.
> 5. Testes:
>    - acervo/tests/integration/test_equipamentos.py: o gestor vê a lista, cria um equipamento e edita outro, conferindo a mensagem e o banco; código repetido é recusado na tela, com a mensagem e sem registro novo no banco, e o mesmo código é aceito ao editar o próprio equipamento; solicitante e administrador recebem 403 no GET e no POST, sem mudança no banco; quem não entrou vai para o login; o equipamento novo aparece em Equipamentos disponíveis para o solicitante, e o marcado como fora de uso some de lá.
>    - Em acervo/tests/unit/test_forms.py, o EquipamentoForm recusa código repetido com a mensagem acima.
>    - Acrescente /equipamentos/ às páginas de CartoesNoCelularTests em acervo/tests/integration/test_estilo.py.
> 6. No README, acrescente na tabela "Telas por perfil" a linha do gestor com /equipamentos/ e, na coluna História, "Cadastro de apoio". Não mude as dez histórias.
> 7. Busca na manutenção (história 8), em parte separada do cadastro para poder ir em commit próprio:
>    - Na tela /manutencoes/, na seção "Enviar equipamento para manutenção", acrescente um formulário GET com class="filtro", o campo "Buscar equipamento" (nome ou código de patrimônio, sem diferenciar maiúsculas de minúsculas) e o botão "Buscar".
>    - A lista passa a mostrar só equipamentos sem manutenção em aberto e, com busca, só os que combinam. Ponha as consultas novas no EquipamentoQuerySet (por exemplo sem_manutencao_aberta() e busca(texto)), sem mudar models, migrations nem a regra de manutenção: registrar manutenção continua recusando equipamento que já tem uma em aberto.
>    - Troque a mensagem da lista vazia para "Nenhum equipamento encontrado.", já que agora ela pode ficar vazia pela busca ou porque todos estão em manutenção.
>    - Testes nos arquivos da história 8, acervo/tests/unit/test_manutencao.py e acervo/tests/integration/test_manutencao.py: busca por nome e por código, com maiúsculas e minúsculas; equipamento com manutenção em aberto não aparece e volta a aparecer depois de liberado; busca sem resultado mostra a mensagem; solicitante e administrador continuam com 403 e o banco não muda.
> 8. Cabeçalho a 1024px: o nome do usuário e o botão Sair ficam juntos, e o Sair nunca cai sozinho para a segunda linha, tanto para o solicitante quanto para o gestor com o link novo no menu. Só CSS, o mínimo necessário.
> 9. Confira no navegador, com os dados de demonstração, em 320px, 900px e 1024px, no Chrome e no WebKit: a lista de equipamentos em cartões e em tabela, o erro de código repetido, o checkbox, o menu do gestor com o link novo sem quebrar o cabeçalho, e a busca na manutenção. Diga o que não conseguiu conferir.
> 10. Rode uv run ruff format ., uv run coverage run manage.py test --shuffle, uv run coverage report e uv run pre-commit run --all-files. Tudo precisa passar e a cobertura precisa continuar acima de 95%.
> 11. Acrescente no fim do PROMPTS.md a entrada "## 2026-12-06 - Francisco - Claude Code - cadastro de equipamentos e busca na manutencao", com este pedido em texto puro, cada linha começando com "> ", e a linha "Resultado:" vazia. Não altere nenhuma entrada antiga. Linha em branco antes do título e antes de "Resultado:", quebras LF e quebra de linha no fim. Mostre git diff -- PROMPTS.md.
> 12. Não use travessão nem traço médio. Não faça commit nem push. No fim, explique o que mudou em cada arquivo, qual teste quebra se alguém tirar o perfil do gestor da view e o que não foi verificado.

Resultado: aceito como veio: o gestor cadastra e edita equipamentos em /equipamentos/ (sem exclusão, com "Fora de uso"), a lista de envio para manutenção ganhou busca por nome ou código e o cabeçalho a 1024px mantém o nome e o Sair juntos. Não há regra nem migração nova. O assistente conferiu a 320px, 900px e 1024px no Chrome e no WebKit. Ressalvas que mantive: no SQLite a busca ignora caixa só em letras sem acento, a lista de envio inclui equipamentos fora de uso, e a 320px o Sair fica embaixo do nome. Não testado no Safari de verdade, no Firefox nem com leitor de tela.

## 2026-12-07 - Francisco - Claude Code - botao de novo equipamento e nova categoria

Prompt:
> Botão de ação principal em Equipamentos e Categorias. Siga o AGENTS.md e o docs/estilo-telas.md. Trabalhe na branch feat/cadastro-equipamentos, que já tem o PR #22 aberto.
>
> Problema: em /equipamentos/ e /categorias/, "Novo equipamento" e "Nova categoria" são links de texto soltos acima da tabela e se perdem na tela. Como o docs/estilo-telas.md diz que link nunca parece botão, use o mesmo padrão de "Pedir um equipamento" no Início: um formulário GET com um botão primário.
>
> 1. Em acervo/templates/acervo/equipamentos.html e categorias.html, troque o link por um formulário GET com action para equipamento_novo e categoria_nova e o botão "Novo equipamento" e "Nova categoria". O formulário não pode pegar o estilo de cartão de main > form: use uma classe própria e mude no estilo.css só o necessário. No celular o botão ocupa a largura toda e, a partir de 640px, fica do tamanho do texto, alinhado à esquerda acima da tabela.
> 2. Não mude views, urls, forms nem models.
> 3. Se algum teste confere esses links, ajuste para conferir o formulário com a action certa e o botão com o texto. Explique cada assertion que mudar.
> 4. Confira no navegador, com demo_gestor e demo_admin, a 320px, 900px e 1024px, no Chrome e no WebKit: a aparência do botão, o foco do teclado e a ida para o formulário de cadastro. Diga o que não conseguiu conferir.
> 5. Rode uv run coverage run manage.py test --shuffle, uv run coverage report e uv run pre-commit run --all-files. Tudo precisa passar e a cobertura precisa continuar acima de 95%.
> 6. Acrescente no fim do PROMPTS.md a entrada "## 2026-12-07 - Francisco - Claude Code - botao de novo equipamento e nova categoria", com este pedido em texto puro, cada linha começando com "> ", e a linha "Resultado:" vazia. Não altere nenhuma entrada antiga. Linha em branco antes do título e antes de "Resultado:", quebras LF e quebra de linha no fim. Mostre git diff -- PROMPTS.md.
> 7. Não use travessão nem traço médio. Não faça commit nem push. No fim, explique o que mudou em cada arquivo e o que não foi verificado.

Resultado: aceito como veio: "Novo equipamento" e "Nova categoria" viraram botões primários, num formulário GET com classe própria, sem herdar o estilo de cartão dos formulários. Ocupam a largura toda no celular e ficam do tamanho do texto a partir de 640px. Views, urls, forms e models não mudaram.

## 2026-12-07 - Francisco - Claude Code - inicio do administrador

Prompt:
> Início do administrador. Siga o AGENTS.md e o docs/estilo-telas.md. Trabalhe na branch feat/inicio-administrador, criada a partir de origin/main atualizada (git fetch origin).
>
> Problema: no Início do administrador, os links "Categorias" e "Relatório" abaixo do cartão repetem o menu do cabeçalho e não informam nada.
>
> 1. Tire a lista de atalhos do administrador do acervo/templates/acervo/inicio.html e as regras de .atalhos do estilo.css, se mais nada as usar.
> 2. Acrescente ao resumo do administrador, depois de "Empréstimos em atraso", o cartão "Categorias cadastradas", com o número de categorias e link para /categorias/. Use a função cartao que já existe na view inicio. Sem regra de negócio nova e sem mudar models e migrations.
> 3. Os cartões do solicitante e do gestor não mudam.
> 4. Em acervo/tests/integration/test_inicio.py, ajuste o teste do administrador para conferir os dois cartões com os números e links certos e que não há mais a lista de atalhos. Os outros testes continuam sem mudar assertions.
> 5. Confira no navegador com demo_admin a 320px, 900px e 1024px, no Chrome e no WebKit. Diga o que não conseguiu conferir.
> 6. Rode uv run coverage run manage.py test --shuffle, uv run coverage report e uv run pre-commit run --all-files. Tudo precisa passar e a cobertura precisa continuar acima de 95%.
> 7. Acrescente no fim do PROMPTS.md a entrada "## 2026-12-07 - Francisco - Claude Code - inicio do administrador", com este pedido em texto puro, cada linha começando com "> ", e a linha "Resultado:" vazia. Não altere nenhuma entrada antiga. Linha em branco antes do título e antes de "Resultado:", quebras LF e quebra de linha no fim. Mostre git diff -- PROMPTS.md.
> 8. Não use travessão nem traço médio. Não faça commit nem push. No fim, explique o que mudou em cada arquivo, qual teste quebra se a lista de atalhos voltar e o que não foi verificado.

Resultado: aceito como veio: o Início do administrador perdeu os links que repetiam o menu e ganhou o cartão "Categorias cadastradas", ao lado de "Empréstimos em atraso", sem regra nova. O teste do administrador passou a conferir os dois cartões e a ausência da lista de atalhos. O assistente conferiu com demo_admin a 320px, 900px e 1024px no Chrome e no WebKit. Não testado no Safari de verdade, no Firefox nem com leitor de tela.

## 2026-12-07 - Murilo - Codex - plural na recusa da historia 6

Prompt:
> Correção do plural na recusa da história 6. Siga o AGENTS.md. Trabalhe na branch fix/plural-limite-itens, criada a partir de origin/main atualizada (git fetch origin).
>
> Problema: em Emprestimo.registrar_entrega(), em acervo/models.py, a recusa por limite diz "limite de 1 itens" quando o limite é 1, que é o caso dos dados de demonstração.
>
> 1. Use "item" quando o limite for 1 e "itens" nos outros casos. Não mude mais nada na mensagem nem na regra.
> 2. Ajuste acervo/tests/unit/test_dados_iniciais.py, que hoje espera "limite de 1 itens", e acrescente em acervo/tests/unit/test_entrega.py um teste com limite 1 que confere "limite de 1 item da categoria". Os testes com limite 2 continuam iguais.
> 3. Rode uv run coverage run manage.py test --shuffle, uv run coverage report e uv run pre-commit run --all-files. Tudo precisa passar e a cobertura precisa continuar acima de 95%.
> 4. Acrescente no fim do PROMPTS.md a entrada "## 2026-12-07 - Murilo - Codex - plural na recusa da historia 6", com este pedido em texto puro, cada linha começando com "> ", e a linha "Resultado:" vazia. Não altere nenhuma entrada antiga.
> 5. Não use travessão nem traço médio. Não faça commit. Explique o que mudou.

Resultado: aceito como veio.
  
## 2026-12-07 - Francisco - Claude Code - readme final e ensaio do clone limpo

Prompt:
> README final, com ensaio do clone limpo. Siga o AGENTS.md. Antes de tudo, rode gh pr view 23 --json state e confirme que o PR #23 está MERGED. Se não estiver, pare e me avise.
>
> 1. Troque para a main e atualize com git pull --ff-only. Apague as branches locais feat/meus-emprestimos-situacao, feat/inicio-por-perfil, feat/cadastro-equipamentos e feat/inicio-administrador só se git branch --merged main confirmar que já entraram. Depois crie a branch docs/readme-final a partir da main.
>
> 2. Ensaio do clone limpo, sem alterar nada: pare a stack do projeto com docker compose down, sem -v. Clone https://github.com/Muciri/Emprestai.git numa pasta temporária fora do projeto e, dentro dela, rode docker compose -p emprestai-limpo up --build, sem .env nem ajuste manual. Anote o tempo do build. Confira que as migrações rodam, que os dados de demonstração carregam e que http://localhost:8000/entrar/ abre o login com o CSS. Entre com as quatro contas do README e siga o roteiro da demonstração passo a passo, conferindo cada recusa e o texto de cada mensagem citada. Confira também o Início de cada perfil, Equipamentos e a busca na manutenção do gestor. Anote tudo o que não bater com o README. Depois rode docker compose -p emprestai-limpo down -v e apague a pasta do clone. Se o sistema não subir, pare e me mostre o erro exato, sem corrigir nada.
>
> 3. Na branch docs/readme-final, atualize o README para refletir o sistema entregue e cumprir a seção 10 do trabalho:
> - corrija só o texto do README nos pontos que não bateram no ensaio, nunca o código;
> - a linha "Cobertura atual" com o número real de uv run coverage report e a data de hoje;
> - a tabela "Telas por perfil" com as telas atuais: o Início de cada perfil, Equipamentos do gestor como "Cadastro de apoio", a busca na tela de manutenções e "Aprovado, aguardando retirada" em Meus empréstimos;
> - confira que cada método e arquivo de teste citado na seção Recusas existe;
> - acrescente uma seção curta "Arquivos de IA e documentos": AGENTS.md e CLAUDE.md (que aponta para o AGENTS.md), o PROMPTS.md com os pedidos e os resultados, e a pasta docs/ com o plano, o estilo das telas, as decisões da etapa 7 e a proposta;
> - não mude as dez histórias nem os critérios.
>
> 4. Confira a seção 10 do trabalho item por item contra o README e me mostre uma tabela com cada item e onde ele está. Confira que os links do README abrem.
>
> 5. Rode uv run coverage run manage.py test --shuffle, uv run coverage report e uv run pre-commit run --all-files. Tudo precisa passar e a cobertura precisa continuar acima de 95%. Depois suba de novo a stack do projeto com docker compose up -d.
>
> 6. Acrescente no fim do PROMPTS.md a entrada "## 2026-12-07 - Francisco - Claude Code - readme final e ensaio do clone limpo", com este pedido em texto puro, cada linha começando com "> ", e a linha "Resultado:" vazia. Não altere nenhuma entrada antiga. Linha em branco antes do título e antes de "Resultado:", quebras LF e quebra de linha no fim. Mostre git diff -- PROMPTS.md.
>
> 7. Não use travessão nem traço médio. Não faça commit nem push. No fim, diga o tempo do build, o que passou e o que falhou no ensaio, o que mudou no README e o que não foi verificado.

Resultado: aceito com ajustes: o ensaio do clone limpo subiu o sistema e confirmou o roteiro, as três recusas e os 403, e o README foi atualizado com as mensagens como aparecem na tela, o passo da entrega antes da devolução na história 7, as telas atuais e a seção de arquivos de IA. O ensaio achou dois problemas, tratados depois: a montagem .:/app falhava no Colima fora da pasta pessoal (entrada seguinte) e a recusa da história 6 dizia "1 itens" (correção do Murilo). O link antigo da proposta respondia 401 sem login. Build sem cache e outra máquina ficaram para o clone limpo do Murilo.

## 2026-12-07 - Francisco - Claude Code - compose sem montar a pasta

Prompt:
> Ajuste do compose e do README, na branch docs/readme-final, que já tem o README atualizado e a entrada do readme final no PROMPTS.md, sem commit. Siga o AGENTS.md.
>
> Problema: com a linha ".:/app" em volumes no docker-compose.yml, quem usa Colima e clona fora da pasta pessoal sobe o web sem código, e ele cai com "Failed to spawn: manage.py". O Dockerfile já copia o código para a imagem.
>
> 1. No docker-compose.yml, tire a montagem .:/app do serviço web. Não mude mais nada no compose nem no Dockerfile.
> 2. No README, em "Como rodar", acrescente uma linha dizendo que o código vai para a imagem no build, então, depois de mudar o código, é preciso rodar docker compose up --build, e que para desenvolver vale uv run manage.py runserver.
> 3. Se o PR de correção do plural da história 6 já estiver na main (gh pr list --state merged --search "plural"), rode git fetch origin e git merge origin/main, mantendo as entradas do PROMPTS.md na ordem da main, com as minhas por último, e atualize no README a citação da recusa da história 6 para o texto novo. Se não estiver, não faça nada aqui e me avise.
> 4. Repita o ensaio do clone limpo, agora clonando numa pasta fora da pasta pessoal, como /tmp: docker compose -p emprestai-limpo up --build, conferir /entrar/ com o CSS e a recusa da história 6 com demo_gestor. Depois rode docker compose -p emprestai-limpo down -v, apague a pasta e a imagem emprestai-limpo-web e suba de novo a stack do projeto com docker compose up -d --build. Observação: o clone vem do GitHub, então ainda terá o .:/app; para provar a correção, copie o docker-compose.yml desta branch para o clone antes de subir, e diga que fez isso.
> 4b. No README, troque o link da proposta aprovada para https://docs.google.com/document/d/11r7xPQoAx7mRZW_5g1-py2ij-CuxdXkIwpx_mqPktQg/edit?usp=sharing e confira com curl que ele não responde 401.
> 5. Rode uv run coverage run manage.py test --shuffle, uv run coverage report e uv run pre-commit run --all-files.
> 6. Acrescente no fim do PROMPTS.md a entrada "## 2026-12-07 - Francisco - Claude Code - compose sem montar a pasta", com este pedido em texto puro, cada linha começando com "> ", e a linha "Resultado:" vazia. Não altere nenhuma entrada antiga.
> 7. Não use travessão nem traço médio. Não faça commit nem push. Diga o que mudou e o resultado do ensaio.

Resultado: aceito como veio: o serviço web deixou de montar a pasta do projeto e passou a usar o código copiado na imagem pelo Dockerfile. O README explica que mudanças de código pedem docker compose up --build e que para desenvolver vale uv run manage.py runserver com SQLite, e passou a apontar para o link da proposta aberto para leitura. Um novo clone em /tmp, com o compose desta branch, subiu com o CSS e mostrou a recusa da história 6. Não testado sem cache, no Docker Desktop nem no Linux.
