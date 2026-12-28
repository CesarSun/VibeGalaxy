# 02 · Requisitos

> Fonte única de requisitos. Consolidado em 2026-12-15 a partir das decisões D-003 e D-021…D-031. Funcionalidades e telas seguem decisão conjunta (D-020); critérios de aceite detalhados por bloco em `07-roadmap.md`.
> **Etapa:** N = núcleo (beta fechado) · C = complementos (antes da abertura pública) · E = evolução posterior. **Cx/Rs** complexidade/risco: A alta · M média · B baixa.
> Atributos "desconhecido/não aplicável" são valores válidos em todos os campos opcionais.

## 1. Identidade e contas (ID)
| ID | Requisito | Regras essenciais | Etapa | Cx | Rs |
|---|---|---|---|---|---|
| RF-ID-01 | Cadastro e autenticação | **Núcleo (D-037):** Google, GitHub e e-mail com link mágico; **depois:** passkeys; Apple em avaliação (evolução); verificação de e-mail; desafio anti-bot no cadastro; sessão segura | N / E | M | A |
| RF-ID-02 | Perfil de usuário | Nome, avatar, idioma, país (opcional); **toda conta tem perfil público** (o mesmo do criador, D-057), que mostra só o que a pessoa publicou; sem conteúdo público, fica fora dos buscadores. Acessos e ações diferem entre anônimo e logado (e por nível) | N | B | B |
| RF-ID-03 | Perfil de criador | Pode existir **sem conta** (criador de página comunitária, status não reivindicado) e ter vários membros (Indie Team). Página pública = **portfólio multidisciplinar (D-041)**: bio, links, classificação (§2), todas as criações de todos os formatos (inclusive as hospedadas/vendidas fora: GitHub, Amazon, itch.io, Gumroad, lojas), agrupáveis por formato, reputação; selos **Domínio verificado** e **Conta vinculada** | N | M | M |
| RF-ID-04 | Níveis de conta | Anônimo, Nova, Padrão, Confiável, Suspeita (`03-descoberta.md` §1) governam o que cada conta pode fazer | N | M | A |
| RF-ID-05 | Papéis | Usuário, criador, curador, moderador, admin; super administrador (dono + no máx. 1) acima das exceções (D-071); MFA obrigatório para curador/moderador/admin **antes da abertura pública** (fora do beta, D-072); área de administração no site + ações rápidas no conteúdo (D-074) | N | M | A |
| RF-ID-06 | Direitos do titular | Exportar e excluir a própria conta; anonimização de contribuições públicas | N | M | M |

