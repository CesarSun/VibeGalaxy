# 07 · Roadmap orientado a blocos de entrega

> Consolidado em 2026-12-15. Sem prazos nem horas (D-019): um bloco avança quando o anterior está **pronto e validado**. Cada bloco pode ser iniciado, pausado e retomado: estado aqui (**Status**) e em `.ia/continuidade.md`; evidências registradas no próprio bloco.
> **Definição de pronto comum a blocos de código (DoP-C):** CI verde; testes do bloco passando; sem violação de acessibilidade automatizada; textos em en/pt-BR/es; revisão independente quando sensível (`06-seguranca.md` §4); fonte única de documentação atualizada; `.ia/continuidade.md` atualizado.
> **Definição de pronto comum a blocos de design (DoP-D):** artefato versionado em `design/`; testado em 3 idiomas, desktop e mobile, tema escuro e claro, com conteúdo real; aprovado pelo dono (D-020) e registrado em `.ia/decisoes.md`.
> Status: `a fazer` · `em andamento` · `pausado` · `em validação` · `pronto` · `bloqueado`.
> Glossário: rótulos antigos ainda citados em outros documentos — **V1** = etapas comerciais 2–4 (serviços, destaques, publicidade); **V2** = etapas 6–7 (intermediação, hospedagem própria); **V3** = etapa 8 (assinaturas) + personalização. Estágios operacionais S0–S3 estão em `08-operacao.md` §1.

## Visão geral
```mermaid
flowchart LR
  F1[F1 Decisões e especificação] --> F2[F2 Experiência e identidade]
  F2 --> G{Portão de implementação}
  F1 --> G
  G --> F3[F3 Fundação técnica]
  F3 --> F4[F4 Núcleo - beta fechado]
  F4 --> F5[F5 Complementos]
  F5 --> F6[F6 Abertura pública]
  F6 --> EV[Evolução e etapas comerciais]
```
| Marco | Conteúdo |
|---|---|
| **Beta fechado** (F4) | Núcleo de D-003: contas, perfis, publicação oficial/comunitária/editorial por links, importação básica do GitHub, páginas, moderação, admin, 3 idiomas, fundação de SEO (sem indexação), busca básica, favoritos, denúncia/correção/remoção |
| **Abertura pública** (F5–F6) | Complementos: reivindicação, votos/temperatura, avaliações, comentários, alternativas, vitrines progressivas, comparador, busca refinada, controles comunitários |
| **Evolução** | Incubadora, feed, seguidores, coleções, alertas, sincronização, personalização, desafios; etapas comerciais 2–8 de D-011 |

---

## F1 · Decisões e especificação (em andamento)

### E-F1.1 · Decisões estruturais — **pronto, com pendências**
- Aprovadas até 2026-12-15: D-003, D-004, D-011, D-012, D-021…D-040 (inclui público amplo, necessidades, IA como canal, vitrines e login do beta, indicadores, laboratório visual, uma entrega por vez). **Pendentes:** D-005 (em investigação até antes da implementação; meta R$ 50–100/mês), D-007 (fórmulas — discussão individual de indicadores), nome comercial (E-F1.5; VibeGalaxy é o favorito). **Evidência:** `.ia/decisoes.md`.

### E-F1.2 · Escopo funcional — **pronto**
- `02-requisitos.md` reorganizado por núcleo/complementos/evolução (2026-12-15). Critérios de aceite finos são escritos no início de cada bloco de F4/F5.

### E-F1.3 · Orientação jurídica, fiscal e de privacidade
- **Objetivo:** responder os pontos ⚖ que bloqueiam a **abertura pública** (não a F2). **Escopo:** atuação como PF sem receita; LGPD/GDPR e representante UE/UK; responsabilidade pós-STF; páginas comunitárias de terceiros (marcas, imagens, dados pessoais, convite); termos e políticas em 3 idiomas. **Fora:** intermediação de vendas. **Decisões:** contratação de profissional (custo, aprovação). **Aceite:** respostas às perguntas de `pesquisa/pagamentos-e-fiscal.md` e `pesquisa/integracoes-e-termos.md`. **Pronto:** pendências jurídicas da abertura classificadas (resolvidas/aceitas). **Status:** a fazer (pode correr em paralelo à F2/F3).

