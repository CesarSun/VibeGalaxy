# VibeGalaxy

Plataforma internacional de **descoberta, divulgação e comercialização de projetos digitais independentes, impulsionada pela comunidade** (D-021). Nome provisório.

> **Etapa atual: F2 — bloco E-F2.1 (referências) em validação com o dono.** Ainda não há código de produto. Nada está aprovado além do que consta como `aprovada` em `.ia/decisoes.md`. Nome provisório.

## Documentos

| # | Documento | Conteúdo |
|---|---|---|
| 1 | [docs/01-produto.md](docs/01-produto.md) | Visão, públicos, posicionamento, tipos de produto, modalidades comerciais, **MVP**, modelo de negócio, aquisição |
| 2 | [docs/02-requisitos.md](docs/02-requisitos.md) | Requisitos funcionais (consumidor, criador, admin) classificados + não funcionais |
| 3 | [docs/03-descoberta.md](docs/03-descoberta.md) | Vitrines, rankings, recomendações, antimanipulação, auditoria |
| 4 | [docs/04-arquitetura.md](docs/04-arquitetura.md) | Stack comparada, diagramas, modelo conceitual de dados, testes, CI/CD, hospedagem e custos |
| 5 | [docs/05-experiencia.md](docs/05-experiencia.md) | Mapa de telas, fluxos de navegação, plano de prototipagem |
| 6 | [design/README.md](design/README.md) | Três direções visuais, design system, tokens, componentes |
| 7 | [docs/06-seguranca.md](docs/06-seguranca.md) | Segurança, LGPD, confiança, responsabilidades, pontos jurídicos ⚖ |
| 7b | [docs/08-operacao.md](docs/08-operacao.md) | Engenharia, ambientes, CI/CD, backups, continuidade, controle de gastos, infraestrutura A/B/C |
| 8 | [docs/07-roadmap.md](docs/07-roadmap.md) | Fases, entregas, backlog priorizado, MVP × V1 × V2 × V3 × futuro |
| — | [docs/pesquisa/benchmarking.md](docs/pesquisa/benchmarking.md) | 19 plataformas: incorporar / adaptar / evitar, com fontes |
| — | [docs/pesquisa/repositorios.md](docs/pesquisa/repositorios.md) | Open Launch, Mercur, outras bases OSS e estratégias A–D |
| — | [docs/pesquisa/pagamentos-e-fiscal.md](docs/pesquisa/pagamentos-e-fiscal.md) | Modelos comerciais, provedores, PF/CNPJ, fiscal e jurídico ⚖ |
| — | [docs/pesquisa/infraestrutura-e-custos.md](docs/pesquisa/infraestrutura-e-custos.md) | Provedores, armadilhas, propostas A/B/C, custos por escala (USD/BRL) |
| — | [docs/pesquisa/integracoes-e-termos.md](docs/pesquisa/integracoes-e-termos.md) | GitHub, GitLab, Codeberg, Hugging Face, YouTube, lojas: o que copiar, o que só linkar, limites |
| — | [docs/pesquisa/nomes.md](docs/pesquisa/nomes.md) | Investigação preliminar de nomes e shortlist |
| — | [docs/pesquisa/ia-como-canal.md](docs/pesquisa/ia-como-canal.md) | Buscadores e assistentes de IA, dados estruturados, API pública, MCP |
| — | [design/referencias/E-F2.1-referencias.md](design/referencias/E-F2.1-referencias.md) · [painel](design/referencias/E-F2.1-painel.html) | Referências visuais com valores extraídos (E-F2.1) |

## Registros de continuidade (IA e humanos)
- [AGENTS.md](AGENTS.md) — regras do projeto para agentes de IA e mapa de fontes únicas.
- `.ia/decisoes.md` — decisões (aprovadas, sugeridas, rejeitadas).
- `.ia/continuidade.md` — estado atual e próximos passos.
- `.ia/investigacoes/` — investigações registradas (não repetir).
- `.ia/pacotes.json` — pacotes de skills selecionados.

