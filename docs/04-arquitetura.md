# 04 · Arquitetura de software

> Estado: **stack aprovada (D-004, 2026-12-15)**; provedores em investigação (D-005); demais itens propostos. Nenhum banco foi acessado.
> Restrição de projeto: **uma pessoa mantém, com IA**. Logo: um repositório, poucos processos, um banco, poucos fornecedores, tudo substituível.
> Operação, CI/CD, backups e controle de gastos: `docs/08-operacao.md`. Segurança: `docs/06-seguranca.md`. Provedores e preços: `docs/pesquisa/infraestrutura-e-custos.md`.

## 1. Estilo arquitetural
**Monólito modular**: uma base de código, um banco Postgres, **dois processos** a partir da mesma imagem — `web` (páginas e API) e `worker` (jobs: agregações, e-mails, checagens de links; na V2, varredura de arquivos em worker isolado). Módulos de domínio com fronteiras explícitas verificadas por ferramenta.

Por quê: deploy único, transações locais, refatoração simples com IA, custo mínimo. Fronteiras de módulo permitem extrair serviços **se** um indicador de §6.3 justificar. Sem microsserviços, sem Redis, sem fila externa no início.

### 1.1 Princípio construir, integrar ou contratar (aprovado — D-022)
Antes de qualquer solução própria, registrar no PR ou na decisão: ferramentas consolidadas existentes; integração com infraestrutura existente; custo de desenvolvimento e manutenção; licença e termos comerciais; segurança; disponibilidade; privacidade; dependência de fornecedor; portabilidade; continuidade. Desenvolvimento próprio concentrado no diferencial (descoberta, curadoria, comunidade, comparação, confiança, comercialização). Distribuição preferencialmente por infraestrutura externa, **transparente quanto à origem**. Integrações: GitHub/Releases, GitLab, Codeberg, Hugging Face, Google Play, App Store, Steam, itch.io, YouTube, sites oficiais — possibilidades avaliadas uma a uma (`pesquisa/integracoes-e-termos.md`), sempre por adaptador (§3.4).

## 2. Escolha da stack

### 2.1 O que realmente limita o produto
Até ~1M usuários ativos/mês o tráfego é majoritariamente de **páginas públicas anônimas cacheáveis** (§6). A velocidade da **linguagem** não é fator decisivo; os limites reais são **arquitetura** (cache de HTML, índices, consultas) e **banco** (Postgres, particionamento de eventos, réplicas). O que diferencia as opções é: o que o framework entrega pronto, estabilidade, histórico de segurança, qualidade do código que a IA gera nele e custo operacional para uma pessoa.

### 2.2 Triagem
| Opção | Resultado | Motivo |
|---|---|---|
| Next.js full stack (TS) | Finalista | Melhor ecossistema de UI/SEO, TypeScript ponta a ponta. **Contra:** superfície RSC/Server Actions com vulnerabilidades críticas recorrentes (CVE-2025-29927 bypass de middleware; CVE-2025-55182 "React2Shell", RCE CVSS 10, dez/2025; avisos adicionais em 2026 [?: confirmar IDs no GitHub Security Advisories]); cache com mudanças a cada versão; sem jobs, admin ou auth oficiais |
| Next.js + backend Node separado (Fastify/NestJS) | Descartada agora | Dois deploys, autenticação entre serviços, validação e i18n duplicados; só se paga com API pública relevante ou equipe separada |
| Next.js + Go | Descartada | Duas linguagens; Go oferece pouco pronto para CRUD/admin/i18n; ganho de CPU irrelevante nesta carga (limite de ecossistema, não da linguagem) |
| Next.js + Python (Django/FastAPI) | Descartada como divisão | Soma desvantagens de dois ecossistemas; **Django sozinho é finalista** |
| ASP.NET Core | Viável, não finalista | Excelente desempenho e LTS; mais cerimônia por funcionalidade e menos bibliotecas abertas de marketplace |
| **Ruby on Rails 8** | Finalista | Jobs, cache e websockets sobre Postgres (Solid Queue/Cache/Cable), deploy (Kamal), gerador de autenticação, Active Storage com URLs assinadas; convenções fortes |
| **Django** | Finalista | Melhor histórico de segurança, LTS longo, **admin pronto** (moderação/backoffice), i18n e sitemaps nativos, CSP nativa (6.0), Python (ecossistema de IA para busca semântica futura) |
| Laravel | Viável (equivalente ao Rails) | Só se houver fluência em PHP; parte do ecossistema empurra para serviços pagos |
| SvelteKit, TanStack Start, React Router 7, Astro, Phoenix | Descartadas | Mesmo problema do Next (backend a montar) com ecossistema menor, mudança de direção (Remix), foco em conteúdo (Astro) ou ecossistema/IA menores (Phoenix) |