### E-F1.4 · Esquema lógico e contratos
- **Objetivo:** modelo de dados do núcleo e complementos em Django (apps, modelos, estados, índices, proveniência, reivindicação, atributos, traduções, eventos). **Dependências:** E-F1.2. **Riscos:** retrabalho de migração. **Aceite:** cada RF de N/C mapeado a modelos/serviços; revisão independente sem achado crítico. **Pronto:** esquema aprovado em `docs/04a-esquema-logico.md`. **Status:** **pronto** (2026-12-19, D-065; revisão independente incorporada).

### E-F1.5 · Nome comercial
- **Objetivo:** escolher o nome antes do logo e da identidade final. **Escopo:** shortlist de `pesquisa/nomes.md`; teste com falantes de en/pt/es; busca manual/profissional de marca; checagem de domínios no dia. **Fora:** registro/compra (só com aprovação). **Aceite:** nome escolhido ou VibeGalaxy mantido conscientemente. **Status:** a fazer (não bloqueia wireframes; bloqueia logo).

## F2 · Experiência e identidade (em conjunto; sem implementação)
**Uma entrega por vez (D-040):** cada bloco termina com apresentação ao dono e só o próximo começa com aprovação explícita. D-005, D-007 e E-F1.4 bloqueiam só o portão; o nome comercial afeta só o logo.


| ID | Objetivo | Escopo | Fora | Dep. | Aceite verificável | Status |
|---|---|---|---|---|---|---|
| E-F2.1 | **Referências e exploração conceitual** | Aprofundar referências (norte único Netflix + Apple; Pelando, BoaDica e outras só para componentes pontuais — D-032; VibeCoder Market a superar); apresentação dos quatro formatos (D-041); padrões concretos de composição, hierarquia, navegação, interação, cor, tipografia, espaçamento; aproveitar/adaptar/evitar; benchmarking de público geral; perguntas de escolha visual | Wireframes, protótipos, laboratório | E-F1.2 | Dono responde as perguntas visuais e aprova o painel de referências e a lista "evitar" | **em validação** — `design/referencias/` |
| E-F2.2 | **Arquitetura da informação** | Mapa de navegação, inventário de conteúdo por tela (TELA-01…36), regras de vitrines na home, estados; peso de cada formato na home; perfil-portfólio; foco nos públicos-âncora (D-042) | Aparência | E-F2.1 | Dono aprova mapa e inventário | a fazer |
| E-F2.3 | **Wireframes** | Baixa fidelidade, desktop e mobile: Home, Busca, Projeto (oficial e comunitário), Criador, Alternativas, Publicar/Importar, Reivindicar, Fila de moderação | Cores, tipografia final | E-F2.2 | Organização espacial aprovada por tela | a fazer |
| E-F2.4 | **Laboratório visual + exploração** (D-039) | Laboratório local interativo para experimentar e aprovar **individualmente** paletas, tipografias, fundos, ambientações, espaçamentos, cards, botões, controles, navegação, vitrines, carrosséis, indicadores comunitários, animações, microinterações, estados, temas e responsividade; cada aprovação vira item da biblioteca visual | Telas completas; código de produção | E-F2.3 | Cada elemento aprovado registrado com versão; biblioteca visual inicial | a fazer |
| E-F2.5 | **Design system especificado** | Tokens (escuro e claro), tipografia, grid, componentes COMP-nn com estados, capas geradas, movimento | Código de produção | E-F2.4 | Contraste verificado nos 2 temas; revisão visual independente | **pronto** (2026-12-18, D-055): tokens 0.1.1, catálogo e guia; contraste verificado; revisão visual do dono |
| E-F2.6 | **Protótipo navegável** | Fluxos descobrir/acessar, publicar/importar, reivindicar, alternativas/comparar; 3 idiomas; desktop/mobile | Backend real | E-F2.5 | Fluxos completos sem becos sem saída | **substituído (D-056):** a V3 e o guia valem como protótipo das telas do beta; en/es verificados na F3.2 |
| E-F2.7 | **Validação** | Teste com 5 pessoas (consumidores, criadores; idiomas diferentes); pseudolocalização; orçamento de desempenho visual; acessibilidade | — | E-F2.6 | ≥ 4/5 concluem as tarefas; sem quebra de layout; destaque dentro de RNF-01 | **adiado para o beta fechado (D-056)** |
| E-F2.8 | **Compatibilização e portão** | Cruzar produto × UX × arquitetura × segurança × custos × jurídico conhecido | — | E-F1.4 | Nenhuma interferência crítica aberta; **autorização explícita do dono** para implementar | **checagem feita (2026-12-19)**: nenhuma interferência crítica para a F3; 8 inconsistências corrigidas nos docs; condições por etapa: D-007 antes do E-F4.5/E-F4.8, D-005 antes do E-F4.6, termos e privacidade mínimos e regra de acesso do beta antes do E-F4.7. **autorizado (D-067)** |