## Estrutura
```
VibeGalaxy/
├── README.md · AGENTS.md · .gitignore
├── docs/            produto, requisitos, descoberta, arquitetura, experiência, segurança, roadmap
│   └── pesquisa/    benchmarking, repositórios, pagamentos e infraestrutura
├── design/          identidade visual e design system (artefatos aprovados entrarão aqui)
├── .ia/             decisões, continuidade, investigações, problemas
└── Triagem/         repositórios de referência de terceiros — somente leitura, fora do git
```
O código da aplicação fica em `apps/` (13 módulos), `config/` (configuração), `tests/` e `scripts/`; o portão de implementação foi autorizado em 2026-12-19 (D-067).

## Painel do dono
Dois cliques em `Painel.bat`: abrir e fechar o site, atualizar o banco, conferir tudo, salvar versão, juntar na principal, enviar para o GitHub (sempre pergunta antes), ver o esboço mais recente e trocar a senha da conta local. Código em `scripts/painel.py`, só com a biblioteca padrão.

## Desenvolvimento local (F3.1)
Requisitos: Python 3.12. Tudo fica no ambiente virtual `.venv` da pasta do projeto.

```powershell
python -m venv .venv
$env:PIP_ONLY_BINARY=":all:"              # só pacotes prontos, sem scripts de instalação
.venv\Scripts\pip install --require-hashes -r requirements\dev.txt
.venv\Scripts\python scripts\check.py     # formatação, lint, tipos, fronteiras, segredos, migrações, testes
```

Dependências: edite `requirements/*.in` (cada nova exige aprovação, `docs/08-operacao.md` §2) e regenere com `pip-compile --generate-hashes`.

Banco: PostgreSQL só do projeto, na porta 5433 (`.venv\Scripts\python scripts\db\localpg.py init|start|stop|status`); senhas geradas no `.env`.

Traduções (Babel, sem GNU gettext): marque textos com `{% translate %}`/`gettext`, depois

```powershell
.venv\Scripts\python scripts\i18n.py extract   # atualiza locale/pt_BR e locale/es (.po)
.venv\Scripts\python scripts\i18n.py compile   # gera os .mo (fora do Git) e o pseudo-idioma /en-xa/
```

`check.py` falha se faltar tradução.

Front-end (D-076, sem Node.js): ferramentas fixadas e conferidas por hash em `.tools/` (fora do Git).

```powershell
.venv\Scripts\python scripts\tools.py fetch          # Tailwind, ícones Lucide e axe
$env:PLAYWRIGHT_BROWSERS_PATH=".tools\browsers"
.venv\Scripts\python -m playwright install chromium-headless-shell   # navegador do teste de acessibilidade
.venv\Scripts\python scripts\build_tokens.py         # tokens.json -> assets/css/tokens.css
.venv\Scripts\python scripts\tools.py css            # gera apps/core/static/core/app.css
.venv\Scripts\python scripts\tools.py icons          # gera o sprite de ícones
```

Tarefas em segundo plano (Procrastinate, D-078): no computador elas rodam na hora (`VG_TASKS_EAGER=1`), então os e-mails continuam aparecendo no terminal do servidor. Para testar a fila de verdade:

```powershell
$env:VG_TASKS_EAGER="0"
.venv\Scripts\python manage.py vg_ping                       # enfileira uma tarefa de teste
.venv\Scripts\python manage.py procrastinate worker          # processa a fila (Ctrl+C para parar)
.venv\Scripts\python manage.py vg_test_email voce@exemplo.com --language es   # e-mail de teste
```

Depois de mudar templates ou CSS, rode `tools.py css`. Sem o navegador, o teste de acessibilidade é pulado. Vitrine dos componentes: http://127.0.0.1:8000/pt-br/design/.

Contas (allauth): no computador local os e-mails (códigos de login e de verificação) aparecem no terminal do servidor. Durante o beta o cadastro exige convite: crie um em **Admin → Beta invites** e envie o link mostrado (`/en/accounts/signup/?invite=...`) à pessoa; ela precisa usar o mesmo e-mail do convite. Páginas: http://127.0.0.1:8000/ (redireciona para o idioma), `/en-xa/` para testar textos longos.
