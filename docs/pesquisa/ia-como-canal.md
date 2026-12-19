# Pesquisa — IA como canal (busca generativa, assistentes, API e MCP)

> Pesquisa para **planejamento futuro**. Nada aqui é decisão: as propostas dependem de aprovação (`.ia/decisoes.md`). Não amplia o núcleo do beta fechado.
> Coleta: 2026-12-15. Marcação: [F] verificado em fonte oficial (URL na seção Fontes) · [H] hipótese/inferência · [?] não verificado. Falha de acesso não prova inexistência.

## 1. Resumo

- **Não há "otimização para IA" oficial separada do SEO.** O Google afirma que AI Overviews/AI Mode usam os mesmos sistemas de ranking da Busca; não exige llms.txt, marcação especial nem "chunking" [F G2]. O que dá resultado é o básico bem feito: páginas indexáveis, HTML renderizado no servidor, conteúdo original e verificável, dados estruturados corretos, sitemap e datas reais de atualização.
- **Treino ≠ busca/citação.** Os principais fornecedores separam agentes de treino (GPTBot, ClaudeBot, Google-Extended) de agentes de busca/citação (OAI-SearchBot, Claude-SearchBot, PerplexityBot) e de buscas sob demanda do usuário (ChatGPT-User, Claude-User, Perplexity-User) [F O1, A1, P1]. É possível bloquear treino e continuar citável.
- **Controles estão mudando agora:** padrão IETF (AIPREF) de preferência de treino em robots.txt — Anthropic já honra (30/10/2026); Google planeja `__usage_ai-training` no início de 2027; Bing troca NOARCHIVE/NOCACHE por "AI Training"/"AI Grounding" a partir de 01/02/2027 [F A1, G4, B2]. Revisar a política na fundação técnica.
- **llms.txt:** sem suporte declarado por Google Search, OpenAI ou Anthropic como sinal de rastreamento; adoção baixa [?/H — fontes secundárias]. Custo baixo, benefício não comprovado → opcional, fase de evolução.
- **API pública e MCP** são canais de distribuição com custo e risco reais (raspagem, abuso, injeção de prompt). Começar **somente leitura**, dados públicos do catálogo, com chave, cota e licença explícita.
- **Assistente interno**: busca híbrida (FTS do Postgres + pgvector) cobre a maior parte do valor; LLM generativo só com gatilho de uso comprovado.

## 2. Crawlers e agentes (estado em 2026-12-15)

| Agente (token) | Operador | Finalidade | Respeita robots.txt? | Efeito de bloquear | Marca |
|---|---|---|---|---|---|
| Googlebot | Google | Índice da Busca (inclui AI Overviews/AI Mode) | Sim | Some da Busca inteira | [F G1] |
| Google-Extended (só token, sem UA próprio) | Google | Treino e *grounding* do Gemini app e IA comercial fora da Busca | Sim (registrado pelos crawlers do Google) | Não afeta ranking nem inclusão na Busca | [F G3, G4] |
| Controle "Search generative AI" (Search Console) | Google | Grounding/exibição em AI Overviews e AI Mode | — (configuração) | Sai dos recursos de IA da Busca; não é sinal de ranking | [F G3] |
| Bingbot | Microsoft | Índice Bing, Copilot e parceiros | Sim | Some do Bing/Copilot | [F B1] |
| OAI-SearchBot | OpenAI | Aparecer na busca do ChatGPT | Sim (~24 h para efeito) | Sai das respostas de busca (pode sobrar link navegacional) | [F O1] |
| GPTBot | OpenAI | Treino de modelos | Sim | Sinaliza exclusão do treino | [F O1] |
| ChatGPT-User | OpenAI | Visita iniciada pelo usuário / GPT Actions | **Pode não se aplicar** | Não controla inclusão em busca | [F O1] |
| ClaudeBot | Anthropic | Coleta que pode ir para treino; aceita `Crawl-delay` | Sim | Exclui conteúdo futuro do treino | [F A1] |
| Claude-SearchBot | Anthropic | Índice de busca do Claude | Sim | Reduz visibilidade em buscas | [F A1] |
| Claude-User | Anthropic | Busca sob demanda do usuário | Sim | Para recuperação a pedido do usuário | [F A1] |
| PerplexityBot | Perplexity | Indexar e linkar em resultados; declara não treinar modelos fundacionais | Sim | Sai dos resultados | [F P1] |
| Perplexity-User | Perplexity | Visita a pedido do usuário | **Geralmente ignora** | Só bloqueio por WAF/IP | [F P1] |
| OAI-AdsBot | OpenAI | Verificar páginas de anúncio no ChatGPT | n/a | Irrelevante sem anúncios | [F O1] |

