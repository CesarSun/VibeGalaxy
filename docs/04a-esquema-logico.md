# 04a · Esquema lógico de dados (E-F1.4)

> Status: **em validação** (rev. 2, 2026-12-19). Detalha o modelo conceitual de `04-arquitetura.md` §4 em modelos Django, por app. Inclui o que as decisões da F2 acrescentaram (D-045 a D-052) e as respostas do dono (D-057 a D-064). Rev. 2 incorpora a revisão independente (§8). Fonte única do esquema; a arquitetura só aponta para cá.

## 0. Resumo em linguagem simples
- O banco tem **um tipo de item** (`Product`) para os quatro formatos (software, arquivo, jogo, livro). O formato muda só alguns campos extras.
- **Toda conta tem um perfil público**, criado no cadastro (D-057). O nome e o @ são confirmados pela pessoa num passo de boas-vindas; favoritos e o que ela segue são privados. A diferença de acessos e ações é entre **anônimo e logado** (e os níveis de conta).
- Cada item tem um **criador** (um perfil). Itens cadastrados pela comunidade ficam num perfil "não reivindicado" até o criador real aparecer. **Quem decide como juntar perfis numa reivindicação são os administradores**, avisados a cada pedido (D-061).
- Todo texto que alguém escreve fica com o **idioma original** e pode ter traduções.
- **Coleções** são criadas por administradores e, no futuro, por contas pagas (D-059). No beta, o "em alta na comunidade" mostra recomendações (D-060).
- **Recomendação** ("eu recomendo isto" + motivo curto) é o único sinal de comunidade do beta (D-058).
- Tudo o que é público passa pela **moderação**. Ações sensíveis ficam num **log que não pode ser alterado**, sem dados pessoais em texto livre.
- Ao **excluir a conta**, as criações viram páginas comunitárias sem dono e sem o nome da pessoa (D-062).
- **Dados fictícios só no computador de desenvolvimento e nos testes**; o beta começa com itens reais (D-063).

## 1. Convenções
| Tema | Regra |
|---|---|
| Chave primária | `BigAutoField` interno. URLs usam `slug`/`handle`, nunca o id |
| Usuário | Modelo próprio `identity.User` desde a primeira migração; `AUTH_USER_MODEL` pode ser referenciado por qualquer app |
| Datas | `created_at`/`updated_at` (mixin `core.TimeStamped`), UTC |
| Enumerações | `TextChoices` no código; no banco, `varchar` com `CHECK` |
| Atributo de três estados | `Tri = yes / no / unknown / not_applicable`, `NOT NULL DEFAULT 'unknown'` |
| Idioma | BCP 47 (`en`, `pt-BR`, `es`); país ISO 3166-1 alfa-2 |
| Texto livre traduzível | Tabela `<Modelo>Translation` com `language`, `is_original`; exatamente 1 original por objeto (índice único parcial). O idioma original é lido daí (sem coluna duplicada) |
| `on_delete` | **Declarado em toda FK**. Padrão: `PROTECT`; exceções listadas no modelo. Apps folha (`events`, `audit`, `moderation`) guardam IDs como `bigint` **sem FK** |
| Exclusão | Sem *soft delete* genérico: cada modelo público tem `status`; "removido" guarda o registro mínimo (RF-PUB-05). Exclusão de conta: §6 |
| Fronteiras | Um app só chama outro pelos serviços (`services.py`); FKs só no sentido de §2. Reações entre apps por sinais (ex.: cadastro → perfil) |
| Dinheiro (futuro) | Unidade mínima (`bigint`) + ISO 4217 |

## 2. Apps e dependências
Os 12 apps de `04-arquitetura.md` §3.3, mais **`collections`**. Sem ciclos (import-linter no CI).

| App | Modelos | Depende de |
|---|---|---|
| core | `TimeStamped` (abstrato), `FeatureFlag` | — |
| identity | `User`, `BetaInvite`; papéis em `Group`; OAuth e MFA nas tabelas do allauth | core |
| creators | `CreatorProfile`, `CreatorMembership`, `DomainVerification`, `HandleRedirect` | identity |
| integrations | `SourceSnapshot` | core |
| catalog | `Product`, `ProductTranslation`, `ProductMedia`, `DistributionLink`, `Category`/`Need`/`Tag` (+ traduções), `ProductRevision`, `OwnershipHistory`, `SlugRedirect`; complemento: `Alternative` | creators, integrations |
| claims | `Claim`; complemento: `ClaimDispute` | catalog, creators |
| collections | `Collection`, `CollectionTranslation`, `CollectionItem`, `CollectionFollow`; complemento: `CollectionSuggestion` | catalog, creators |
| engagement | `Favorite`, `Recommendation`; complementos: `Vote`, `Review`, `Comment`, `CommentRevision` | catalog |
| moderation | `ModerationCase`, `Report` | core |
| events | `InteractionEvent`, `ProductDailyStats` | core |
| discovery | `ShelfResult` | catalog, collections, engagement, events |
| notifications | `EmailOutbox`, `ContactOptOut` | core |
| audit | `AuditLog` | core |