### 2.3 Matriz de decisão
Duas avaliações independentes, para evitar consenso automático: **(I)** de um agente arquiteto sem acesso aos documentos do projeto; **(P)** desta revisão, que acrescenta dois critérios específicos do projeto. Notas 1–5; pesos somam 100.

| Critério | Peso (P) | Justificativa do peso | Next | Rails 8 | Django |
|---|---|---|---|---|---|
| Adequação a dev solo — "baterias inclusas" (auth, jobs, admin, i18n, uploads) | 15 | Restrição nº 1 | 2 | 5 | 4 |
| Segurança: padrões e histórico | 12 | Haverá dinheiro e arquivos de terceiros | 3 | 4 | 5 |
| **Correção do código gerado por IA** (tipagem, convenções, volume de exemplos) | 12 | Desenvolvimento intensivo com IA | 5 | 3 | 4 |
| SEO e i18n | 10 | Requisito central (3 idiomas) | 5 | 5 | 5 |
| Estabilidade de API / evitar retrabalho | 10 | Manutenção longa por uma pessoa | 2 | 4 | 5 |
| **Riqueza de interface e design system** | 10 | Produto deve ser visualmente bem elaborado | 5 | 3 | 3 |
| Custo, portabilidade e lock-in | 8 | Orçamento baixo; migração entre provedores | 4 | 5 | 5 |
| Evolução: API pública, workers, IA/semântica | 9 | Roadmap V2–V3 | 3 | 4 | 5 |
| Desempenho e escala até 1M MAU | 6 | Carga modesta e cacheável | 4 | 3 | 3 |
| Testabilidade | 4 | — | 3 | 5 | 4 |
| Disponibilidade de profissionais | 4 | Manutenção futura | 5 | 2 | 4 |
| **Total (P)** | 100 | | **3,61** | **4,01** | **4,33** |
| **Total (I)** — pesos próprios do agente, sem os dois critérios em negrito | | | 3,95 | **4,52** | 4,44 |

Leitura: as duas avaliações concordam que **um framework completo (Rails ou Django) supera o Next.js** para este caso; divergem no primeiro lugar. A diferença vem da tipagem/volume de exemplos (favorece Python e TypeScript sobre Ruby) e do ecossistema de IA (Python). **O desempate decisivo é a fluência e preferência do mantenedor**, ainda não informada.

### 2.4 Decisão (aprovada — D-004)
**Django 6.x (versão estável atual; migrar para a 6.2 LTS prevista para abr/2027 [H]) + Postgres, monólito modular, com interface renderizada no servidor (templates + htmx/Alpine.js + Tailwind CSS) e "ilhas" de JavaScript apenas onde a interação exigir.**
Fundamento do desempate: fluência do mantenedor em Python. **React só em componentes isolados com necessidade comprovada** (ex.: comparador avançado, feed com vídeo), empacotados com Vite (django-vite) — não introduzir antecipadamente. Separação dentro de cada app: regras de domínio (serviços), apresentação (views/templates/componentes), integrações (adaptadores), infraestrutura (persistência, armazenamento). APIs futuras (apps móveis, API pública, front independente) expostas a partir dos mesmos serviços, sem reescrever o domínio.

Componentes previstos (Django; equivalentes Rails entre parênteses):
| Necessidade | Escolha | Observação |
|---|---|---|
| Autenticação, OAuth, MFA (TOTP/passkeys) | django-allauth (Rails: gerador nativo + OmniAuth + gem de MFA) | Biblioteca madura, não caseira |
| Admin/moderação | Django admin restrito a staff com MFA + telas próprias de moderação | Economiza um bloco inteiro de trabalho |
| Jobs | Procrastinate (fila em Postgres, produção) — o framework de Tasks do Django 6 não traz backend de produção [F/auditoria] (Rails: Solid Queue) | Sem Redis |
| i18n | `i18n_patterns`, gettext/ICU, tradução de conteúdo em modelo próprio | §7 |
| Busca | `django.contrib.postgres` (FTS por idioma + trigramas) | §6.3 gatilho para serviço dedicado |
| Armazenamento | django-storages (API S3) | Portável entre provedores |
| Front | Templates + partials, htmx, Alpine.js, Tailwind, componentes próprios | Design system em tokens CSS (`design/`) |
| Tipagem/qualidade | Type hints + django-stubs + verificador (mypy/pyright), Ruff | Reduz erros de código gerado por IA |
| Testes | pytest-django, Playwright | `08-operacao.md` §3 |

### 2.5 Quando a recomendação deixa de ser adequada
- Mais de ~30–40% das telas exigirem estado complexo no cliente (editores, colaboração em tempo real) → front React consumindo API do monólito.
- API pública virar produto principal com versionamento próprio, ou entrada de equipe separada de front.
- Custo de servidor dinâmico > ~US$ 500/mês sem possibilidade de cache, ou p95 abaixo de 50 ms exigido em centenas de req/s dinâmicas.