Listas de IP publicadas: OpenAI (`openai.com/searchbot.json`, `gptbot.json`, `chatgpt-user.json`), Anthropic (`claude.com/crawling/bots.json`) [F O1, A1]. Anthropic diz que bloqueio por IP não é opt-out confiável [F A1].

### Controles disponíveis

| Controle | Onde | Para quê | Observação |
|---|---|---|---|
| `robots.txt` por user-agent | raiz de cada (sub)domínio | Separar treino de busca | Base de tudo; versionar o arquivo |
| Token AIPREF (`__usage_ai-training`) | robots.txt | Opt-out de treino compartilhado | Google: início de 2027; Anthropic já honra [F G4, A1]; sintaxe final [?] |
| `noindex`, `nosnippet`, `max-snippet`, `data-nosnippet` | meta / `X-Robots-Tag` | Tirar páginas/trechos da Busca e de AI Overviews | [F G3] — útil para dados de criadores em páginas públicas |
| AI Training / AI Grounding (Bing) | robots.txt (treino) / página (grounding) | Substitui NOARCHIVE/NOCACHE | Vigência 01/02/2027 [F B2] |
| WAF / rate limit / CDN bot management | borda | Agentes que ignoram robots.txt e raspadores | Necessário para *-User e bots não declarados |

**Política proposta (fundação) [H]:** permitir Googlebot, Bingbot, OAI-SearchBot, Claude-SearchBot, Claude-User, PerplexityBot; decidir treino (GPTBot, ClaudeBot, Google-Extended, AIPREF) com o dono — ver D-futura 1; bloquear áreas privadas/transacionais (`/conta/`, `/checkout/`, `/admin/`, busca interna com parâmetros) para todos; rate limit na borda.

## 3. Práticas recomendadas por fase

### Fundação (no núcleo, custo ~zero — entra junto com o HTML do servidor)
- **HTML renderizado no servidor**, URL canônica estável por projeto/idioma, `hreflang` en/pt-BR/es, `rel=canonical` [F G2 — "estrutura técnica limpa"].
- **robots.txt** com a política acima + **sitemap XML** (com `lastmod` real, apenas URLs indexáveis) [F G2].
- **Dados estruturados JSON-LD** gerados do mesmo modelo de dados (nunca divergentes do visível):
  - Página de projeto: `SoftwareApplication` (ou `Product` para itens não-software) com `name`, `applicationCategory`, `operatingSystem`, `offers` (preço; `0` se grátis). Rich result exige `offers.price` **e** `aggregateRating` ou `review` [F G5] — sem avaliações, marcar mesmo assim (ajuda a interpretação), sem esperar rich result.
  - `BreadcrumbList` em todas as páginas de catálogo; `ItemList` em listas/categorias/rankings; `Organization` (VibeGalaxy) na home; `ProfilePage` + `Person`/`Organization` para criadores [?: regras específicas de ProfilePage não conferidas nesta coleta].
  - **Avaliações**: só de usuários reais, visíveis na página, sobre um item específico, com nome do autor; incentivo só se divulgado; **não agregar notas de outros sites** [F G6]. A VibeGalaxy **não** deve marcar avaliações sobre si mesma (`Organization`) — é autosservida e inelegível [F G6]. Avaliações de projetos de terceiros feitas por usuários da plataforma são o caso suportado [H, consistente com G6].
- **Datas verificáveis**: "publicado em" e "atualizado em" visíveis e em `datePublished`/`dateModified`; só mudar `dateModified` em mudança substantiva [H].
- **Fatos verificáveis no card do projeto**: preço, licença, plataformas, link oficial, data da última versão, criador verificado — conteúdo "não commodity" que assistentes conseguem citar [F G2 recomenda conteúdo original e preciso].
- Cadastro em **Google Search Console** e **Bing Webmaster Tools** (sem custo).

### Complementos (após beta, quando houver volume de catálogo)
- **IndexNow** para notificar Bing e outros participantes a cada criação/alteração/remoção (lote até 10.000 URLs, chave em arquivo `.txt`) [F I1]; Google não consta como participante [?].
- Páginas de **comparação** geradas de dados estruturados (projeto A × B, "alternativas a X") com data de atualização e critérios explícitos; evitar páginas finas em massa (risco de spam) [H].
- Relatórios de IA: Google "Generative AI performance"/Insights no Search Console [F G2]; Bing "AI Performance" (citações, consultas de grounding; sem cliques) [F B3].
- `llms.txt` opcional e barato, sem expectativa de efeito [H].