- `catalog`, `claims`, `collections`, `engagement` e `creators` → `moderation` (abrem casos e registram *handlers* de decisão), → `audit` e → `notifications` (chamadas com IDs). `moderation`, `audit`, `notifications` e `events` nunca importam domínios.
- **Complementos** (marcados acima) não entram nas migrações do beta: tabelas novas, baratas de criar quando a etapa começar.
- `EDITORIAL_COLLECTION` do modelo conceitual = `Collection` com `owner_kind=team`.

## 3. Modelos

### 3.1 identity
**User** — `email` (único, sem diferenciar maiúsculas) · `ui_language` · `level` (`new | standard | trusted | suspect`, recalculado por job; `03-descoberta.md` §1) · `level_changed_at` · `onboarded_at` (passo de boas-vindas concluído) · `anonymized_at` (RF-ID-06).
- Nome, foto e país ficam **só no perfil** (§3.2), não duplicados aqui.
- Papéis: grupos `curator`, `moderator`, `admin`, com MFA obrigatório no login.
- Publicar na modalidade comunitária exige nível `standard`+ (`06-seguranca.md` §3).

**BetaInvite** (beta fechado: navegação livre, cadastro por convite, D-066) — `email` (normalizado) · `code` (aleatório, único) · `invited_by_id` · `expires_at` · `used_by` (User, `SET_NULL`) · `used_at`. Cadastro no beta só com convite válido (interruptor em `FeatureFlag`, desligado na abertura pública).

### 3.2 creators
**CreatorProfile** (perfil público de pessoa, equipe ou criador ainda sem conta) — `kind` (`personal | team | unclaimed`) · `personal_user` (OneToOne User, único, nulo; preenchido só em `personal`, `SET_NULL` na anonimização) · `handle` (único, sem diferenciar maiúsculas; lista de reservados: `admin`, `vibegalaxy`, `explore`, nomes de rotas etc.) · `display_name` · `bio` + `bio_language` · `avatar` · `location` (cidade ou país, texto livre curto; substitui `country`, D-079) · `links` (JSON `[{kind, url}]`, validado, até 6) · `classification` (`solo | indie_team | startup | oss_community | established | pending`) + `classification_source` (`self | moderation`) + `classification_case_id` (caso de correção; enquanto corrigida, só muda por contestação) · `status` (`active | suspended | anonymized`) · `external_ref` (único quando preenchido, ex.: `github:<owner_id>`; só em `unclaimed`/`team`) · `featured_at` + `featured_note` (criador em destaque da aba Criadores, escolhido pela equipe; um por vez, D-090) · `featured_work_id` (obra em destaque do perfil, número sem chave estrangeira porque `creators` não conhece `catalog`; nulo ou obra fora do ar = a mais recente, D-089).
- `CHECK (kind='personal') = (personal_user IS NOT NULL)` enquanto `status <> 'anonymized'`.
- **Cadastro (D-057):** `creators` reage ao sinal de cadastro do allauth e cria o perfil `personal` + `CreatorMembership(owner)` na mesma transação. `identity` não importa `creators`. Nome e foto do Google/GitHub são **sugeridos, nunca aplicados sem a pessoa confirmar** (D-079; foto copiada para o nosso armazenamento): a pessoa confirma `display_name` e escolhe o `handle` no passo de boas-vindas (o `handle` nunca deriva do e-mail). `handle` fica nulo até ser escolhido; sem `handle` e nome, o perfil não aparece em listas. Implementado com `post_save` do `User` (cobre todos os caminhos de criação).
- **Listagem (D-057, rev.):** perfil sem conteúdo público abre pelo link, mas fica com `noindex`. Na aba Criadores e na aba Pessoas da busca, entram primeiro os perfis com conteúdo público (criação ou recomendação); **só quando houver menos de 20 resultados com conteúdo**, a lista é completada com perfis sem conteúdo.
- Selos derivados, sem coluna: **Domínio verificado** = `DomainVerification` verificado; **Conta vinculada** = um `owner` tem OAuth cujo id bate com `external_ref`.
- "O que a pessoa faz" = formatos das obras publicadas, calculado na leitura com cache.

**CreatorMembership** — `user` (`CASCADE`) · `profile` (`CASCADE`) · `role` (`owner | admin | member`). `UNIQUE(user, profile)`. Equipes (D-083): uma por pessoa como `owner`; `owner` e `admin` convidam, editam e publicam; só o `owner` escolhe administradores e encerra; `member` só aparece. Quem está na equipe, em qualquer papel, não modera o que é dela; quem sai perde o acesso às criações dela. Interações de membros no próprio item pesam 0 e membros não recomendam o próprio item (serviço).