Riscos (F2): escolha por gosto sem conteúdo real; protótipo mais bonito que o implementável → protótipos em HTML/CSS próximos do stack (htmx/Alpine). Reversão: artefatos versionados; volta à versão anterior sem efeito em código. Evidências: arquivos em `design/` + registro de aprovação.

## F3 · Fundação técnica (após o portão)
| ID | Objetivo | Escopo | Aceite | Testes | Reversão |
|---|---|---|---|---|---|
| E-F3.1 | Repositório e salvaguardas | Git, projeto Django modular, Ruff, tipagem, import-linter, pytest, CI, varredura de segredos, política de dependências; remoto só com aprovação | CI verde em projeto vazio; violação de fronteira detectada em teste | Unidade | Trivial |

> **E-F3.1 pronto localmente (2026-12-19, D-067):** Git local, `.venv`, Django 6.1.4, 13 apps, `identity.User` próprio, 13 contratos de fronteira, varredura de segredos, `scripts/check.py` verde (9 testes). CI escrito em `.github/workflows/ci.yml`, roda só quando houver repositório remoto aprovado.
> **E-F3.2 pronto localmente (2026-12-19, D-069):** PostgreSQL do projeto (porta 5433) no lugar do Docker Compose; `/en/`, `/pt-br/`, `/es/` com `hreflang` recíproco e `x-default`; pseudo-idioma `/en-xa/` (só fora de produção); `scripts/i18n.py check` no `check.py` falha com tradução faltante, desatualizada ou com marcador quebrado; regra de cache provada por testes (público sem `Set-Cookie` nem `Vary: Cookie`, inclusive logado) e protegida por `PublicCacheGuardMiddleware`; logs JSON com `request_id`, sem dados pessoais. 43 testes.

| E-F3.2 | Ambiente, i18n e prova técnica | Docker Compose (Postgres), configuração validada, `i18n_patterns` en/pt-br/es, pseudolocalização, logs estruturados, **prova da regra de cache de HTML** (sem sessão/CSRF para anônimos) | Página "hello" nos 3 idiomas com `hreflang`; CI falha com tradução faltante | Integração | Trivial |
> **E-F3.3 pronto localmente, exceto MFA (2026-12-19, D-070):** allauth com senha e código por e-mail (uso único, 10 min), verificação de e-mail obrigatória, anti-enumeração; cadastro só com convite (`BetaInvite`, e-mail do convite, interruptor `VG_SIGNUP_INVITE_ONLY`); `User.level` e papéis `curator`/`moderator`/`admin`; exportação (JSON) e exclusão com anonimização, ambas pedindo a senha de novo; sessões listáveis e encerráveis; `AuditLog` só de inserção (gatilho no PostgreSQL) com papéis, acesso, convites, exportação e exclusão; login do admin pelo allauth. Ajustes (D-071 a D-073): super administrador pode alterar a auditoria (com rastro) e se autoexcluir (exceto o último); e-mail de código claro e com aviso contra golpe; recuperação de senha testada. MFA fora do beta, volta antes da abertura pública (D-072). 83 testes.