### 2.6 Liberdade visual com Django
Navegação quase instantânea sem SPA: **View Transitions entre documentos** (`@view-transition`) e **Speculation Rules** (pré-renderização ao passar o mouse) como melhoria progressiva; evitar `hx-boost` global. Único limite real: elementos persistentes entre páginas (player, áudio, canvas 3D) — se a F2 exigir, é o gatilho documentado para uma ilha maior. **Capas geradas:** SVG determinístico (nome, categoria, cor) renderizado no servidor e imagem OG gerada uma vez e armazenada (decidir detalhes em E-F1.4/E-F2.5).
A sofisticação visual vem de design system, CSS, tipografia, imagem e movimento — não do framework. Interações comuns (filtros, favoritos, votos, abas, carregamento parcial, transições) com htmx + Alpine e View Transitions/CSS; componentes ricos como ilhas isoladas (§2.4). Se a validação visual da F2 exigir algo inviável assim, a decisão é reaberta com evidência.

## 3. Diagramas (independentes da stack)

### 3.1 Contexto
```mermaid
flowchart LR
  Cons([Consumidor]) --> VG[VibeGalaxy]
  Cria([Criador]) --> VG
  Adm([Operador/moderador]) --> VG
  VG --> Email[E-mail transacional]
  VG --> OAuth[GitHub / Google OAuth]
  VG --> Store[(Armazenamento de objetos)]
  VG --> Obs[Monitoramento de erros]
  VG --> CDN[CDN, WAF, anti-bot]
  VG -. V1/V2 .-> Pay[Provedor de pagamento]
  VG -->|link de saída| Ext[Site/loja do produto]
```

### 3.2 Contêineres
```mermaid
flowchart TB
  CDN[CDN + WAF + cache de HTML anônimo] --> Web
  subgraph App[Mesma imagem / mesmo código]
    Web[Processo web: páginas, painéis, API, webhooks]
    Worker[Processo worker: agregações, e-mails, checagem de links]
  end
  DB[(PostgreSQL: dados, filas de jobs, eventos)]
  OBJ[(Objetos: mídia; V2 arquivos com versionamento)]
  Scan[V2: worker de varredura isolado, sem rede de saída]
  Web --> DB
  Worker --> DB
  Web --> OBJ
  Scan --> OBJ
  Scan --> DB
```

### 3.3 Módulos (apps Django) e dependências — revisado pelo Arquiteto (2026-12-15)
```mermaid
flowchart LR
  core[core: modelos base, flags, locale, configuração]
  identity[identity: contas, papéis, níveis, MFA]
  creators[creators: perfis de criador (com ou sem conta), membros, classificação, domínios]
  catalog[catalog: projetos e produtos de referência, traduções, atributos, mídia, taxonomia, alternativas, revisões, histórico de titularidade, redirecionamentos de slug]
  claims[claims: pedidos de reivindicação e contestação, provas]
  integrations[integrations: adaptador GitHub, snapshots por fonte, limites]
  moderation[moderation: motor genérico de casos e denúncias - alvo tipo+id]
  engagement[engagement: favoritos, votos, avaliações, comentários, reputação]
  events[events: eventos e agregados diários]
  discovery[discovery: busca, vitrines, resultados diários]
  collections[collections: coleções da equipe e da comunidade, seguir, sugestões]
  notifications[notifications: e-mail]
  audit[audit: log append-only]
  identity & creators & catalog & claims & engagement & discovery --> core
  creators --> identity
  catalog --> creators
  catalog --> integrations
  claims --> catalog
  engagement --> catalog
  collections --> catalog & identity
  catalog & claims & engagement & creators & collections --> moderation
  discovery --> catalog & engagement & events & collections
  catalog & claims & moderation & identity --> audit
  moderation & claims --> notifications
```
Regras: módulo só usa a API pública (serviços) de outro; **sem ciclos** — `moderation` é genérico (casos com alvo `tipo+id`) e devolve decisões por *handlers* registrados pelos domínios; `claims` transfere administração chamando `catalog.services.transfer_admin()` (o histórico de titularidade fica em `catalog`); `integrations` guarda snapshots indexados pela fonte (`github:<repo_id>`) e é `catalog` quem referencia o snapshot; `events`, `audit` e `notifications` são folhas que recebem só IDs. Verificação automática (import-linter) no CI.

### 3.4 Integrações por adaptador
Interface **mínima** (sem generalizar para 10 fontes agora): `resolve(url)` → identificação estável (no GitHub, o `repo_id` numérico — repositórios são renomeados e transferidos; também usado na detecção de duplicidade); `fetch_metadata()` → só os campos permitidos (não o JSON bruto); `distribution_links()` → links oficiais. Importação explícita: chamada síncrona com tempo-limite ~5 s; atualização periódica em job; token de servidor ou GitHub App com ETag (304 não consome cota); resposta guardada em `EXTERNAL_SOURCE_SNAPSHOT` com ETag e data; tempo-limite, limite de taxa por fonte e fallback ("dados de <data>"). Nenhuma consulta externa ao renderizar páginas. Regras de uso por fonte: `pesquisa/integracoes-e-termos.md`.