**TeamInvite** — `profile` (`CASCADE`) · `user` (`CASCADE`) · `role` (nunca `owner`, `CHECK`) · `status` (`pending | declined`) · `answered_at`. `UNIQUE(profile, user)`. Separado de `CreatorMembership`: convite não dá direito nenhum até o aceite, que o apaga e cria o vínculo. Recusa vale por 30 dias; até 20 pessoas por equipe (convites abertos incluídos) e 10 convites por pessoa ao dia.

**DomainVerification** — `profile` (`CASCADE`) · `target` (host, ou host + caminho em hospedagem por caminho) · `method` (`meta_tag | dns_txt | file`) · `token` · `status` (`pending | verified | failed`) · `verified_at`. `UNIQUE(profile, target)`. Revalidação periódica fica para os complementos.

**HandleRedirect** — `old_handle` (único; não pode coincidir com handle vivo, checado no serviço) · `profile` (`CASCADE`). Usado quando perfis são unidos ou o handle muda.

### 3.3 catalog
**Product**
| Grupo | Campos |
|---|---|
| Identificação | `slug` (único global, do nome) · `name` (não traduzido) · `kind` (`project / reference`) · `format` (`software / file / game / book`) |
| Ciclo | `status` (§4.1) · `stage` (`idea / in_development / experimental / launched / maintained / archived`, D-025) · `published_at` · `source_updated_at` |
| Proveniência (RF-PUB-02) | `publication_mode` (`official / community / editorial`) · `submitted_by` (FK User, `SET_NULL`) · `creator` (FK CreatorProfile, `PROTECT`, nulo só em `draft`) · `managed_by` (FK CreatorProfile, `SET_NULL`, nulo até reivindicar) · `claim_status` (`unclaimed / pending / claimed / disputed`; **só o serviço de `claims` altera**, §4.2) · `distribution_mode` (`external_official / external_store`; `direct` na evolução) · `creator_invited_at` (1 convite por projeto, RF-CLM-03) |
| Fonte e duplicidade (RF-PUB-06) | `official_url` · `official_url_normalized` (host em minúsculas, sem `www`, sem barra final, sem parâmetros de rastreio; **caminho mantido**) · `official_domain` (domínio registrável pela Public Suffix List; só sinal de duplicidade, não único) · `source` (FK `integrations.SourceSnapshot`, `SET_NULL`; também identifica o repositório, no lugar de um `repository_key` próprio, D-085) · `imported` (JSONB: campos do rascunho vindos do GitHub, até salvar) |
| Classificação | `category` (FK, principal) · `needs` (M2M Need) · `tags` (M2M Tag, máx. 5 no serviço) |
| Atributos universais (RF-CAT-03) | `price_model` (`free / freemium / paid / subscription / donation / unknown`) · `price_from` (unidade mínima, nulo) + `price_currency` · `open_source` Tri · `uses_ai` Tri · `license_spdx` · `platforms` (Array, GIN) · `content_languages` (Array, GIN) |
| Forma de uso (D-034) | `runs_in_browser` · `needs_install` · `in_official_store` · `works_offline` · `needs_signup` · `needs_tech_skill` · `on_mobile` — todos Tri. `needs_signup` = "exige cadastro para usar a função principal" (ler/ver não conta) |
| Por formato (RF-CAT-09) | `format_attrs` (JSONB validado por esquema versionado no código) |
| Capa e destaque | `cover` (FK ProductMedia do próprio item, `SET_NULL`; nulo → capa gerada COMP-32) · `is_profile_featured` (bool; obra em destaque do perfil, D-050) |

`format_attrs` por formato: `software` vazio · `file`: `compatible_apps` (`excel | google_sheets | libreoffice | notion | other`), `contains_macros` (Tri; **obrigatório responder** ao enviar para revisão, `06-seguranca.md` §5) · `game`: `genres`, `play_modes` (`single | local_multi | online_multi | coop`) · `book`: `page_count`, `book_formats` (`pdf | epub | kindle | web | print`).

Restrições e índices:
- `CHECK (kind='reference' → publication_mode='editorial')`; `CHECK (status='draft' OR creator_id IS NOT NULL)`.
- **Duplicidade:** únicos parciais em `official_url_normalized` e em `repository_key` **só quando `status IN ('queued','in_review','published','hidden')`**. Rascunhos e rejeitados não bloqueiam ninguém. `official_domain` tem índice comum e alimenta a checagem automática (RF-MOD-02).
- Obra em destaque: único parcial `(creator) WHERE is_profile_featured`. `transfer_admin()` e a remoção do item limpam o destaque.
- Página comunitária: na modalidade `community`, `creator` só pode ser um perfil `unclaimed` (serviço; D-064). Ligar a página ao perfil de uma pessoa real exige o aceite dela. O perfil `unclaimed` é criado no envio para revisão, não no rascunho.
- Índices: `(status, kind, published_at DESC)`, `(status, format, category)`, `(creator, status)`, `(managed_by)`, `(official_domain)`.
- Consulta pública única: `Product.objects.public()` = `status='published' AND kind='project'`.