## 2. Publicação, reivindicação e classificação (PUB, CLM, CLS)
| ID | Requisito | Regras essenciais | Etapa | Cx | Rs |
|---|---|---|---|---|---|
| RF-PUB-01 | Modalidades | **Oficial** (criador/representante — **exige prova de vínculo já no núcleo**: OAuth de dono/admin do repositório, meta tag/DNS no domínio oficial, arquivo no repositório ou análise manual; reutiliza as provas de RF-CLM-01; desde a D-086 a análise manual na revisão basta e as provas automáticas dão o selo Verificado), **Comunitária** (usuário nível Padrão+), **Editorial** (curador); modalidade sempre visível | N | M | M |
| RF-PUB-02 | Proveniência | Registrar separadamente: origem da publicação, autor da publicação, criador do produto, administrador da página, situação da reivindicação, fonte oficial, modalidade de distribuição; histórico de alterações | N | M | M |
| RF-PUB-03 | Ficha do projeto | Nome, slogan, descrição **original**, tipo, categoria, tags, estágio (D-025), idioma original + traduções opcionais, links oficiais (site, repositório, releases, loja), mídia (com origem/autorização), atributos universais (§4) | N | M | M |
| RF-PUB-04 | Página não reivindicada | Faixa visível "Página da comunidade — não administrada pelo criador", ações **Sou o criador**, **Corrigir informação**, **Pedir remoção**; sem monetização | N | B | A |
| RF-PUB-05 | Correção e remoção | Qualquer pessoa solicita; criador comprovado tem prioridade; prazos e motivos registrados; remoção preserva registro interno mínimo | N | M | A |
| RF-PUB-06 | Duplicidades | Detecção por URL de repositório/domínio normalizado e nome; bloqueio na publicação; unificação pela moderação preservando avaliações, comentários e histórico | N (detecção) / C (unificação) | M | M |
| RF-CLM-01 | Reivindicação | Comprovações aceitas: (a) OAuth com conta dona/admin do repositório; (b) meta tag ou DNS TXT no domínio oficial; (c) arquivo no repositório; (d) análise manual com evidência. Resultado: criador vira administrador e a página vira **Oficial** | C | M | A |
| RF-CLM-02 | Contestação de titularidade | Disputa com prazo, congelamento de edições e decisão motivada; histórico de administração imutável | C | M | A |
| RF-CLM-03 | Convite ao criador | Por canal público oficial do projeto, sem spam (1 convite por projeto, opt-out) [⚖ verificar termos dos canais] | C | B | M |
| RF-CLS-01 | Classificação do criador | Solo Developer · Indie Team · Startup · Open Source Community · Established Company; autodeclarada no perfil reivindicado, "pendente" em comunitárias | N | B | M |
| RF-CLS-02 | Critérios objetivos (proposta) | Solo = 1 pessoa responsável; Indie Team = 2–10 pessoas sem controle por grupo empresarial grande; Startup = empresa constituída que se apresenta como tal; Open Source Community = projeto governado por comunidade/fundação; Established Company = marca/produtos estabelecidos, empresa listada ou subsidiária de grupo grande. Revisão pela moderação e contestação pelo criador; **sem faturamento ou investimento como critério absoluto** | N | B | M |
| RF-CLS-03 | Independentes e filtros | **Todos os produtos exibidos por padrão** (D-024); independentes (solo, equipe indie, comunidade de código aberto e "pendente"; startups e empresas estabelecidas não, D-080) **priorizados nas áreas de descoberta** (vitrines, home); filtros por independentes, empresas estabelecidas e demais classificações; **na busca direcionada, relevância prevalece sobre a classificação do criador** | N | B | B |

## 3. Importação e integrações (IMP)
| ID | Requisito | Regras essenciais | Etapa | Cx | Rs |
|---|---|---|---|---|---|
| RF-IMP-01 | Importação assistida GitHub | Colar URL → recuperar metadados permitidos (nome, dono, descrição, linguagem, licença declarada, estrelas, última atualização, último release, site, docs, links de distribuição) → **rascunho** → revisão humana → publicar | N | M | M |
| RF-IMP-02 | Regras de conteúdo importado | Copiar só metadados curtos (nome, dono, linguagem, licença SPDX, estrelas, datas, versão, site, docs) e, no máximo, a descrição curta do repositório **citada com atribuição**; descrição pública da página é original; sem scraping de HTML; imagens só com origem/autorização compatível (`pesquisa/integracoes-e-termos.md`); licença do código ≠ autorização de marca/imagens | N | B | A |
| RF-IMP-03 | Cache e limites | Metadados em cache; atualização periódica em job; respeito a limites e ETag; degradação graciosa; **nenhuma consulta externa por visualização** | N | M | M |
| RF-IMP-04 | Outras fontes | GitLab, Codeberg, Hugging Face, lojas, Steam, itch.io — por adaptador, avaliadas uma a uma (D-022) | E | M | M |
| RF-IMP-05 | Sincronização automática | GitHub App instalado pelo criador (webhooks) em páginas reivindicadas | E | M | M |
| RF-IMP-06 | Agente de curadoria | Sugere projetos para revisão; **nunca publica sozinho**; sem importação em massa | E | M | M |