| E-F3.3 | Identidade e acesso | allauth (link mágico, OAuth, passkey/senha), MFA staff, papéis, níveis, exportação/exclusão, auditoria | RF-ID-01…06, RF-MOD-06 | Unidade, integração, E2E; revisão de segurança | Feature flag |
> **E-F3.5 pronto localmente (2026-12-19, D-078), sem nada pago:** fila Procrastinate no PostgreSQL (`apps/core/jobs.enqueue`; worker `manage.py procrastinate worker`; local roda na hora após o commit), limpezas periódicas (e-mails enviados > 90 dias, contatos de denúncias > 90 dias após encerrar); e-mail por `EmailOutbox` (só IDs; texto montado no envio, no idioma da pessoa; até 5 tentativas), teste `manage.py vg_test_email` nos 3 idiomas, **convites enviados por e-mail** na administração; interruptores (`FeatureFlag` + `apps/core/flags.py`, página "Interruptores" para administradores, com confirmação e registro; `signup_invite_only` virou interruptor); motor genérico de moderação (`ModerationCase`/`Report`: agrupa denúncias, prioridade, prazo, decisão aplicada pelo app dono via *handler*, recurso único, caixa de entrada). Arquivos em disco local. **Pendente com a hospedagem (D-005):** provedor de e-mail e armazenamento em nuvem. 152 testes.

| E-F3.5 | Serviços de base | Worker com fila em Postgres (Procrastinate), envio de e-mail, armazenamento S3-compatível, feature flags, motor genérico de moderação (casos com alvo tipo+id) | Job de teste executa; e-mail de teste nos 3 idiomas; flag liga/desliga rota; caso de moderação genérico criado e decidido | Integração | Flags |
> **E-F3.6 pronto localmente (2026-12-19, D-075), parte sem catálogo:** área em `/<idioma>/manage/` com visual simples: visão geral, convites (link por idioma, cancelar), contas (busca, ficha, nível com motivo, suspender/reativar, encerrar sessões, excluir), equipe e papéis (super administrador máx. 2, nunca zero), registro de ações (filtros; apagar só super administrador, com rastro). Capacidades por papel em `apps/identity/roles.py`; menu em `apps/core/backoffice.py` (seções futuras tracejadas). Ações rápidas no conteúdo, janela de remoção e página de aviso entram com o catálogo (F4). 107 testes.

| E-F3.6 | Área de administração (D-074) | Aba só para contas com papel: convites, contas e papéis; depois cresce com cada funcionalidade; ações rápidas no conteúdo | Telas em blocos aprovadas antes do código; testes de permissão; toda ação registrada na auditoria | Unidade, integração, permissões | Flag |
> **E-F3.4 parte 1 pronta localmente (2026-12-19, D-076):** tokens → `assets/css/tokens.css` (`scripts/build_tokens.py`), Tailwind avulso → `apps/core/static/core/app.css`, componentes base COMP-01…12, cabeçalho (COMP-20) e barra inferior (COMP-21) como classes `vg-*`, temas claro/escuro (segue o aparelho; botão alterna), cor por aba, acabamento Renderizado 20%, Inter local, ícones Lucide, vitrine em `/<idioma>/design/`. Páginas de conta (allauth) e área de administração passaram para o visual novo. Teste axe sem violações (WCAG 2.2 AA) em 12 telas, claro/escuro/celular. Parte 2 pronta localmente (D-077): componentes de domínio COMP-22 a COMP-32 como tags de template (`{% product_card %}`, `{% collection_card %}`, `{% creator_card %}`, `{% trust_sheet %}`, `{% item_stats %}` etc.) que recebem dados simples, sem depender dos modelos do catálogo; capa gerada em Python (`apps/core/covers.py`, mesmo algoritmo da referência aprovada); linha de vitrine com rolagem nativa. 121 testes.