**ProductTranslation** — `product` (`CASCADE`) · `language` · `is_original` · `tagline` · `description` · `ts_config` (`regconfig`: `english | portuguese | spanish | simple`) · `search_vector` (mantido pelo serviço ao salvar: `Product.name` com peso A, `tagline` B, `description` C, via função `f_unaccent` declarada `IMMUTABLE` com dicionário explícito; não é coluna gerada, porque `unaccent` não é imutável). `UNIQUE(product, language)`. Índices: GIN em `search_vector`, trigramas em `Product.name`. Tradução automática nunca é gravada aqui.

**ProductMedia** — em página comunitária, só a capa gerada (COMP-32); imagens apenas do criador ou com autorização registrada (`06-seguranca.md` §5). `product` (`CASCADE`) · `kind` (`image | video_embed`) · `storage_key` ou `url` (só provedores de vídeo permitidos) · `position` · `alt` (JSON por idioma) · `origin` (`creator | submitter | imported`) · `authorization_note` · `status` (`active | hidden`).

**DistributionLink** — `product` (`CASCADE`) · `kind` (`website | repository | docs | releases | app_store | play_store | steam | itch | gumroad | amazon | other`) · `url` · `url_normalized` · `label` · `is_primary` · `is_public` (repositório privado não é exibido) · `platform`. Um primário por produto (único parcial). "Acessar" e `/go/<slug>` usam o primário.

**Category / Need / Tag** — `key` · `position` · `is_active` · `formats` (Array). Traduções: `language` · `name` · `slug` (`UNIQUE(language, slug)`) · `synonyms` (só Need; "Resposta guiada", D-051). `Category.parent` opcional (1 nível).

**Implementado na E-F4.2, 1ª parte (`catalog 0001`), diferente do desenho acima:**
- `Product` ganhou `official_host` (host exato, indexado, no lugar de `official_domain`), `link_ok`/`link_checked_at`, `creator_credit` (autor digitado no rascunho comunitário), `money_intent` (privado, D-081), `review_case_id` e a prova: `proof_code`, `proof_method` (`site_code | repo_file | page_code | manual`), `proof_status` (`none | awaiting | verified`), `proof_note`, `proof_verified_at`. O banco recusa página Oficial publicada sem prova verificada.
- `platforms` e `content_languages` são JSON (lista), não Array; o índice entra com os filtros (E-F4.5).
- `DistributionLink` usa `role` (`primary | sales | extra`), com no máximo um principal e um de venda por criação. `ProductMedia` guarda só a imagem e a posição (0 = capa).
- **Categorias (D-082, `catalog 0002` e `0003`):** `Need` — `key` · `kind` (`need | genre`) · `names` e `hints` (JSON por idioma público) · `position` · `is_active`. `ProductNeed` — `product` · `need` (`PROTECT`) · `position` (0 = principal), até 3 no serviço. `Product.need_other` guarda o texto de "Outro", que vale como principal. `slug` por idioma e `synonyms` entram com Explorar e a busca (E-F4.5).
- Ainda sem coluna ou tabela: `Category`/`Tag`, `ProductRevision`, `SlugRedirect`, `repository_key`, valor do preço, `license_spdx`, `in_official_store`, `needs_tech_skill`, `on_mobile`, obra em destaque e campos de busca. Entram com a entrega que os usa.

**ProductRevision** — `product` (`CASCADE`) · `author` (User, `SET_NULL`) · `payload` (JSONB só com os campos alterados) · `status` (`pending | approved | rejected | superseded`) · `case_id` (bigint).

**OwnershipHistory** (somente inserção) — `product` (`PROTECT`) · `from_profile` · `to_profile` (`PROTECT`) · `reason` (`claim | merge | transfer | dispute | admin | account_deleted`) · `claim_id` (bigint) · `actor_id` (bigint, sem FK) · `created_at`.

**SlugRedirect** — `old_slug` (único; não pode coincidir com slug vivo) · `product` (`CASCADE`). 301.

**Alternative** (complemento) — `product` · `alternative_to` · `status` · `suggested_by`. `UNIQUE(product, alternative_to)`, `CHECK(product <> alternative_to)`.

### 3.4 integrations
**SourceSnapshot** — `source_key` (único, `github:<repo_id>`) · `fetched_at` · `etag` · `data` (JSONB só com os campos permitidos, RF-IMP-02) · `status` (`ok | stale | gone`) · `error` · `checked_at` (última tentativa; `fetched_at` = data dos dados). Repositórios privados não são lidos no beta (o OAuth do login não pede acesso a eles); leitura privada só com GitHub App (RF-IMP-05, evolução).