## 4. Modelo conceitual de dados (revisado pelo Arquiteto, 2026-12-15)

```mermaid
erDiagram
  USER ||--o{ CREATOR_MEMBERSHIP : "pertence (papel)"
  CREATOR_PROFILE ||--o{ CREATOR_MEMBERSHIP : "membros"
  USER ||--o{ OAUTH_ACCOUNT : vincula
  USER ||--o{ ROLE_ASSIGNMENT : recebe
  CREATOR_PROFILE ||--o{ DOMAIN_VERIFICATION : comprova
  CREATOR_PROFILE ||--o{ PRODUCT : "criador (pode ser não reivindicado)"
  CREATOR_PROFILE ||--o{ PRODUCT : "administra (managed_by)"
  USER ||--o{ PRODUCT : "submitted_by"
  PRODUCT ||--o{ PRODUCT_TRANSLATION : "textos (inclusive o original)"
  PRODUCT ||--o{ PRODUCT_REVISION : "edições e correções pendentes"
  PRODUCT ||--o{ OWNERSHIP_HISTORY : "histórico de administração"
  PRODUCT ||--o{ DISTRIBUTION_LINK : "fontes externas"
  PRODUCT ||--o{ PRODUCT_MEDIA : exibe
  PRODUCT ||--o{ SLUG_REDIRECT : "301"
  PRODUCT }o--o{ CATEGORY : classifica
  PRODUCT }o--o{ NEED : "atende necessidade (traduzida)"
  PRODUCT }o--o{ TAG : "tags controladas"
  PRODUCT ||--o{ ALTERNATIVE : "é alternativa a (PRODUCT kind=reference)"
  PRODUCT }o--o| EXTERNAL_SOURCE_SNAPSHOT : "metadados importados"
  CLAIM }o--|| PRODUCT : reivindica
  USER ||--o{ CLAIM : solicita
  PRODUCT ||--o{ FAVORITE : ""
  PRODUCT ||--o{ VOTE : ""
  PRODUCT ||--o{ REVIEW : ""
  PRODUCT ||--o{ COMMENT : ""
  COMMENT ||--o{ COMMENT : "resposta (1 nível, no serviço)"
  MODERATION_CASE ||--o{ REPORT : "agrupa (alvo tipo+id)"
  PRODUCT ||--o{ INTERACTION_EVENT : gera
  PRODUCT ||--o{ PRODUCT_DAILY_STATS : agrega
  SHELF_RESULT }o--o{ PRODUCT : "lista diária por vitrine e escopo (JSONB de IDs)"
  EDITORIAL_COLLECTION }o--o{ PRODUCT : destaca
  AUDIT_LOG }o--|| USER : ator
```

> **Esquema lógico (E-F1.4):** modelos Django por app, estados, índices e rastreabilidade em `04a-esquema-logico.md`. Lá, `EDITORIAL_COLLECTION` virou `Collection` (equipe e comunidade, app `collections`) e entraram `Recommendation` e `CollectionFollow` (D-045 a D-052).