| E-F3.4 | Design system em código | Tokens, componentes base, temas, estados, capas geradas | Conferência contra COMP-nn; axe sem violações | Visual + a11y | Versão anterior dos componentes |

## F4 · Núcleo — beta fechado
| ID | Objetivo | Escopo (RF) | Aceite verificável | Status |
|---|---|---|---|---|
| E-F4.1 | Criadores e classificação | RF-ID-03, RF-CLS-01…03 | Perfis públicos; filtro Independentes funcionando | pronto localmente (D-079): perfil por conta, boas-vindas com "Fazer depois", editar com prévia, `/@endereço` com redirecionamento do antigo, classificação em cartões, correção pela moderação + contestação, aba Criadores com filtros; foto do perfil com metadados apagados (Pillow, D-080); equipes e domínio com a E-F4.2; login com Google em entrega separada |
| E-F4.2 | Publicação e proveniência (depende do motor de moderação de E-F3.5) | RF-PUB-01…05, RF-PUB-06 (detecção), RF-CAT-01…04 | Três modalidades; **Oficial só com prova de vínculo**; faixa de página comunitária com Sou o criador/Corrigir/Remover; criador sem conta representado; testes de isolamento e SSRF (checagens de URL) | em três partes (D-081). **1ª parte pronta localmente**: publicar por link, prova de vínculo, envio, fila simples, página da criação e "Suas criações". **2ª parte pronta localmente**: corrigir ou pedir remoção com ou sem conta, resposta por endereço próprio e e-mail, contestação única, correção pela equipe, página retirada. **Categorias prontas localmente** (D-082): pergunta no rascunho, gênero para jogos, "Outro" e lista editável na administração. **3ª parte pronta localmente** (D-083): equipes com convite e aceite, papéis, publicar como equipe, encerrar ou sair, e selo de site verificado junto dos links. Ainda não feitos: etiquetas (D-082), galeria, valor do preço, editar página publicada, Sou o criador (E-F5.1). Esboço: `design/referencias/E-F4.2-publicar-blocos.html` |
| E-F4.3 | Importação assistida GitHub | RF-IMP-01…03 | Rascunho a partir de URL; nenhuma chamada externa ao renderizar (teste); cache com ETag; falha da API degrada sem erro | pronta localmente (D-085), aguardando avaliação do dono; atualização automática só roda quando hospedado |
| E-F4.4 | Moderação e admin | RF-MOD-01…03, 05…07, RF-COM-06 (projetos) | Fila com prioridade e teto; quarentena automática; motivos em 3 idiomas | pronta localmente (D-087), aguardando avaliação: teto de 200 com espera por ordem de chegada, quarentena por aviso de link perigoso (conta confiável ou 3 pessoas em 24 h), palavras e sites bloqueados como aviso, números na visão geral; buscas sem resultado entram com a E-F4.5 |
| E-F4.5 | Páginas públicas, SEO e busca básica | RF-BUS-01…03 (núcleo), RF-VIT-01 (núcleo, conforme decisão pendente), RF-EVT-01 (núcleo, beacon e `/go/`), RF-COM-01; padrão de cache de `04-arquitetura.md` §6.4 | `noindex` no beta; 30 consultas de referência por idioma; vitrines do núcleo respeitam limiares | em duas partes (D-088). **Parte 1 pronta localmente**: Explorar com filtros, busca tolerante a acento e erro na mesma tela (Criações · Pessoas), resposta guiada por categorias, ordem, destaque escolhido pela equipe, idioma no cabeçalho. **Parte 2 pronta localmente**: Descobertas da semana e Lançamentos no Explorar, Semelhantes ou Mais na categoria na página, contagem de visitas, cliques e buscas sem IP, Buscas sem resultado para a equipe, mapa do site desligado no beta |
| E-F4.6 | Prontidão do beta | Produção inicial (D-005 aprovada), backups + cópia independente, restauração testada, runbooks R0–R7, alertas de custo; **Turnstile** nos formulários sem conta (criar conta, entrar, esqueci a senha, pedir convite, Opinião sem conta, pedidos públicos), adiado para cá pelo dono em 2026-12-24 por não proteger nada enquanto o site só roda localmente; com ele, atualizar a Privacidade (Cloudflare) e cadastrar o endereço público no App do GitHub (Redirect URI) | Restauração medida (RTO real); alerta de custo disparado em teste | a fazer |
| E-F4.8 | Coleções, recomendações e perfil | RF-COL-01/02, RF-COM-09, RF-ID-02 (perfil público, D-057), RF-ID-07; "em alta" de recomendações (D-060, regra de D-007) | Só admin/curador cria coleção (D-059); recomendação de conta nova entra pendente; favoritos e seguidos privados | pronta localmente (D-089), aguardando avaliação: aba Coleções (Revista) com destaque e "Em alta", página da coleção (Playlist), edição pela equipe na própria página, Salvar (coração) e Recomendo com moderação de conta nova, "Seu espaço" em Minha conta, obra em destaque e aba Recomendações no perfil |
| E-F4.7 | Beta fechado | **Termos e privacidade mínimos publicados (pessoa física, `01-produto.md` §Responsabilidade)**, convites, curadoria inicial (catálogo semente), coleta de feedback e métricas | Critérios de saída do beta definidos com o dono (D-091) | **pronta localmente nas duas partes (D-091)**: páginas legais, rodapé e faixa de beta, aceite no cadastro, botão Opinião; pedir convite com fila na Administração, Beta em números com critérios de saída e Catálogo inicial |

