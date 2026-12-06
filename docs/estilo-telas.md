# Estilo das telas (etapa 9)

Especificação usada na etapa 9 do plano. O pedido enviado ao assistente está no PROMPTS.md.

## Limites técnicos

- CSS em `acervo/static/acervo/estilo.css`, carregado no `base.html` com `{% load static %}`.
- Sem CDN, sem framework CSS, sem JavaScript, sem fontes nem imagens externas. O sistema precisa funcionar só com `docker compose up`, sem internet.
- Fontes do sistema: Georgia, serif nos títulos; system-ui, -apple-system, "Segoe UI", Roboto, sans-serif no texto.
- O `settings.py` não muda. Com `DEBUG = True`, o `runserver` serve `/static/` pelo staticfiles. Não criar `STATIC_ROOT` nem usar WhiteNoise.
- Variáveis CSS no `:root` para cores, espaços e raios. Unidades em rem. Não fixar o `font-size` do html em px e não bloquear o zoom.
- Não mexer em models, views, urls, forms, regras de negócio nem no texto das mensagens e das telas, exceto o texto novo da apresentação do login.
- Nos templates, só o mínimo: classes e atributos (`aria-current`, `role`, `id`, classe `perigo` ou `secundario` nos botões) e os blocos novos do `base.html`.

## O que estilizar em todas as telas

Cabeçalho e menu, tabelas, formulários (rótulos, campos, `help_text` e erros de validação), botões, links, estado vazio das tabelas, mensagens por tipo (`success`, `error`, `warning`, `info`) e a classe `.atrasado`.

## Heurísticas de Nielsen e como foram aplicadas

| Heurística | Decisão |
|---|---|
| Visibilidade do estado do sistema | Link da página atual destacado no menu (`aria-current="page"`, via `request.resolver_match.url_name`). Lista de mensagens com `role="status"`. Foco do teclado sempre visível. |
| Correspondência com o mundo real | Nenhum texto existente é alterado. |
| Controle e liberdade | "Voltar" e ações de cancelar têm aparência de ação secundária e ficam sempre visíveis. |
| Consistência e padrões | Um único estilo por tipo de componente. O botão primário tem a mesma cor e a mesma posição em todos os formulários. Link nunca parece botão. |
| Prevenção de erros | Botões destrutivos (Negar, Cancelar pedido) com a classe `perigo`, distintos do primário e separados de Aprovar. |
| Reconhecimento em vez de memorização | Rótulo sempre visível acima do campo, nunca só placeholder. Menu sempre visível. |
| Flexibilidade e eficiência | Link "Ir para o conteúdo" no início do body, visível ao receber foco, e `id="conteudo"` no `main`. |
| Design minimalista | Uma cor de destaque além das quatro cores de estado. Sem sombras pesadas nem decoração. |
| Reconhecer, diagnosticar e corrigir erros | Erro de campo (`.errorlist`) logo abaixo do campo. Erro geral (`.errorlist.nonfield`) e mensagem `error` com borda lateral grossa além da cor. Campo inválido com borda de erro. Nenhum estado depende só da cor. `.atrasado` usa cor, negrito e borda ou fundo. |
| Ajuda e documentação | `help_text` discreto. Estado vazio das tabelas centralizado e em cor suave. |

## Heurísticas para mobile

Mobile first, com media queries `min-width`, de 320px a 1024px.

- Sem rolagem horizontal da página a 320px. Até 899px, cada linha das tabelas vira um cartão: o `thead` fica escondido só visualmente, cada célula mostra o nome da coluna (`data-label`) antes do valor e os botões e links de ação ficam visíveis sem rolar para o lado. A partir de 900px, volta a ser tabela.
- Alvos de toque de pelo menos 44px de altura e largura, com pelo menos 8px entre alvos vizinhos.
- Campos com `font-size` de pelo menos 16px e largura total, para o iOS não dar zoom ao focar.
- Formulários em uma coluna. No estreito, o botão primário ocupa a largura toda.
- O menu quebra em linhas (`flex-wrap`), sem esconder nada atrás de JavaScript. O nome do usuário e o Sair continuam acessíveis.
- Contraste mínimo de 4,5:1 para texto e 3:1 para bordas de campos. `:focus-visible` com contorno de pelo menos 2px.
- Nada depende de hover. `prefers-reduced-motion` respeitado. Sem larguras fixas em px nos contêineres.

## Tela de login

Referência de layout: a tela de login do Caixa Aberto, com duas áreas (apresentação do sistema e cartão de login), fundo neutro quente (`#f1f0ea`), texto azul escuro (`#16233d`) e títulos em serifa.

- Reescrever `acervo/templates/registration/login.html`. O `base.html` ganha só dois blocos: um em volta do `<header>`, para o login não repetir o cabeçalho, e um para a classe do `<body>`.
- A partir de uns 900px, duas colunas: apresentação à esquerda (cerca de 60%) e cartão à direita (cerca de 40%), centralizados na vertical.
- Em tela estreita, uma coluna com o cartão primeiro, para o formulário aparecer sem rolar. No HTML o formulário vem primeiro e `grid-template-areas` põe a apresentação à esquerda no desktop.
- A página tem um só h1, o da apresentação. O cartão tem h2 "Entrar".
- O formulário atual não muda: campos, rótulos, mensagens de erro, `csrf_token`, campo oculto `next` e botão "Entrar". O erro de credenciais inválidas aparece dentro do cartão, com o estilo de erro.
- Sem links "Esqueci minha senha" nem "Solicitar acesso", porque essas telas não existem.

### Texto da apresentação

O texto vem do README.

- Rótulo: CONTROLE DE EQUIPAMENTOS COMPARTILHADOS
- h1: Saiba quem está com cada equipamento e até quando.
- Chamada: Peça, aprove, entregue e receba de volta câmeras, notebooks, drones e projetores, com a condição de cada devolução registrada.

Seção "O que o Emprestaí faz", com itens numerados:

1. 01 Consulta por categoria e período: veja o que está livre antes de pedir.
2. 02 Pedido com datas: o pedido é recusado se o equipamento já estiver reservado, emprestado ou em manutenção.
3. 03 Entrega e devolução: o gestor registra a entrega e a condição em que o item volta.
4. 04 Manutenção com histórico: o equipamento com defeito sai da lista até ser liberado.
5. 05 Relatório: empréstimos em atraso e equipamentos mais usados, por categoria e período.

Seção "Três perfis":

- Solicitante: pede, acompanha e cancela pedidos.
- Gestor do acervo: aprova pedidos e registra entregas, devoluções e manutenções.
- Administrador: define o prazo e o limite de cada categoria e vê o relatório.

## Página 403

`403.html` estende o `base.html`. Conferir que o estilo aparece e que a mensagem fica legível, mexendo só em classes se precisar.

## Verificação

- Teste de integração em `acervo/tests/integration/test_estilo.py`: o staticfiles encontra `acervo/estilo.css`, o CSS tem os seletores `.atrasado`, `.success`, `.error`, `.warning` e `.info`, e login, início e 403 trazem o link para o CSS e não trazem `<style`.
- Contraste calculado com Python para os pares de cor do CSS.
- Ruff, testes com `--shuffle`, cobertura acima de 95% e pre-commit passando.
- O que não puder ser conferido no navegador (larguras de 320px e 1024px) fica declarado, não afirmado.