Notas de modelagem:
- **Formato (D-041):** coluna `format` em `PRODUCT` (`software | file | game | book`, extensível) com atributos próprios no JSONB validado por esquema já previsto para atributos por categoria; página, busca, comunidade e perfil continuam únicos. Dados estruturados por formato: `SoftwareApplication`, `VideoGame`, `Book`, `DigitalDocument`/`CreativeWork` (§9). Perfil-portfólio = consulta de `PRODUCT` por `creator`, sem tabela nova.
- **`PRODUCT` único com `kind = project | reference`**: produtos de referência (grandes empresas) compartilham traduções, categorias, atributos, slugs e SEO; não têm fluxo comunitário e são excluídos das vitrines por regra de consulta. `ALTERNATIVE` = ligação PRODUCT→PRODUCT moderada, em `catalog`.
- **Proveniência como colunas de `PRODUCT`** (não tabela 1:1): `publication_mode` (oficial/comunitária/editorial), `submitted_by` (USER), `creator` (CREATOR_PROFILE, **pode existir sem conta**, criado a partir do dono no GitHub com status `unclaimed`), `managed_by` (CREATOR_PROFILE, nulo até reivindicar), `claim_status` denormalizado, fonte oficial e modalidade de distribuição; histórico em `OWNERSHIP_HISTORY` (append-only).
- **`CREATOR_MEMBERSHIP`** (usuário, perfil, papel) substitui o 1:1 usuário–criador: cobre Indie Team e a regra "interações de membros da equipe pesam 0".
- **`PRODUCT_REVISION`** (proposta em JSONB, autor, status, caso de moderação) atende edição de produto aprovado sem tirá-lo do ar, `CORRECTION_REQUEST` e histórico (RF-PUB-02). `PRODUCT_VERSION` (releases) e tudo de arquivos/pedidos ficam para as etapas comerciais (pontos de extensão, não tabelas do MVP).
- **Necessidades** (`NEED`, com tradução e slug por idioma) coexistem com categorias técnicas (D-034). **Atributos de forma de uso** (navegador, instalação, loja oficial, offline, cadastro, conhecimento técnico, móvel) seguem a mesma regra de colunas tipadas.
- **Atributos universais como colunas tipadas** (enum `yes/no/unknown/not_applicable`, `NOT NULL` padrão `unknown`); multivalorados (plataformas, idiomas) em `ArrayField` com índice GIN; atributos por categoria no futuro em um único JSONB validado por esquema. Sem EAV.
- **Textos** todos em `PRODUCT_TRANSLATION` (inclusive o original, `is_original`), com `tsvector` por linha na configuração do idioma.
- `VOTE` e `FAVORITE` como estado com `UNIQUE(user, product)`; peso aplicado na agregação, não gravado. `COMMENT` guarda `author_capacity` (oficial, comunidade) no momento da publicação.
- `INTERACTION_EVENT` com `UNIQUE(actor_hash, product, type, day)`; sem particionamento no MVP; `PRODUCT_DAILY_STATS` é a única fonte das vitrines.
- `SHELF_RESULT`: só vitrines globais/por idioma — uma linha por (vitrine, escopo, dia) com JSONB de IDs, versão da regra e semente; "Semelhantes" e "Mais na categoria" calculados na leitura com cache.
- `MODERATION_CASE`/`REPORT` com alvo genérico (`target_type`, `target_id`), prioridade e motivo como enum.
- `CLAIM` em `claims`, prova em JSONB; `TAG` controlada pela curadoria, com tradução.
- Dinheiro (futuro) em unidade mínima + ISO 4217; datas UTC; país ISO 3166-1; idioma BCP 47. Exclusão de conta: anonimização das contribuições públicas.

## 5. Fluxos técnicos críticos
- **Publicação e moderação:** criador envia → validação por esquema → `in_review` → caso de moderação → job de checagens (URL, HTTPS, reputação, duplicidade) → decisão do moderador → e-mail → produto entra em Lançamentos.
- **Vitrines:** job diário (e horário para Em alta, se necessário) agrega eventos → aplica regras `ranking.v1` (funções puras testadas) → limiares e diversidade (`03-descoberta.md` §0) → grava `SHELF_RESULT` → páginas leem o resultado com cache.
- **Importação assistida:** usuário cola URL → `integrations.resolve` (só domínios suportados; chamadas apenas à API oficial) → busca síncrona com tempo-limite ~5 s dos metadados permitidos → rascunho com campos pré-preenchidos e insumos marcados ("descrição do repositório — reescreva") → revisão → envio à moderação.
- **Reivindicação:** "Sou o criador" → escolha da prova (OAuth dono/admin do repositório, meta tag/DNS, arquivo no repositório, análise manual) → verificação → caso na moderação (contestação possível) → transferência de administração registrada em `OWNERSHIP_HISTORY` → página vira Oficial; avaliações e comentários preservados.
- **Saída para o produto:** `/go/<produto>` registra o clique no servidor e redireciona (301/302) — mede conversão sem script de terceiros.
- **Pagamento (V1/V2):** pedido `pending` idempotente → checkout hospedado do provedor → webhook assinado → `paid` → efeito (destaque ativado / acesso concedido) → reembolso/chargeback revoga.

## 6. Escalabilidade e capacidade

### 6.1 Hipóteses (estimativas, não medições)
DAU = 20% do MAU · 1,5 sessão/dia por DAU · 4 páginas/sessão · hora de pico = 10% do tráfego diário · ~5 requisições por página (HTML + API/fragmentos; estáticos na CDN) · 80–90% do HTML público servido do cache da CDN · robôs de busca somam +30% a +100% (3 idiomas multiplicam URLs) · página média transferida 0,6 MB (imagens otimizadas na CDN) · mídia por produto ~2 MB (5 imagens otimizadas) · evento bruto ~200 B.