Reversão (F4): feature flags por funcionalidade; rollback de build; migrações expand/contract.

## F5 · Complementos — antes da abertura pública
| ID | Objetivo | Escopo (RF) | Aceite verificável | Status |
|---|---|---|---|---|
| E-F5.1 | **Reivindicação** (obrigatória) | RF-CLM-01…03 (unificação de duplicados fica para depois de E-F5.3, quando votos, avaliações e comentários existirem) | Tentativas de reivindicar projeto alheio falham em teste; contestação e histórico funcionando; revisão de segurança | a fazer |
| E-F5.2 | Votos e temperatura | RF-COM-02 | Pesos por nível testados; temperatura só ativa acima do limiar | a fazer |
| E-F5.3 | Avaliações, comentários e reputação | RF-COM-03…07, RF-MOD-04, RF-PUB-06 (unificação) | Respostas 1 nível; resposta oficial; interruptores; pré-moderação de contas Nova; ocultação ponderada; unificação preserva votos/avaliações/comentários | a fazer |
| E-F5.4 | Alternativas e produtos de referência | RF-CAT-05/06 | Páginas "Alternativas a X" com mínimo de itens; aviso não oficial; sem logos de terceiros | a fazer |
| E-F5.5 | Vitrines progressivas, transparência e métricas do criador | RF-VIT-01/02 (C), RF-EVT-02, RF-EVT-03 | Cada vitrine com teste de limiar; página "Como funcionam os rankings" | a fazer |
| E-F5.6 | Busca refinada e comparador | RF-BUS-02/04, RF-CAT-03 (refino) | Comparação de até 4; filtros com desconhecido/não aplicável | a fazer |