## 4. Catálogo, busca, comparação e alternativas (CAT, BUS)
| ID | Requisito | Regras essenciais | Etapa | Cx | Rs |
|---|---|---|---|---|---|
| RF-CAT-01 | Página do projeto | Ficha, proveniência, estágio, selos, distribuição conforme RF-CAT-04, semelhantes, mais do criador | N | M | M |
| RF-CAT-02 | Formatos, categorias e tipos | **Formato (D-041):** software/app · planilha/arquivo útil · jogo · livro/guia digital, × categoria × necessidade × tags; nomes e slugs traduzidos; configuração no admin | N | B | B |
| RF-CAT-03 | Atributos universais e de uso | Categoria, plataforma, modelo e faixa de preço, código aberto, uso de IA, idiomas, última atualização, licença, estágio, classificação do criador **+ forma de uso (D-034):** funciona no navegador, necessita instalação, disponível em loja oficial, funciona offline, exige cadastro, exige conhecimento técnico, disponível em dispositivos móveis — todos aceitam desconhecido/não aplicável | N (campos) / C (refino) | M | B |
| RF-CAT-07 | Taxonomia por necessidade | **Lista única no início (D-082).** Necessidades em linguagem do usuário ("Organizar minhas finanças", "Escrever um livro", "Editar fotografias", "Organizar arquivos pessoais", "Melhorar minha produtividade", "Automatizar tarefas", "Aprender programação", "Criar um negócio"…), traduzidas, coexistindo com tipo e categoria técnica; um projeto pode atender várias necessidades; curadas no admin | N | M | B |
| RF-CAT-08 | Indicador de dificuldade (em avaliação) | Só com critério confiável e explicável — proposta: derivado de atributos objetivos (exige conhecimento técnico, necessita instalação, funciona no navegador/loja oficial) + confirmação da comunidade; nunca autodeclarado sozinho | C (se aprovado) | B | M |
| RF-CAT-09 | Atributos por formato | Conjunto pequeno por formato, mesma regra de desconhecido/não aplicável: software (plataformas, loja oficial); planilha/arquivo (aplicativo compatível — Excel, Google Sheets, LibreOffice, Notion…; **contém macros/scripts**); jogo (plataformas, gênero, modo de jogo); livro/guia (idioma, nº de páginas, formato — PDF, EPUB, Kindle, web). Lojas externas típicas por formato no DISTRIBUTION_LINK (Amazon, itch.io, Gumroad, Steam, lojas de apps) | N (campos básicos) / C (refino) | M | M |
| RF-CAT-04 | Distribuição externa | Não reivindicada: página oficial/releases; pago: só loja oficial/autorizada; reivindicada (E): download direto com origem, domínio, plataforma, versão, tamanho, data, checksum e assinatura quando existirem; nunca rotular arquivo como "seguro" | N / E | M | A |
| RF-CAT-05 | Produtos de referência | Produtos de grandes empresas como alvos de "Alternativas a X" (mesmo modelo de projeto, `kind=reference`, sem fluxo comunitário e fora das vitrines); página enxuta; classificação Established Company | C | M | M |
| RF-CAT-06 | Alternativas | Relação "é alternativa a" (sugerida pela comunidade/curadoria, moderada); páginas "Alternativas a <produto>" por idioma, indexáveis com mínimo de itens | C | M | M |
| RF-BUS-01 | Busca | Texto multilíngue tolerante a acento e erro; sugestões | N | M | B |
| RF-BUS-02 | Filtros combináveis | Núcleo: tipo, categoria, plataforma, modelo de preço, código aberto, estágio, classificação do criador. Complementos: demais atributos, nota mínima, idioma. Estado na URL | N / C | M | B |
| RF-BUS-03 | Ordenação | Relevância, recentes, atualizados; Em alta/Mais bem avaliados quando ativos | N / C | B | B |
| RF-BUS-04 | Comparador inicial | Até 4 projetos lado a lado pelos atributos universais e indicadores | C | M | B |

## 5. Comunidade (COM) — indicadores separados (D-030)
| ID | Requisito | Regras essenciais | Etapa | Cx | Rs |
|---|---|---|---|---|---|
| RF-COM-01 | Favoritos | Lista pessoal (funciona como lista de desejos) | N | B | B |
| RF-COM-02 | Votos → Temperatura | 1 voto por conta/projeto com peso por nível; temperatura = tendência recente (ativação progressiva) | C | M | A |
| RF-COM-03 | Avaliações | Nota 1–5 + texto; 1 por conta/projeto; nível Padrão+; criador não exclui avaliações legítimas | C | M | A |
| RF-COM-04 | Comentários | Inclusive em páginas não reivindicadas; respostas com **1 nível**; resposta oficial identificada; limites por hora; contas Nova com **pré-moderação**; histórico de edições visível à moderação; **interruptores** de comentários por página, por idioma e global (operador único) | C | M | A |
| RF-COM-05 | Direito de resposta | Criador responde publicamente após reivindicar (RF-CLM-01); até lá, pedido de correção/remoção (RF-PUB-05) | C | B | M |
| RF-COM-06 | Denúncias | De projetos (N), avaliações, comentários e perfis (C); ocultação provisória só por regra ponderada (nível e histórico de quem denuncia), nunca por contagem bruta | N / C | M | A |
| RF-COM-07 | Reputação | Do criador (separada da nota dos produtos) e do usuário (contribuições aceitas) | C | M | M |
| RF-COM-08 | Contato com criadores (D-092) | **Parte 1:** "Falar com quem fez" no perfil e na criação; mensagem com assunto repassada por e-mail sem mostrar endereços ("Responder" vai direto ao remetente); interruptor por forma de contato; "Isto é spam" leva à fila. **Parte 2:** conversas dentro do VibeGalaxy, só as duas pessoas leem, a equipe vê só o que for denunciado. Fóruns continuam fora do MVP | N | M | M |

