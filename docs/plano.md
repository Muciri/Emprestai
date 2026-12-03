# Plano de trabalho

Repositório reiniciado em 03/12. Entrega e apresentação em 09/12, às 14h40.

## Ordem

| Etapa | O que | Quem | Até |
|---|---|---|---|
| 0 | Assinatura de commits e usuários do GitHub na proposta | os dois | 03/12 |
| 1 | `.gitignore`, `AGENTS.md`, `CLAUDE.md`, `PROMPTS.md`, plano e README | Francisco, revisão de Murilo | 03/12 |
| 2 | Django vazio com `uv` | Murilo | 03/12 |
| 3 | Pre-commit e cobertura, hooks nas duas máquinas | Francisco | 04/12 |
| 4 | Pipeline verde, validando as mensagens de commit | Francisco | 04/12 |
| 5 | Docker Compose com o sistema vazio | Murilo | 04/12 |
| 6 | Models e migração | os dois | 04/12 |
| 7 | Histórias 9 e 1 a 4 | Francisco | 07/12 |
| 7 | Histórias 5 a 8 e 10 | Murilo | 07/12 |
| 8 | Dados iniciais carregados pelo compose | Murilo | 07/12 |
| 9 | Estilo (Francisco) e README completo (os dois) | os dois | 08/12 |
| 10 | Clone limpo, `docker compose up` e ensaio | os dois | 08/12 |

Cada história inclui regra, tela, testes unitários e de integração. O `PROMPTS.md` é atualizado no mesmo pull request do código.

## Cuidados

- Criar o projeto Django sem pacote extra em `src/`
- Separar os testes em unitários e de integração desde o primeiro
- Testar a recusa por conflito de datas também pela tela
- Mostrar ao solicitante o motivo da recusa
- Só criar o campo `ativa` na categoria se ele tiver efeito
- O gestor precisa cadastrar equipamentos sem ser superusuário
- Decidir antes dos models se "danificado" e "com defeito" são condições diferentes
- Juntar pull requests com "Create a merge commit", com título convencional

## Apresentação

Histórias a demonstrar: 2, 5, 6, 7 e 10.