### 3.5 claims
**Claim** — `product` (`PROTECT`) · `requester` (User, `SET_NULL`) · `target_profile` (perfil **já existente** em que o solicitante é `owner` ou `admin`, normalmente o pessoal; nenhum perfil é criado no pedido) · `method` (`oauth_repo | meta_tag | dns_txt | repo_file | manual`) · `proof` (JSONB; **nunca guarda tokens OAuth**, só o resultado da verificação) · `status` (§4.2) · `case_id` (bigint) · `resolution` (`transfer_only | merge_profiles`, escolhida pelo administrador) · `decided_at` · `decision_reason`.
- Únicos parciais: um pedido aberto por `(product, requester)`; **no máximo um `approved` por produto**.
- **Decisão humana (D-061):** todo pedido novo gera caso de moderação de prioridade `rights` **e e-mail para os administradores**. O administrador escolhe:
  - `transfer_only`: `managed_by` passa ao perfil do solicitante; o perfil `unclaimed` continua como criador.
  - `merge_profiles`: os itens do perfil `unclaimed` passam para o perfil do solicitante (`creator` e `managed_by`), o handle antigo vira `HandleRedirect`, cada item ganha `OwnershipHistory(reason=merge)` e o perfil antigo é removido.
- `transfer_admin()`/`merge_profiles()` rodam com `select_for_update` no produto e conferem `claim_status` antes de mudar.

**ClaimDispute** (complemento) — `claim` · `opened_by` · `reason` · `deadline` · `status` (`open | upheld | rejected`). Contestação aberta = `Product.claim_status='disputed'` (única fonte; edições bloqueadas enquanto durar).

### 3.6 collections
**Collection** — criação pela permissão `collections.create_collection`: hoje grupos `admin`/`curator`; no futuro, contas pagas (D-059; sem tabela de plano agora). `slug` (único) · `owner_kind` (`team | community`; no beta só `team`) · `author` (User, `SET_NULL`) · `profile_id` (CreatorProfile pelo qual aparece, guardado como número; nulo na equipe) · `status` (`draft | published | hidden | removed`) · `is_featured` (`CHECK is_featured → owner_kind='team'`) · `published_at`.
- Contagens de itens e seguidores **calculadas na leitura** (volume pequeno no beta), contando só itens de `public()`.

**CollectionTranslation** — `collection` (`CASCADE`) · `language` · `is_original` · `title` · `description` · `ts_config` · `search_vector` (mesma regra dos produtos).

**CollectionItem** — `collection` (`CASCADE`) · `product` (`CASCADE`) · `position` · `note` (até 200) · `is_cover` (até 4 por coleção, no serviço; sem marcação = 4 primeiros por posição) · `added_by` (`SET_NULL`). `UNIQUE(collection, product)`.

**CollectionFollow** — `user` (`CASCADE`) · `collection` (`CASCADE`). `UNIQUE(user, collection)`. **Privado**: só a contagem é pública.

**CollectionSuggestion** (complemento).

### 3.7 engagement
**Favorite** — `user` (`CASCADE`) · `product` (`CASCADE`). `UNIQUE(user, product)`. **Privado**: só contagens agregadas são públicas.

**Recommendation** (D-045, D-058, D-089) — `user` (`CASCADE`) · `product` (`CASCADE`) · `text` (10 a 280) · `language` · `status` (`pending | published | hidden | removed`; contas `new` e `suspect`, ou texto com palavra bloqueada, entram como `pending` e abrem caso `recommendation` na fila) · `published_at`. `UNIQUE(user, product)`. Membros do perfil criador não recomendam o próprio item (serviço). Aparece no item, na aba Recomendações do perfil e no "em alta" de Coleções (D-060).

Complementos (fora do beta): `Vote`, `Review`, `Comment`, `CommentRevision`.

### 3.7a messaging (D-092)
**ContactMessage** — `sender` (`CASCADE`) · `profile` (CreatorProfile, `CASCADE`) · `product` (`SET_NULL`, de onde veio) · `topic` (`question | idea | partnership | problem`) · `text` (10 a 1.000) · `created_at` · `reported_at`. Repassada por e-mail (`Reply-To` = remetente) ao dono ou aos donos e administradores da equipe; apagada em 90 dias, salvo caso aberto (`messaging.clean_up`). Limites: 5 por dia por conta, 1 por criador a cada 24 h; palavras bloqueadas recusam. "Isto é spam" abre caso `message`; recusar cria **MessagingBlock** (`user` único), que impede novas mensagens. `CreatorProfile.contact_by_email` liga ou desliga.

**Conversation** (Parte 2) — `profile` (`CASCADE`) · `starter` (`CASCADE`) · `product` (`SET_NULL`) · `topic` · `created_at` · `last_message_at`. **ConversationMessage** — `conversation` (`CASCADE`) · `author` (`CASCADE`) · `text` (10 a 1.000) · `created_at` · `reported_at`. **ConversationRead** — `conversation` · `user` · `read_at`, `UNIQUE(conversation, user)`. Lado do criador = dono pessoal, ou dono e administradores da equipe. Aviso por e-mail sem o texto, só quando a pessoa já tinha lido tudo antes; até 30 respostas por hora; começar conta no mesmo limite diário das mensagens por e-mail. Denúncia abre caso `message` só com a mensagem denunciada. Guardadas enquanto as contas existirem. `CreatorProfile.contact_on_site` liga ou desliga.

