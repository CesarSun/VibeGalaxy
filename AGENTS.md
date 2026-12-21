# AGENTS.md — Regras do projeto VibeGalaxy

Regras para qualquer agente de IA que trabalhe neste repositório. Regras gerais de método ficam nos pacotes selecionados (`.ia/pacotes.json`), não aqui.

## Estado
- Etapa atual: **F4 — E-F4.1 pronto localmente; E-F4.2 em esboço, aguardando escolhas do dono** (perfis públicos `/@endereço`, boas-vindas, editar perfil, classificação com correção e contestação, aba Criadores com filtro Independentes; D-079; foto do perfil, D-080). F3 concluída exceto provedores pagos, que dependem da hospedagem (D-005). Esquema de dados aprovado (D-065, `docs/04a-esquema-logico.md`); design system aprovado (D-055). Cada dependência nova continua exigindo aprovação explícita.
- Decisões: `.ia/decisoes.md`. Só o usuário aprova; proposta não é decisão.
- Continuidade: `.ia/continuidade.md`. Leia primeiro ao retomar.

## Regras invioláveis
1. **Bancos de dados** (regra do usuário, revista em 2026-12-19, D-068):
   - **Produção e bancos de outros projetos:** só **leitura** (`SELECT`). Proibido qualquer comando que altere dados, estrutura ou permissões (`INSERT`, `UPDATE`, `DELETE`, `MERGE`, `DROP`, `TRUNCATE`, `ALTER`, `CREATE`, `GRANT`/`REVOKE`, `VACUUM FULL`, restaurações). Alteração necessária: preparar script para o usuário executar.
   - **Bancos locais exclusivos do VibeGalaxy** (`vibegalaxy_dev` e os temporários `test_vibegalaxy*`, do usuário `vibegalaxy`): a IA pode criar, migrar, popular e apagar.
   - Credenciais só no `.env` (fora do Git); nunca pedir nem registrar senhas de outros bancos.
2. `Triagem/` contém repositórios de terceiros, **somente leitura**: não alterar, não executar scripts, não instalar dependências deles, não copiar código sem licença validada (ver `docs/pesquisa/repositorios.md`). Fica fora do git.
3. Código do Open Launch **não pode ser incorporado** (licença exige selo "Powered by" em todas as páginas).
4. Sem instalar dependências, criar recursos pagos, publicar, fazer deploy ou push sem aprovação explícita.
5. Credenciais nunca versionadas; `.env.example` sem valores reais.
6. **Design e funcionalidades são decididos em conjunto com o usuário** (regra do usuário, 2026-12-14): a IA prepara análises, opções, referências e recomendações, mas não fecha sozinha identidade visual, telas, escopo funcional ou vitrines. O usuário pode trazer ideias e referências próprias; peça-as quando úteis.
7. **Fase 2 e seguintes: uma entrega por vez** (regra do usuário, 2026-12-15): ao concluir um bloco, apresentar resultado e perguntas numeradas com alternativas e recomendação destacada; **não iniciar o bloco seguinte sem aprovação explícita** (D-040).

## Fontes únicas
| Assunto | Arquivo |
|---|---|
| Visão, MVP, negócio | `docs/01-produto.md` |
| Requisitos e backlog funcional | `docs/02-requisitos.md` |
| Descoberta e rankings | `docs/03-descoberta.md` |
| Arquitetura, stack, dados, escalabilidade, i18n, analytics, SEO | `docs/04-arquitetura.md` |
| Esquema lógico de dados (modelos Django, estados, índices) | `docs/04a-esquema-logico.md` |
| Engenharia, CI/CD, backups, continuidade, infraestrutura e custos | `docs/08-operacao.md` |
| Telas e fluxos (UX) | `docs/05-experiencia.md` |
| Identidade visual e design system | `design/README.md` |
| Segurança, LGPD, confiança | `docs/06-seguranca.md` |
| Roadmap e entregas | `docs/07-roadmap.md` |
| Pesquisas (benchmarking, repositórios, pagamentos e fiscal, infraestrutura e custos) | `docs/pesquisa/` |

Ao mudar um assunto, edite a fonte única e referencie-a nos demais; não duplique conteúdo.

## Convenções
- Documentação em português (pt-BR). Código, identificadores e commits em inglês (a confirmar na fundação técnica).
- IDs: requisitos `RF-<módulo>-nn`, não funcionais `RNF-nn`, entregas `E-<fase>.<n>`, decisões `D-NNN`, telas `TELA-nn`, componentes `COMP-nn`.
- Fatos de pesquisa marcados [F] (verificado, com fonte), [H] (hipótese), [?] (não verificado).