## F6 · Abertura pública
| ID | Objetivo | Escopo | Aceite | Status |
|---|---|---|---|---|
| E-F6.1 | Políticas e conformidade | Termos, privacidade, publicação, comunidade, direitos autorais — en (referência) + pt-BR + es; `security.txt` | Revisão profissional ⚖ (E-F1.3) concluída | a fazer |
| E-F6.2 | Prontidão pública | Revisão de segurança completa, WCAG AA, desempenho, capacidade de moderação (teto de fila), indexação ligada | Checklist sem item crítico aberto | a fazer |
| E-F6.3 | Abertura | Lançamento **somente com autorização** | Critérios de saída do beta atingidos | a fazer |

## Evolução e etapas comerciais (registradas; avaliar valor, demanda, viabilidade e custo antes de iniciar)
| ID | Item | Pré-requisitos principais |
|---|---|---|
| E-EV.1 | Incubadora ("Tenho uma ideia" / "Preciso de uma solução") | Moderação de dados pessoais nos pedidos; demanda observada |
| E-EV.2 | Feed de descobertas | Volume de mídia/demos; YouTube com fachada clique-para-carregar |
| E-EV.3 | Seguir criadores e alertas (coleções e seguir coleção já estão no núcleo: RF-COL-01/02, D-046…D-060) | E-mail com preferências e consentimento |
| E-EV.4 | Sincronização automática de versões (GitHub App) | Páginas reivindicadas |
| E-EV.5 | Diário de desenvolvimento / How I built it; pré-lançamentos | — |
| E-EV.6 | Desafios | Patrocinadores ou parceiros |
| E-EV.7 | Personalização e curadoria assistida por IA (agente só sugere) | Base ≥ 5 mil usuários ativos (personalização) |
| E-EV.8 | IA como canal — catálogo estruturado, dados verificáveis, comparações atualizadas (fundação já no núcleo: dados estruturados e robots/sitemaps) | `pesquisa/ia-como-canal.md` |
| E-EV.9 | Busca em linguagem natural e assistente interno de descoberta | Gatilhos de custo/volume; proteção contra abuso |
| E-EV.10 | API pública com controle de uso e servidor MCP somente leitura | Licença dos dados; chaves, cotas, termos |
| E-EV.11 | Ponte para micro-projetos/adaptações sob encomenda a partir do perfil-portfólio (D-043) | Demanda comprovada; regras de contratação e responsabilidade ⚖; relação com D-011 |
| E-CM.2 | Serviços aos criadores | CNPJ recomendado antes de conta de pagamento (D-016) |
| E-CM.3 | Destaques pagos | Audiência suficiente; moderação prévia; nunca em páginas não reivindicadas |
| E-CM.4 | Publicidade identificada | Audiência; termos do anunciante ⚖ |
| E-CM.5 | Afiliados | Validação individual por programa |
| E-CM.6 | Intermediação e comissões | CNPJ; parecer LC 214/CDC; provedor (D-006) |
| E-CM.7 | Hospedagem e distribuição próprias | Preservação com 2 cópias, varredura, política de inatividade (D-029) |
| E-CM.8 | Assinaturas | Última prioridade |

## Decisões por momento
| Momento | Pendentes |
|---|---|
| **Para encerrar a F1** | D-007 fórmulas de ranking (discussão individual) · D-005 (decisão definitiva antes da implementação) |
| **Durante a F2** | Nome comercial (E-F1.5) · direção visual final e design system · protótipo aprovado |
| **Antes do portão** | Esquema lógico (E-F1.4) |
| **Antes do beta** | Contratação da produção inicial (custos aprovados) |
| **Antes da abertura pública** | Políticas e pareceres ⚖ · critérios de saída do beta · capacidade de moderação |
| **Conforme crescimento** | Etapas comerciais 2–8 · busca dedicada, réplicas, particionamento · novos idiomas e categorias |