### 3.8 moderation
**ModerationCase** — `target_type` · `target_id` (bigint) · `kind` (`publication | revision | claim | report | correction | removal | dispute | collection | recommendation | message`) · `priority` (`security=1 | rights=2 | spam=3 | other=4`) · `status` (§4.3) · `due_at` (prazo, RF-PUB-05) · `assigned_to_id` · `checks` (JSONB, RF-MOD-02) · `decision` (`approve | reject | hide | quarantine | remove | merge`) · `decision_reason` (enum com textos nos 3 idiomas) · `decision_note` · `decided_by_id` · `decided_at` · `appeal_of` (FK self; recurso = novo caso apontando para o original, no máximo 1).
- **Agrupamento:** único parcial `(target_type, target_id, kind) WHERE status IN ('open','in_progress','waiting')`. Nova denúncia sobre o mesmo alvo entra no caso aberto.
- Índice `(status, priority, created_at)` (Caixa de entrada, D-050).

**Report** — `case` (`CASCADE`) · `reporter_id` (bigint, nulo sem conta) · `contact_email` (pedidos sem conta; apagado 90 dias após o encerramento) · `kind` (`report | correction | removal_request`) · `reason` (enum) · `text` · `payload` (JSONB) · `reporter_weight`. Único parcial `(case, reporter_id) WHERE reporter_id IS NOT NULL`. Pedidos sobre criações guardam em `payload` o assunto, o link de apoio e o idioma da resposta; um mesmo e-mail não pede duas vezes no mesmo caso. O contato é apagado 90 dias após a resposta, exceto com contestação em andamento (E-F4.2). O limite de um caso aberto por alvo e tipo não vale para contestações, que já são uma por caso.

**Teto de fila (RF-MOD-01):** acima do teto (`FeatureFlag`), novos envios ficam em `Product.status='queued'` e entram em revisão por ordem de chegada.

### 3.9 events
**InteractionEvent** — `id` · `day` · `type` (`product_view | outbound_click | search | recommend | …`, versionado no código) · `target_type` (`product | term`) · `target_id` (bigint; para buscas, número derivado do termo) · `visitor` (pseudônimo do dia, sem IP) · `props` (JSONB). `UNIQUE(visitor, type, target_type, target_id, day)`. No beta a chave é só `id`; a PK composta `(id, day)` entra se e quando a tabela for particionada por mês.
**DaySecret** — `day` (único) · `value`: chave aleatória do dia usada no pseudônimo; apagada quando o dia acaba, para que ninguém refaça o pseudônimo.
- Termo de busca gravado normalizado e **saneado** (e-mails, telefones e sequências numéricas longas substituídos), até 100 caracteres.
- Retenção dos eventos brutos: 13 meses (`06-seguranca.md`), apagados por job; agregados mantidos.
- Favoritos **não** são contados por evento: vêm do estado de `Favorite`.

**ProductDailyStats** — `product_id` (bigint) · `day` · `views` · `outbound_clicks` · `favorites` · `recommendations`. `UNIQUE(product_id, day)`. Única fonte das vitrines e do painel do criador (RF-EVT-03).

### 3.10 discovery
**ShelfResult** — `shelf` (`launches | team_picks | weekly_discoveries | trending_recommendations | …`) · `scope` · `day` · `target_type` · `ids` (JSONB) · `rule_version` · `seed`. `UNIQUE(shelf, scope, day)`. A leitura sempre filtra os IDs por `public()` (item removido some na hora). "Semelhantes" e "Mais na categoria" são calculados na leitura.

### 3.11 notifications e audit
**EmailOutbox** — `user_id` · `to_address` · `template` · `language` · `context` (JSONB, só IDs e textos do sistema) · `status` (`queued | sent | failed`) · `provider_message_id` · `sent_at`. Linhas enviadas apagadas após 90 dias. Usado também no aviso aos administradores (D-061).

**ContactOptOut** — `channel` (ex.: `github:<owner_id>` ou domínio) · `created_at`.

**AuditLog** (somente inserção) — `actor_id` (bigint, **sem FK**; nulo = sistema) · `action` · `target_type` · `target_id` · `data` (JSONB **só com nomes de campos alterados, IDs e motivos**; nenhum texto livre ou dado pessoal) · `created_at`. Gatilho no banco bloqueia `UPDATE`, `DELETE` e `TRUNCATE`. Base legal: obrigação de segurança e defesa em processos; retenção de 5 anos (confirmar no E-F1.3).

## 4. Máquinas de estado