### Evolução (por gatilho; ver seções 5–7)
- API pública somente leitura → servidor MCP somente leitura → assistente interno com busca híbrida → RAG generativo.
- Avaliar monetização de acesso de crawlers (Cloudflare) só se custo de rastreamento ficar relevante.

## 4. Riscos e controles

| Risco | Controle proposto | Fase |
|---|---|---|
| Raspagem abusiva/custo de banda e CPU por bots de IA | Cache de página na CDN; rate limit por IP/ASN/UA; `Crawl-delay` (ClaudeBot aceita) [F A1]; WAF para UAs que ignoram robots.txt (Perplexity-User, ChatGPT-User podem não respeitar) [F O1, P1]; verificar IPs publicados antes de liberar | Fundação (básico) |
| UA falsificado ("Googlebot" falso) | Validar por lista de IPs/DNS reverso do operador [F O1, A1] | Fundação |
| Monetizar/controlar acesso | Cloudflare AI Crawl Control; *pay per crawl* em **beta fechado** na doc (atualizada 28/07/2026); imprensa relata rebatismo para "Pay Per Use" [? — divergência doc × imprensa] | Evolução |
| Licenciamento: textos, imagens e capturas enviados por criadores | Termos de uso com licença **não exclusiva** à plataforma para exibir, indexar, gerar dados estruturados, expor via API/MCP e permitir citação por buscadores; decisão explícita (e talvez opt-out por criador) sobre **treino de IA de terceiros**; a plataforma só pode sublicenciar o que os termos cobrirem [H — validar com jurídico] | Antes da API |
| Conteúdo de terceiros (logos, marcas, descrições copiadas) | Exigir que o criador declare direitos; canal de remoção; não exportar mídia na API inicialmente [H] | Fundação (termos) |
| Privacidade/LGPD de criadores | Expor apenas dados de perfil públicos e opcionais; e-mail, documentos, dados fiscais e de pagamento **nunca** em páginas, JSON-LD, API ou MCP; `noindex` para perfis que pedirem; ver `docs/06-seguranca.md` [H] | Fundação |
| Spam comunitário e manipulação de avaliações (agora amplificados por citação em IA) | Moderação, conta verificada para avaliar, limitação por conta, divulgação de incentivo [F G6], `rel=ugc nofollow` em links de usuários [?: não reconferido nesta coleta] | Fundação |
| Injeção de prompt via descrições de projetos (texto de terceiros lido por LLMs) | Tratar todo texto de usuário como dado não confiável no assistente e no MCP; sanitizar; nunca dar ferramentas de escrita ao modelo que lê conteúdo comunitário [F M3 — princípio "tool safety"; H para aplicação] | Evolução |

## 5. API pública (proposta)

- **Primeiro escopo [H]:** somente leitura de dados **já públicos**: listar/buscar projetos (filtros: categoria, idioma, preço, plataforma), detalhe do projeto, categorias, rankings publicados. Sem dados de usuários finais, sem compras, sem escrita.
- **Controle de uso:** chave por conta (registro com e-mail verificado) · cotas diária/mensal por plano · rate limit por chave e por IP (token bucket; HTTP 429 + `Retry-After`) · paginação obrigatória com limite máximo · respostas cacheáveis (ETag) · versão no caminho (`/v1/`) · revogação de chaves · logs de uso [H — práticas usuais, não norma].
- **Termos e licença dos dados:** termos de API próprios; licença do conjunto de dados (proposta: uso permitido para busca/comparação/citação com **atribuição obrigatória** e link para a página do projeto; proibido revender o catálogo em massa, treinar modelos sem acordo, e reconstruir diretório concorrente) [H]. Escolher licença padrão (ex.: CC BY para metadados factuais) só após D-futura 3.
- **Custos/abusos:** custo dominado por consultas de busca e banda; mitigar com cache na CDN e limites baixos no plano gratuito. Abusos esperados: raspagem total via paginação, rotação de chaves, uso para spam de comparação [H].
- **Gatilho para abrir:** pedidos reais de integração (parceiros, criadores, agregadores) ou consumo observado de raspagem que valha canalizar [H].