## 5A. Coleções, recomendações e perfil (COL) — vindos da F2 (proposta no E-F1.4, 2026-12-18)
Origem: D-045, D-046, D-048, D-050, D-052. Modelos em `04a-esquema-logico.md`.

| ID | Requisito | Regras essenciais | Etapa | Cx | Rs |
|---|---|---|---|---|---|
| RF-COL-01 | Coleções | Listas de itens com nota "por que está aqui" por item, capa em mosaico, filtro por formato e modos de ver Galeria/Lista/Feed/Compacto; **criação por administradores/curadores e, quando existirem, contas pagas (D-059)**; moderadas | N | M | M |
| RF-COL-02 | Seguir coleção | Seguir e deixar de seguir; contagem de seguidores; alimenta "em alta" | N | B | B |
| RF-COL-03 | Sugerir item | Sugestão de item a uma coleção da comunidade; o autor aceita ou recusa | C | B | B |
| RF-COM-09 | Recomendações de itens | "Eu recomendo" + motivo curto (até 280), 1 por conta e item; aparece no item, no perfil e no "em alta" de Coleções; contas novas com pré-moderação | N | M | M |
| RF-ID-07 | Obra em destaque | Criador escolhe uma obra própria para o topo do perfil público (Vitrine + abas) | N | B | B |

## 6. Moderação e administração (MOD)
| ID | Requisito | Regras essenciais | Etapa | Cx | Rs |
|---|---|---|---|---|---|
| RF-MOD-01 | Fila unificada | Publicações, edições, reivindicações, denúncias, correções; prioridade (segurança > direitos > spam > demais); teto de fila com espera de novas submissões | N | M | A |
| RF-MOD-02 | Checagens automáticas | URL ativa, HTTPS, reputação do domínio, duplicidade, termos proibidos; resultado anexado ao caso | N | M | M |
| RF-MOD-03 | Decisões e contestação | Motivos padronizados nos 3 idiomas; uma contestação; quarentena automática em denúncia de segurança | N | M | A |
| RF-MOD-04 | Moderação multilíngue | Tradução automática **interna** de apoio ao moderador (não publicada) | C | B | M |
| RF-MOD-05 | Administração | Usuários, criadores, categorias, tags, atributos, produtos de referência, coleções editoriais, configurações, feature flags, ativação de vitrines | N | M | M |
| RF-MOD-06 | Auditoria | Log append-only de ações administrativas, de moderação, de reivindicação e de titularidade | N | M | A |
| RF-MOD-07 | Indicadores operacionais | Fila, tempo de decisão, denúncias, buscas sem resultado, reivindicações | N (básico) | B | B |

## 7. Descoberta e eventos (VIT, EVT)
| ID | Requisito | Regras essenciais | Etapa | Cx | Rs |
|---|---|---|---|---|---|
| RF-VIT-01 | Vitrines | **Beta fechado (D-036):** Lançamentos, Escolhas da equipe, Descobertas da semana (retrospectiva semanal — D-012), Mais na categoria, Produtos semelhantes — regras simples e limiares anti-vazio; demais vitrines nos complementos com ativação progressiva (`03-descoberta.md` §0); fórmulas de ranking dependem de D-007 | N / C | M | M |
| RF-VIT-02 | Transparência | Critério de cada vitrine visível; página "Como funcionam os rankings"; editorial e patrocinado rotulados | C | B | M |
| RF-EVT-01 | Eventos mínimos | `product_view`, `outbound_click`, `search`, `favorite` (N); `vote`, `review` (C) — deduplicados, sem IP bruto | N / C | M | M |
| RF-EVT-02 | Agregação diária | Calcula indicadores e grava a lista do dia de cada vitrine com a versão da regra | C | M | M |
| RF-EVT-03 | Métricas do criador | Visualizações, cliques de saída, favoritos (e, com os complementos, votos e avaliações) no painel do criador (TELA-25) | C (proposta) | B | B |