### 6.2 Cenários
| Cenário | Produtos | Páginas vistas/mês | Pico req/s (total / dinâmicas na origem) | Simultâneos (5 min) | Buscas/dia | Banco (dados + eventos) | Mídia | Transferência/mês | Processamento | Gargalo provável | Mudança arquitetural |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Local | seed | — | — | 1 | — | < 1 GB | < 1 GB | — | Máquina local | — | — |
| 100 MAU | 50–150 | ~4 mil | < 0,1 / < 0,1 | ~2 | ~10 | < 1 GB | < 0,5 GB | ~2 GB | Menor instância | Nenhum técnico; oferta de produtos | Nenhuma |
| 1 mil | 300–1.000 | ~36 mil | ~0,2 / < 0,1 | ~10 | ~100 | ~1 GB | ~2 GB | ~25 GB | Menor instância | Nenhum | Nenhuma |
| 10 mil | 1–5 mil | ~360 mil | ~2 / ~0,5 | 60–100 | ~1 mil | 2–5 GB | ~10 GB | ~250 GB | 1 vCPU web + worker | Consultas sem índice; robôs | Cache de HTML anônimo na CDN; índices revisados |
| 100 mil | 10–30 mil | ~3,6 milhões | ~20 / ~5 | 600–1.000 | ~10 mil | 10–30 GB (eventos ~0,7 GB/mês) | ~60 GB | ~2–3 TB | 2 instâncias web + worker; banco 2–4 vCPU | Conexões ao banco; eventos; custo de egress | Pool de conexões; particionamento de eventos; 2+ instâncias web; avaliar busca dedicada |
| 1 milhão | 50–200 mil | ~36 milhões | ~200 / ~50 (picos ×5) | 6–10 mil | ~100 mil | 100+ GB (eventos ~7 GB/mês) | 0,4 TB | ~20+ TB (quase tudo CDN) | 4–8 instâncias web; banco dedicado + réplica | Banco (leituras), busca, egress | Réplica de leitura; busca dedicada; eventos em armazenamento analítico; possível separação do worker de eventos |

Custos por cenário: `docs/pesquisa/infraestrutura-e-custos.md` §5 e `08-operacao.md` §9.

### 6.3 Indicadores que justificam cada evolução (medir antes de mudar)
| Evolução | Indicador de gatilho |
|---|---|
| Cache de HTML/fragmentos na aplicação | p95 de páginas públicas dinâmicas > 400 ms por 7 dias ou CPU web > 60% sustentado |
| CDN com cache de HTML anônimo | Desde o lançamento (barato e protege custo) — só ajuste de regras depois |
| Fila/processamento assíncrono dedicado | Jobs atrasando > 5 min no pico ou > 20% do tempo do worker ocupado |
| Serviço de busca dedicado (Meilisearch/Typesense/OpenSearch) | p95 de busca > 300 ms, ou > 50 mil produtos, ou buscas sem resultado > 15% por falta de tolerância a erros/sinônimos |
| Réplica de leitura | CPU do banco > 70% sustentado com consultas já otimizadas, ou leituras > 80% da carga |
| Escala horizontal da web | CPU > 70% em instância de 2 vCPU, ou necessidade de deploy sem indisponibilidade |
| Particionamento de dados | Tabela de eventos > 50 milhões de linhas ou manutenção (vacuum/índices) degradando |
| Separação de serviços | Componente com ciclo de deploy, risco de segurança (varredura de arquivos) ou carga muito diferente do resto |
| Migração de infraestrutura | Custo mensal > 2× a alternativa por 3 meses, ou limitação contratual/regional, ou incidente recorrente do provedor |

### 6.4 Padrão de cache com comunidade (htmx) — decisão de projeto
- HTML público **idêntico para todos**: sem `{% csrf_token %}`, sessão ou *messages* nas páginas públicas; teste automatizado garante resposta sem `Set-Cookie` e sem `Vary: Cookie`; TTL curto na CDN (60–300 s), sem depender de purge nem de regras de cookie do plano gratuito.
- Cookie **não sensível** `vg_auth=1` indica sessão: só então o htmx busca `/me/state?p=<id>` (sem cache), que devolve via OOB o cabeçalho do usuário, o estado de voto/favorito e o cabeçalho CSRF para as ações.
- Anônimos: botões são links para login com `next=`. Contadores podem estar até 300 s defasados; comentário recém-enviado aparece por *swap* local.
- Raiz `/` com negociação de idioma e `/go/` com `no-store`.
- **CSP:** build CSP do Alpine.js, `htmx.config.allowEval=false`, `hx-on` proibido por lint.

## 7. Internacionalização (desde a fundação)

### 7.1 Três capacidades separadas
| Capacidade | Quando | Depende de |
|---|---|---|
| **Plataforma disponível internacionalmente** (interface, conteúdo, contas, publicação) | MVP | i18n, políticas traduzidas, suporte em 3 idiomas |
| **Compra internacional** (consumidor paga a plataforma ou um vendedor) | V1 (serviços próprios) / V2 (terceiros) | Provedor que aceite pagamentos globais e trate impostos (MoR ou equivalente) — `pagamentos-e-fiscal.md` |
| **Recebimento por vendedores internacionais** | V2+ (talvez depois dos brasileiros) | Provedor de marketplace com repasse cross-border |