## 6. MCP (Model Context Protocol)

**Estado [F M1, M2, M3]:** versão da especificação **2026-07-28**. JSON-RPC 2.0; protocolo **sem estado** (sem sessão de protocolo; versão e capacidades em `_meta` de cada requisição; descoberta via `server/discover`); transportes padrão **stdio** e **Streamable HTTP** (cada mensagem um POST a um endpoint; resposta JSON ou SSE por requisição). Autorização opcional; quando usada em HTTP: OAuth 2.1, servidor MCP como *resource server*, **Protected Resource Metadata (RFC 9728) obrigatório**, Resource Indicators (RFC 8707) obrigatórios no cliente, validação de audiência do token; registro de cliente preferencial por **Client ID Metadata Documents**; Dynamic Client Registration **depreciado**. Extensões opcionais: Tasks, Skills over MCP, MCP Apps.

**Registro:** MCP Registry oficial (`registry.modelcontextprotocol.io`) lançado em *preview* em 08/09/2025, com grupo de trabalho próprio (charter 08/04/2026) [F M4]; estabilidade/GA em dez/2026 [?].

**Riscos documentados [F M3]:** confused deputy (proxies OAuth), token passthrough (proibido), SSRF na descoberta OAuth, sequestro de *handles* de estado, URLs de autorização maliciosas, escopos excessivos. Risco específico do catálogo [H]: **injeção de prompt indireta** — descrições de projetos escritas por terceiros chegam ao modelo do cliente; o servidor não controla o cliente, mas deve marcar campos como conteúdo de usuário e não incluir instruções.

**Desenho proposto — servidor MCP somente leitura [H]:**
- Ferramentas: `search_projects(query, filtros, idioma)`, `get_project(id)`, `list_categories()`, `compare_projects(ids[≤4])` — todas leitura, mesmos dados da API v1 (o MCP é uma fachada da API, não acesso ao banco).
- Sem estado; sem autenticação no nível anônimo com limites baixos; nível com OAuth (escopo mínimo `catalog:read`) para cotas maiores.
- Respostas com URL canônica, data de atualização e atribuição em cada item; texto de usuário em campos separados e truncados.
- Publicar no registro oficial só após estabilizar a API.
- **Gatilho:** API v1 estável + demanda de clientes MCP (Claude, ChatGPT, IDEs) observada [H].

## 7. Assistente interno e busca em linguagem natural

| Etapa | Abordagem | Custo aproximado | Gatilho |
|---|---|---|---|
| 0 | FTS do Postgres (`tsvector` por idioma: english/portuguese/spanish) + filtros facetados | Zero adicional | Fundação |
| 1 | Busca híbrida: FTS + embeddings (pgvector) com fusão de ranking (RRF) | Embeddings do catálogo: centavos a poucos dólares por reindexação completa para dezenas de milhares de itens [? — conferir preço vigente]; pgvector exige extensão no Postgres gerenciado [?] | Buscas sem resultado/baixa conversão medidas |
| 2 | Reranking (cross-encoder ou API de rerank) nos top-50 | Baixo por consulta [?] | Qualidade da etapa 1 insuficiente |
| 3 | Assistente RAG (LLM responde citando projetos do catálogo, com links) | Modelos pequenos: fração de centavo por resposta curta; modelos grandes: ordem de centavos [? — conferir páginas oficiais de preço no momento] | Volume de consultas em linguagem natural e orçamento aprovado |

Proteções [H]: limite por sessão/IP/conta; cache de consultas frequentes; teto de gasto mensal com corte automático para busca não generativa; respostas sempre ancoradas no catálogo com links (sem "inventar" projetos); não enviar dados pessoais ao provedor; conteúdo de usuário tratado como não confiável no prompt; registrar consultas de forma anonimizada (LGPD — ver `docs/06-seguranca.md`).

## 8. Aquisição vinda de IA e métricas

Nada garante citação; tratar como canal experimental [F G2 — mesmos sistemas de ranking, sem atalho].

| Métrica | Como medir | Marca |
|---|---|---|
| Tráfego de referência de assistentes | Referrer `chatgpt.com`, `perplexity.ai`, `claude.ai`, `copilot.microsoft.com`, `gemini.google.com` em analytics/logs; ChatGPT costuma anexar `utm_source=chatgpt.com` | [? — comportamento não oficial/variável] |
| Impressões/cliques de AI Overviews e AI Mode | Search Console: relatório de IA generativa e Insights | [F G2] |
| Citações no Copilot/Bing | Bing Webmaster Tools — AI Performance (citações, consultas de grounding; sem cliques) | [F B3] |
| Visitas de crawlers por agente | Logs da CDN/servidor por UA verificado (volume, bytes, páginas) — base para custo e para decidir bloqueios | [H] |
| Conversão | Cadastros, cliques em "visitar projeto", compras por origem | [H] |
| Uso de API/MCP | Chaves ativas, chamadas, 429, origem | [H] |