### 4.1 Product.status
```
draft ──enviar──▶ [queued] ──▶ in_review ──aprovar──▶ published ──ocultar/quarentena──▶ hidden ──▶ published | removed
  ▲                                │                      │
  └────────── rejected ◀───────────┘                      └──remover──▶ removed (registro mínimo)
```
- `draft` só é visível ao autor (D-049); limite de rascunhos por conta. `queued` só existe com a fila acima do teto.
- Toda transição passa por `catalog.services` e grava `AuditLog`. Item `published` editado gera `ProductRevision`.

### 4.2 Claim.status e Product.claim_status
`Claim`: `verifying → in_review → approved | rejected`; `withdrawn` antes da decisão. `approved` pode ser contestado (complemento). Espelha "Etapas com status" (D-050).

| Fato | `Product.claim_status` |
|---|---|
| Sem pedido aprovado nem em andamento | `unclaimed` |
| Existe `Claim` em `verifying` ou `in_review` | `pending` |
| Existe `Claim` `approved` | `claimed` |
| Existe `ClaimDispute` `open` (complemento) | `disputed` |

Só o serviço de `claims` grava esse campo, dentro da mesma transação da mudança do pedido.

### 4.3 ModerationCase.status
`open → in_progress → decided → closed`; `waiting` = aguardando quem pediu. Recurso abre um caso novo com `appeal_of`.

### 4.4 Collection e Recommendation
Coleções: `draft → published ⇄ hidden → removed`. Recomendações: `pending → published ⇄ hidden → removed`.

## 5. Rastreabilidade: requisitos → modelos
| Requisito | Modelos / serviços |
|---|---|
| RF-ID-01 | allauth (Google, GitHub, link mágico) + `User` |
| RF-ID-02 | `CreatorProfile(kind=personal)` + passo de boas-vindas (D-057) |
| RF-ID-03 | `CreatorProfile`, `CreatorMembership`, `DomainVerification`, `HandleRedirect`; portfólio = `public()` por `creator` |
| RF-ID-04 | `User.level` + job |
| RF-ID-05 | `Group` + MFA |
| RF-ID-06 | §6 (exportação e anonimização) |
| RF-ID-07 | `Product.is_profile_featured` |
| RF-PUB-01 | `publication_mode`; prova oficial reutiliza `Claim.method` |
| RF-PUB-02 | colunas de proveniência + `distribution_mode` + `ProductRevision` + `OwnershipHistory` |
| RF-PUB-03 | `Product`, `ProductTranslation`, `ProductMedia`, `DistributionLink`, taxonomias |
| RF-PUB-04 | `claim_status` + ações que abrem `Report`/`Claim` |
| RF-PUB-05 | `Report` (`correction`/`removal_request`, `contact_email`) + `ModerationCase.due_at` |
| RF-PUB-06 | únicos parciais por URL normalizada e repositório; `official_domain` como sinal; `decision=merge` |
| RF-CLM-01/02 | `Claim` (decisão humana, D-061), `ClaimDispute`, `transfer_admin()`, `merge_profiles()`, `OwnershipHistory` |
| RF-CLM-03 | `creator_invited_at`, `EmailOutbox`, `ContactOptOut` |
| RF-CLS-01…03 | `CreatorProfile.classification`; filtro e prioridade em `discovery` |
| RF-IMP-01…03 | `SourceSnapshot`, adaptador GitHub, job |
| RF-CAT-01 | `Product` + `ShelfResult` + semelhantes na leitura |
| RF-CAT-02/07 | `format`, `Category`, `Need`, `Tag` + traduções |
| RF-CAT-03/09 | colunas Tri, `price_from`, arrays, `format_attrs` |
| RF-CAT-04 | `DistributionLink` (`is_public`) + `/go/<slug>` |
| RF-CAT-05/06 | `kind=reference`, `Alternative` (complemento) |
| RF-BUS-01…03 | `search_vector` (produto e coleção), trigramas; aba Pessoas com a regra dos 20 (D-057) |
| RF-BUS-04 | leitura de atributos |
| RF-COL-01/02 | `Collection*`, `CollectionFollow`; permissão de criação (D-059) |
| RF-COL-03 | `CollectionSuggestion` (complemento) |
| RF-COM-01 | `Favorite` (privado) |
| RF-COM-02…05 | complementos: `Vote`, `Review`, `Comment`, `CommentRevision`, `FeatureFlag` |
| RF-COM-06 | `Report` + `ModerationCase` agrupado e ponderado |
| RF-COM-07 | calculada (sem tabela no início) |
| RF-COM-09 | `Recommendation` |
| RF-MOD-01…03 | `ModerationCase`, `Report`, `queued`, checagens em job |
| RF-MOD-04 | tradução interna sob demanda, não gravada |
| RF-MOD-05 | Django admin + `FeatureFlag` |
| RF-MOD-06 | `AuditLog` |
| RF-MOD-07 | consultas sobre `ModerationCase` e `InteractionEvent` |
| RF-VIT-01/02 | `ShelfResult` + `ProductDailyStats` |
| RF-EVT-01…03 | `InteractionEvent`, `ProductDailyStats` |