## 8. Evolução (E) — registradas, sem compromisso de escopo
Incubadora ("Tenho uma ideia" / "Preciso de uma solução", interesse, sugestões, testes, conexão consumidor–criador) · Feed de descobertas · Desafios · Seguidores · Listas pessoais (coleções de usuários) · Alertas · Diário de desenvolvimento / "How I built it" · Apoio voluntário · Pré-lançamentos · Recursos avançados para criadores · Personalização · Curadoria assistida por IA · Monetização (D-011) · Hospedagem própria (D-029) · **IA como canal (D-035):** catálogo estruturado para assistentes, comparações atualizadas, assistente interno de descoberta, pesquisa em linguagem natural, API pública com controle de uso, servidor MCP (`pesquisa/ia-como-canal.md`) · Laboratório visual (D-039, ferramenta interna da F2) · **Ponte para micro-projetos sob encomenda (D-043):** a partir de itens prontos no perfil, pedir adaptação ou micro-projeto ao criador (sem escopo nem monetização definidos).

## 9. Requisitos não funcionais
| ID | Requisito | Meta inicial |
|---|---|---|
| RNF-01 | Desempenho | Core Web Vitals "bom" no p75 móvel (LCP < 2,5 s, INP < 200 ms, CLS < 0,1) nas páginas públicas — **inclusive com o destaque cinematográfico** |
| RNF-02 | Busca | p95 < 300 ms no servidor com até 50 mil projetos |
| RNF-03 | Disponibilidade | 99,5% mensal sem plantão; degradação graciosa (catálogo legível se jobs ou APIs externas falharem) |
| RNF-04 | Segurança | OWASP ASVS nível 1 (nível 2 para identidade, admin, reivindicação e dinheiro); `06-seguranca.md` §3–§4 |
| RNF-05 | Privacidade | LGPD e GDPR by design; dados de criadores vindos de terceiros minimizados; atendimento a titulares em até 15 dias |
| RNF-06 | Acessibilidade | WCAG 2.2 AA nos dois temas; teclado; `prefers-reduced-motion` |
| RNF-07 | Responsividade | Mobile-first; 360 px a 1440 px+; toque ≥ 44 px |
| RNF-08 | SEO | HTML no servidor; `hreflang`, sitemaps por idioma, dados estruturados reais; beta fechado não indexado |
| RNF-09 | Internacionalização | en (principal), pt-BR, es; novos idiomas sem mudança de código; CI bloqueia tradução faltante — `04-arquitetura.md` §7 |
| RNF-10 | Observabilidade | Erros com contexto (sem PII), logs estruturados, alertas de erro novo, fila parada e falha de integração |
| RNF-11 | Auditabilidade | Ações administrativas e de titularidade auditadas; lista diária das vitrines com versão da regra |
| RNF-12 | Manutenibilidade | Monólito modular Django; em cada app, separação entre regras de domínio (serviços), apresentação (views/templates), integrações (adaptadores) e infraestrutura; fronteiras entre apps verificadas por ferramenta; sem arquitetura hexagonal completa |
| RNF-13 | Portabilidade | Só serviços substituíveis (Postgres padrão, armazenamento S3-compatível, e-mail SMTP/API, contêiner) |
| RNF-14 | Custo | Nenhum plano gratuito incompatível com uso comercial; orçamento e alertas em todo provedor pago — `08-operacao.md` §7/§9 |
| RNF-15 | Recuperação | Backups automáticos + cópia independente fora do fornecedor principal; teste de restauração mensal; RPO/RTO em `08-operacao.md` §5 |
| RNF-16 | Integrações | Toda integração externa por adaptador, com cache, limites, tempo-limite e fallback; termos de uso respeitados (`pesquisa/integracoes-e-termos.md`) |