UTM nos links que a própria VibeGalaxy controla (API, MCP, feeds): `utm_source=vibegalaxy-api` etc. — o tráfego de assistentes para a VibeGalaxy não carrega UTM controlado por nós [H].

## 9. Decisões futuras (a levar ao dono — nenhuma aprovada)

1. Política de treino de IA: permitir ou bloquear GPTBot/ClaudeBot/Google-Extended/AIPREF (busca e citação permanecem liberadas).
2. Política para agentes que ignoram robots.txt (Perplexity-User, ChatGPT-User): permitir com rate limit ou bloquear por WAF.
3. Licença dos dados do catálogo e cláusulas de termos para criadores (exibição, API, MCP, treino de terceiros, opt-out).
4. Quais campos do perfil de criador são públicos/indexáveis.
5. Abertura da API pública (escopo v1, planos, cotas, atribuição).
6. Servidor MCP somente leitura e publicação no registro.
7. Adoção de busca híbrida (pgvector) e, depois, assistente RAG com teto de gasto.
8. Uso de Cloudflare AI Crawl Control / cobrança por rastreamento (depende de provedor de CDN em `docs/04-arquitetura.md`).
9. Publicar ou não `llms.txt`.

## 10. Fontes (acesso em 2026-12-15) e limitações

| Id | Fonte | Observação |
|---|---|---|
| G1 | https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers | Sem data visível; menciona `__usage_ai-training` no início de 2027 |
| G2 | https://developers.google.com/search/docs/appearance/ai-features | Sem otimização especial; sem llms.txt; relatórios no Search Console |
| G3 | https://developers.google.com/search/docs/fundamentals/gen-ai-controls | Controle de IA generativa no Search Console, Google-Extended, nosnippet |
| G4 | https://developers.google.com/search/blog/2026/10/ai-training-control e https://developers.google.com/crawling/docs/google-extended | Via resultado de busca; não aberto integralmente |
| G5 | https://developers.google.com/search/docs/appearance/structured-data/software-app | Propriedades obrigatórias |
| G6 | https://developers.google.com/search/docs/appearance/structured-data/review-snippet | Avaliações autosservidas e diretrizes |
| B1 | https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a | Via busca; guia antigo (NOARCHIVE/NOCACHE) |
| B2 | https://blogs.bing.com/search/2026/10/your-content-your-choice-clearer-preferences-for-training-and-grounding/ e https://www.bing.com/webmasters/help/new-ai-preferences-2t1cc16d | Via busca; datas 01/02/2027 e 01/03/2027 |
| B3 | https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview | Via busca; atualização de jun/2026 só pelo título |
| O1 | https://developers.openai.com/api/docs/bots | Sem data visível |
| A1 | https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler | Datado 04/11/2026; AIPREF honrado desde 30/10/2026 |
| P1 | https://docs.perplexity.ai/guides/bots | |
| I1 | https://www.indexnow.org/documentation | Não lista mecanismos participantes |
| M1 | https://modelcontextprotocol.io/specification/latest | Versão 2026-07-28 |
| M2 | https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization e …/basic/transports | |
| M3 | https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices | |
| M4 | https://blog.modelcontextprotocol.io/posts/2025-09-08-mcp-registry-preview/ | Via busca; status atual [?] |
| C1 | https://developers.cloudflare.com/ai-crawl-control/features/pay-per-crawl/what-is-pay-per-crawl/ | Via busca: beta fechado (doc de 28/07/2026) |

**Limitações:** páginas lidas por ferramenta de extração (resumos), não por leitura integral; várias sem data de atualização; posições sobre llms.txt vêm de imprensa especializada (Search Engine Roundtable, Ahrefs, Search Engine Journal), não de documentação oficial; preços de modelos e de embeddings não foram consultados (claramente [?]); regras de ProfilePage, `rel=ugc` e participantes do IndexNow não reconferidas; não houve consulta jurídica sobre licenciamento. Revalidar antes de cada decisão — este tema muda em meses.