Evolução (E), sem tabela agora: releases, arquivos e pedidos, pagamentos e planos, GitHub App, outras fontes, agente de curadoria, encomendas (D-043).

## 6. Exclusão de conta (RF-ID-06, D-062)
Executada por um serviço em uma transação. Exportação (JSON) disponível antes.

| Dado | Ação |
|---|---|
| `User` | e-mail trocado por valor aleatório, `anonymized_at` preenchido, login impossível |
| Tabelas do allauth (`SocialAccount` com `extra_data`, `EmailAddress`, MFA) | apagadas |
| Perfil `personal` | `display_name` = "Conta excluída", bio/avatar/links/país apagados (e arquivos do armazenamento), `status=anonymized`, `personal_user` nulo, handle liberado após 90 dias via `HandleRedirect` removido |
| Criações (`Product.creator` = esse perfil) | **viram páginas comunitárias sem dono**: passam para um perfil `unclaimed` novo e neutro (nome do projeto), `managed_by` nulo, `claim_status=unclaimed`, `OwnershipHistory(reason=account_deleted)` |
| `Recommendation` | mantidas sem autor identificável ("pessoa que excluiu a conta"); texto mantido (conteúdo público já publicado). Alternativa a confirmar no E-F1.3 |
| `Favorite`, `CollectionFollow`, `CreatorMembership`, `TeamInvite`, `DomainVerification` do perfil pessoal | apagados |
| Equipe de quem era `owner` | passa ao administrador mais antigo (avisado por e-mail); sem administrador, é encerrada e as criações publicadas viram páginas da comunidade |
| `Report.text`, `ProductRevision.payload`, `Claim.proof` do usuário | apagados ou esvaziados; registro mínimo mantido |
| `EmailOutbox` | linhas da pessoa apagadas |
| `AuditLog` | mantido (só IDs, sem dado pessoal) |

## 7. Dados fictícios e conta real do dono (D-063)
- Os criadores e itens de exemplo existem **só no ambiente de desenvolvimento e nos testes**, carregados pelo comando `seed_demo` (que se recusa a rodar fora do desenvolvimento). Para "excluir", basta recriar o banco local. Não há coluna `is_demo` nem dado de exemplo no beta.
- **Conta e projeto do dono** entram pelo fluxo real (login, depois Publicar) e testam o caminho completo. O papel `admin` é dado por um comando de terminal rodado pelo dono.

### 7.1 Caso real: OmniMarket
`https://omarketapp.pythonanywhere.com/`: marketplace de ofertas e demandas com feed social ("Marketplace de oportunidades"). Leitura pública; publicar exige conta; interface PT/EN/ES. Lido em 2026-12-18 sem login.

| Campo | Valor |
|---|---|
| `format` / `kind` / `publication_mode` | `software` / `project` / `official` |
| Prova | meta tag ou arquivo no site; DNS TXT não serve (subdomínio do PythonAnywhere) |
| Repositório | `github.com/CesarSun/O-Market`, **privado** (API pública responde 404, 2026-12-19; confirmado pelo dono): sem importação; `DistributionLink(kind=repository, is_public=false)`; sem `repository_key` no beta |
| `official_url_normalized` | `omarketapp.pythonanywhere.com` |
| `official_domain` | registrável pela Public Suffix List; só sinal |
| `runs_in_browser` / `needs_install` / `needs_signup` | `yes` / `no` / `yes` (participar exige conta; ler é livre) |
| `content_languages` | `pt-BR`, `en`, `es` |
| `stage` / `price_model` | `launched` / a informar pelo dono |

## 8. Revisão
- **Revisão independente (2026-12-19):** 4 críticos, 9 importantes, 8 menores. Rev. 2 corrige: ciclos `creators↔catalog` e `identity↔creators` (destaque em `catalog`, perfil criado por sinal); duplicidade por URL normalizada só entre itens enviados; modelo de perfil (`kind`, `personal_user`, sem perfil criado no pedido, decisão de união pelo administrador); privacidade do perfil público; exclusão de conta e `on_delete`; log de auditoria sem FK e sem dado pessoal; concorrência na reivindicação; agrupamento de casos; `tsvector` com `unaccent`; dependências; menores (faixa de preço, modalidade de distribuição, `docs`, fila, convite, duplicações, contagens, autorrecomendação, retenção, saneamento da busca, PK de eventos, redirecionamento de handle, reservados, tokens). Cortadas do beta: `CollectionDailyStats`, vitrine de coleções em alta, revalidação periódica de domínio e as tabelas de complemento.
- Respostas do dono à revisão: D-061 a D-064.
- Riscos que permanecem: (1) `format_attrs` exige validação forte; (2) alvos genéricos sem FK dependem de um job de verificação de integridade; (3) retenções (90 dias, 13 meses, 5 anos) a confirmar no E-F1.3.