### 7.2 Decisões técnicas propostas
- **Idiomas:** `en` (padrão), `pt-BR`, `es`; novos idiomas = novo catálogo de mensagens + rótulos de categoria, sem mudança de código.
- **URLs:** prefixo em todos os idiomas (`/en/…`, `/pt-br/…`, `/es/…`); `/` negocia pelo `Accept-Language` apenas para humanos (robôs recebem `x-default` = `/en/`); escolha manual persistida em cookie. Segmentos de rota em inglês (`/pt-br/products/<slug>`); **categorias com slug traduzido** (relevante para SEO); slug de produto único (nome do produto).
- **Textos da interface:** catálogos de mensagens com plural/variáveis (gettext ou ICU); chaves no repositório; CI falha se faltar tradução nos 3 idiomas; **teste de pseudolocalização** (+30–40% de comprimento) para detectar quebras de layout.
- **Conteúdo dos produtos:** idioma original obrigatório; criador pode adicionar traduções (título, slogan, descrição). Fallback: idioma pedido → idioma original → inglês, com aviso "Disponível em português". Tradução automática **sob demanda e rotulada** é opção V1+ (custo, qualidade) — decisão conjunta.
- **Indexação:** página do produto indexável no idioma original e nos idiomas com tradução do criador, ligadas por `hreflang` **só entre si**; versões de interface sem tradução do conteúdo usam **apenas canonical** para a original (sem `hreflang` e sem `noindex` — evita sinais conflitantes). Páginas de categoria por idioma só indexáveis acima de um mínimo de produtos (ex.: ≥ 6) para não gerar páginas finas.
- **Busca multilíngue:** `tsvector` por idioma (configs english/portuguese/spanish + unaccent) e trigramas; consulta pesquisa no idioma da interface e no original.
- **Moedas:** valores em unidade mínima + ISO 4217; exibição formatada pelo locale; conversão aproximada só informativa ("≈") com fonte e data; cobrança nas moedas suportadas pelo provedor.
- **Datas e fusos:** UTC no banco; exibição no fuso do navegador; formatação por locale.
- **Países/regiões:** país do usuário e do criador (ISO 3166); disponibilidade regional do produto (opcional, V1).
- **Políticas e suporte:** termos e políticas em inglês (texto de referência, regra de prevalência ⚖) com traduções pt-BR/es; e-mails transacionais e central de ajuda nos 3 idiomas; tradução assistida por IA com revisão humana para textos legais.
- **Pagamentos regionais:** cartões globais; Pix e métodos locais conforme o provedor (V1/V2).

## 8. Instrumentação, métricas e analytics

### 8.1 Princípios
Eventos **primários e próprios** gravados no servidor (tabela única com PK `(id, day)`, pronta para particionar por mês quando o volume pedir — `04a-esquema-logico.md` §3.9 — + agregados diários em SQL); sem rastreadores de terceiros; identificador de visitante pseudônimo com rotação diária (hash com sal rotativo, sem IP bruto); filtro de robôs; esquema de eventos tipado e versionado no código; consentimento para qualquer coisa além do essencial; **nada de pipeline analítico complexo** até o gatilho de §6.3.

### 8.2 Eventos
**Coleta:** `product_view` por **beacon próprio** (`navigator.sendBeacon` → `POST /e/`, sem CSRF, limite de taxa, deduplicação por `ON CONFLICT`), pois o HTML vem do cache e não chega ao servidor; `outbound_click` pelo `/go/` (no-store). **MVP (revisado pela auditoria):** apenas `product_view`, `outbound_click`, `search` (com nº de resultados), `favorite_add/remove` e `review_submit` — alimentam vitrines e métricas do criador. Visitas e origem de tráfego (`page_view`) via analytics web sem cookies (ex.: Cloudflare Web Analytics, já no provedor de CDN). Os demais eventos da tabela entram quando houver pergunta concreta a responder.

| Evento | Propriedades principais | Para quê |
|---|---|---|
| `page_view` | rota, locale, referrer/UTM resumidos, tipo de visitante | Aquisição, SEO |
| `product_view` | produto, origem (vitrine, busca, posição, externo) | Conversão, desempenho de vitrines |
| `shelf_impression` (amostrado) | vitrine, produtos e posições | CTR por vitrine/posição |
| `outbound_click` (servidor, via `/go/`) | produto, origem | Conversão principal do MVP |
| `search` | termo normalizado, locale, nº de resultados, filtros | Pesquisas e pesquisas sem resultado |
| `search_result_click` | termo, posição | Relevância |
| `filter_apply` | filtro e valor | Uso de filtros |
| `favorite_add/remove` | produto | Engajamento |
| `review_submit` | produto, nota | Reputação |
| `signup`, `login` | método | Ativação |
| `product_submit`, `product_approved` | produto, tempo em moderação | Ativação do criador, eficiência da moderação |
| `similar_click` | produto origem/destino | Eficiência das recomendações |

### 8.3 Indicadores
Aquisição (visitantes por origem/idioma/país) · Ativação (consumidor: favorito ou clique de saída na 1ª sessão; criador: 1º produto aprovado) · Retenção (visitantes que voltam em 7/28 dias; criadores que atualizam) · Conversão (cliques de saída ÷ visualizações de produto; V1/V2: compras) · Busca (taxa sem resultado, clique na 1ª página) · Vitrines (CTR por vitrine e posição) · Vendedores (visualizações, cliques, favoritos, nota) · Recomendações (CTR de "Semelhantes") · Receita (V1+) · **Custo por usuário ativo** (custo mensal de infraestrutura ÷ MAU, calculado manualmente no início).

## 9. SEO técnico (multilíngue)
- **Beta fechado:** acesso por convite, `noindex` em todas as páginas e `robots.txt` restritivo; sitemaps desligados. **Abertura pública:** indexação ligada por configuração, sitemaps publicados, páginas comunitárias com pouca informação continuam `noindex` até atingirem qualidade mínima de ficha.
- HTML completo renderizado no servidor; Core Web Vitals "bom" no p75 móvel (RNF-01).
- `hreflang` recíprocos + `x-default`; canonical por idioma; sitemaps por idioma e tipo (produtos, categorias, criadores, coleções) com `lastmod`.
- Dados estruturados (tipo conforme o formato, D-041: `SoftwareApplication`, `VideoGame`, `Book`, `DigitalDocument`): `SoftwareApplication` (com `offers` quando houver preço e `aggregateRating` **só** com avaliações reais), `BreadcrumbList`, `Organization`, `ProfilePage` para criadores.
- Open Graph/Twitter Cards por produto e idioma (imagem gerada).
- URLs amigáveis; 301 quando o slug muda; 410 para produto removido; filtros combinados com `noindex`; paginação rastreável.
- Links externos: `rel="ugc"` (e `nofollow` para domínios não verificados); patrocinados com `rel="sponsored"` — política de "follow" para domínios verificados é decisão conjunta.
- Ligações internas: categorias, semelhantes, criador, coleções.

## 10. Transversais
- **Acessibilidade:** WCAG 2.2 AA; foco visível; contraste nos tokens; textos alternativos obrigatórios; `prefers-reduced-motion`.
- **Responsividade:** mobile-first; breakpoints em `design/README.md`.
- **Logs e auditoria:** logs estruturados com `requestId`, sem PII; auditoria de domínio no módulo `audit`.
- **Apps nativos/PWA:** PWA mínima (manifest) no MVP; apps nativos só com necessidade comprovada (taxas e políticas das lojas).

## 11. IA como canal de distribuição (D-035 — planejamento; detalhe em `pesquisa/ia-como-canal.md`)
Premissa [F]: os recursos de IA da busca do Google usam o mesmo ranking da Busca e não exigem marcação especial nem `llms.txt`; fornecedores separam agentes de **treino** (GPTBot, ClaudeBot, Google-Extended), de **busca/citação** (OAI-SearchBot, Claude-SearchBot, PerplexityBot) e de **visita a pedido do usuário** (podem não seguir robots.txt). É possível bloquear treino e continuar citável. Sem garantia de indexação ou recomendação.

| Fase | O que entra | Custo |
|---|---|---|
| **Fundação (núcleo, sem custo extra)** | HTML no servidor; canonical/hreflang; sitemaps com `lastmod` real; robots.txt separando treino de busca (política de treino a decidir); JSON-LD (`SoftwareApplication`/`Product`, `BreadcrumbList`, `ItemList`, `Organization`, `ProfilePage`); datas de atualização visíveis; rate limit/WAF na borda; termos cobrindo licenciamento do conteúdo dos criadores ⚖. **Proibido:** avaliações da plataforma sobre si mesma e notas importadas de outros sites nos dados estruturados; estrelas no Google só com avaliações reais (e preço quando aplicável) | Zero |
| **Complementos / abertura** | Search Console e Bing Webmaster; IndexNow; páginas de comparação geradas de dados verificáveis; medição de tráfego de referência de assistentes (referrers/UTM) | Baixo |
| **Evolução (por gatilho)** | 1) API v1 somente leitura (chave, cota, 429, licença com atribuição) → 2) servidor MCP somente leitura sobre a API (especificação vigente: sem estado, HTTP streamable, OAuth 2.1) → 3) busca híbrida FTS + pgvector → 4) assistente de descoberta com RAG e **teto de gasto** | Variável — avaliar antes |
Riscos: raspagem e custo de crawlers (limites, bloqueio seletivo), injeção de instruções por conteúdo de terceiros em respostas de IA/MCP, licenciamento de conteúdo comunitário ⚖, privacidade de dados de criadores. Decisões futuras listadas na pesquisa (nenhuma aprovada).
