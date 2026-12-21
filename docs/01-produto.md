# 01 · Produto — posicionamento, elegibilidade, MVP e modelo comercial

> Fonte única de produto. Consolidado em 2026-12-15. Estados das decisões em `.ia/decisoes.md` (aprovada · proposta · em investigação · adiada · descartada · substituída).
> Apoio: `docs/pesquisa/benchmarking.md` · `pagamentos-e-fiscal.md` · `infraestrutura-e-custos.md` · `integracoes-e-termos.md` · `nomes.md`.
> Design e funcionalidades são decididos em conjunto com o dono (D-020).

## 1. Posicionamento (aprovado — D-021)
**Plataforma internacional de descoberta, divulgação e comercialização de projetos digitais independentes, impulsionada pela comunidade.**
- Experiência principal: **loja digital + comunidade de recomendações**.
- Desenvolvimento com IA é **característica identificável** do projeto, não requisito.
- Diferencial: combinação de **descoberta, curadoria, participação comunitária, comparação e liberdade de publicação**.
- Internacional desde o lançamento: inglês principal, pt-BR e espanhol (D-014).
- Nome: **VibeGalaxy é provisório** (D-010; alternativas em `docs/pesquisa/nomes.md`).

### 1.1 Públicos
| Público | Busca | O que o faz voltar |
|---|---|---|
| Consumidores | Solução para um problema; alternativa a um software conhecido | Busca e comparação eficientes, avaliações confiáveis |
| Criadores | Divulgação, reconhecimento, monetização | Tráfego, feedback, perfil profissional, métricas |
| Entusiastas | Descobrir projetos, tecnologias e novidades | Lançamentos, temperatura, descobertas da comunidade, curadoria |

Público aberto (D-033): pessoas com problemas do dia a dia, entusiastas, desenvolvedores amadores e profissionais, criadores, estudantes, empreendedores, profissionais, empresas e equipes, pessoas que querem aprender. **Home equilibra pesquisa direcionada** (quem sabe o que precisa — busca por necessidade e alternativas) **e descoberta espontânea** (quem quer explorar — destaque cinematográfico, vitrines, comunidade). **Linguagem acessível** ao público geral; detalhes técnicos disponíveis para avançados (D-034).

**Públicos-âncora do beta fechado (D-042):** a plataforma continua aberta a todos, mas o beta e as decisões de interface priorizam (a) **criadores independentes** que precisam divulgar fora de ambientes estritamente técnicos e (b) **pessoas comuns e profissionais práticos** que buscam soluções prontas para dores do dia a dia. Home e fluxos do beta **não** são otimizados para empresas e equipes.

### 1.2 Formatos e perfil-portfólio (D-041)
- **Catálogo unificado:** a mesma estrutura de produto atende quatro formatos principais: **softwares e apps** · **planilhas e arquivos úteis** (templates, modelos, kits) · **jogos independentes** · **livros e guias digitais**. Demais itens elegíveis (§3) entram como subtipos desses formatos.
- Cada formato tem atributos próprios (ex.: plataforma para software; editor compatível e presença de macros para planilhas; gênero e plataforma para jogos; idioma, páginas e formato para livros), sem mudar a página, a busca ou a comunidade.
- **Perfil do criador = portfólio multidisciplinar** ("estúdio de uma pessoa só"): reúne todas as criações em um só lugar, mesmo quando hospedadas ou vendidas fora (GitHub, Amazon, itch.io, Gumroad, lojas de apps, site próprio). O VibeGalaxy não hospeda nem vende no MVP; aponta para a fonte oficial (D-028).
- **Evolução (D-043):** ponte para micro-projetos ou adaptações sob encomenda a partir de itens prontos no perfil. Fora do núcleo, sem escopo definido.

### 1.3 Indicadores de sucesso por intenção (D-038)
| Intenção | Indicadores |
|---|---|
| Consumidores (resolver um problema) | Sucesso na descoberta; tempo até um produto relevante; pesquisas sem resultado; acessos às fontes oficiais; retorno quando surge nova necessidade |
| Entusiastas (explorar) | Retenção semanal; descobertas; favoritos; compartilhamentos; participação comunitária |
| Criadores | Produtos publicados; visibilidade obtida; acessos qualificados; reivindicações; engajamento recebido; conversões verificáveis quando houver |
Frequência diária **não** é indicador único de sucesso. Instrumentação em `04-arquitetura.md` §8.

### 1.4 Princípios de produto
1. **Liberdade para divulgar, responsabilidade para hospedar, sustentabilidade para armazenar.**
2. **Construir, integrar ou contratar** (D-022): investir no diferencial (descoberta, curadoria, comunidade, comparação, confiança, comercialização); integrar o resto (GitHub, lojas oficiais, YouTube, provedores de pagamento).
3. **Transparência:** origem de cada página, arquivo e recomendação sempre visível; orgânico, editorial e pago nunca se confundem.
4. **Enxuto em funcionalidades, profissional em qualidade** (design, segurança, desempenho, responsividade, UX).

## 2. Aprendizados das referências (resumo; detalhe em `pesquisa/benchmarking.md` §Complementar)
| Referência | Levamos | Onde entra |
|---|---|---|
| Pelando | Temperatura, inteligência coletiva, comunidade alimentando o catálogo | Complementos (votos/temperatura); publicação comunitária no núcleo |
| BoaDica | Pesquisa estruturada e eficiente, comparação | Núcleo (filtros básicos) → complementos (atributos, comparador) |
| AlternativeTo | "Alternativas a X", busca orientada ao problema, aquisição por SEO | Complementos (alternativas + produtos de referência) |
| Product Hunt | Lançamentos, rankings | Complementos (vitrines progressivas) |
| itch.io | Liberdade do criador, projetos experimentais, competições, preço flexível | Estágios de projeto (núcleo); desafios e "pague quanto quiser" (evolução) |
| OpenSea / Behance | Perfil do criador como identidade comercial/portfólio | Núcleo (perfis); seguidores/coleções (evolução) |
| 9GAG | Fluidez, separação novidades × tendências (estética descartada) | Navegação; feed (evolução) |
| Kickstarter | Validação de ideias, manifestação de interesse | Incubadora (evolução) |
| Gumroad | Página de produto simples; comissão por origem da venda | Etapa 6 da sequência comercial |
| Instructables | Processo de criação ("How I built it") | Evolução (diário de desenvolvimento) |
| VibeCoder Market / CodeBazaar | Concorrentes diretos sem tração comprovada — referência a superar | — |

## 3. Elegibilidade (aprovada — D-023)
Admitidos **projetos independentes com finalidade justificável, descrição adequada e valor identificável**, respeitando requisitos legais, técnicos e de segurança: software, apps, sites, SaaS, jogos, extensões, plugins, automações, scripts, agentes e skills de IA, modelos de IA, planilhas, CSV, datasets, dashboards, templates, e-books, modelos 3D, automação residencial e outros produtos digitais compatíveis.
- Elegibilidade para **divulgar** ≠ autorização para **armazenar, distribuir ou comercializar**.
- ~~Foco de comunicação em software e ferramentas~~ → substituído por D-041: os quatro formatos (§1.2) convivem no catálogo, na busca e no perfil. O peso de cada formato na home e nas vitrines será decidido no E-F2.2; vitrine própria por formato só com volume (§3.1).
- Dados (CSV, datasets): origem, finalidade e condições de uso identificáveis; **proibidos dados pessoais** no modelo inicial.
- Grandes empresas: participam como criadores classificados como *Established Company* e como **produtos de referência** para comparação e alternativas (D-024).

### 3.1 Critérios para abrir hospedagem/vitrine própria de uma nova categoria
| Critério | Pergunta |
|---|---|
| Tamanho e custo | Receita cobre armazenamento, transferência e réplica? |
| Reprodução | Fácil de copiar/redistribuir (risco de pirataria)? |
| Segurança | Pode conter código ativo (macros, scripts, PDF com JS)? |
| Direitos autorais | Risco de obra de terceiros, inclusive gerada por IA? |
| Operação | Exige moderação especializada? Suporte? |
| Mercado | Concorrência estabelecida? Demanda observada (buscas sem resultado)? |

Categorias, tipos, limites e políticas são **configuração**, não código.

## 4. Estágios dos projetos (aprovado — D-025)
💡 Ideia · 🛠️ Em desenvolvimento · 🧪 Experimental · 🚀 Lançado · 🔄 Em manutenção · 📦 Arquivado.
- Limitações e disponibilidade visíveis; nada é marcado "abandonado" só por falta de atualização (o criador declara; a plataforma pode mostrar "sem atualização há X meses" como fato, não como estágio).
- A loja prioriza utilizáveis (Experimental, Lançado, Em manutenção); Arquivado aparece como referência/alternativa; **Ideia** vai para a **Incubadora** (evolução) — no núcleo, não se publicam ideias sem produto.

## 5. Criadores e publicação (aprovado — D-024, D-026, D-027, D-028)
- **Classificação do criador:** Solo Developer · Indie Team · Startup · Open Source Community · Established Company — autodeclarada em páginas reivindicadas (com moderação e contestação), "pendente" ou verificável em páginas comunitárias. **Independentes** = Solo Developer, Indie Team, Open Source Community e "pendente"; Startup e Established Company ficam fora (D-080). Todos aparecem por padrão; independentes têm prioridade nas áreas de descoberta (D-024, RF-CLS-03). Critérios objetivos em `02-requisitos.md` §2.
- **Modalidades:** **Oficial** (criador ou representante) · **Comunitária** (qualquer usuário elegível) · **Editorial** (curadoria; o dono atua como curador).
- **Reivindicação:** comprovação de vínculo, contestação, correção, remoção, duplicidades, unificação, histórico e convite ao criador; avaliações e discussões legítimas preservadas. **Obrigatória antes da abertura pública.**
- **Importação assistida do GitHub** no núcleo (colar URL → rascunho → revisão humana → publicar); descrição original; sem importação em massa; agente de curadoria futuro só sugere.
- **Distribuição externa:** páginas não reivindicadas apontam para a página oficial ou de releases (nunca direto para executáveis; pagos só para loja oficial); páginas reivindicadas poderão ter download direto no futuro, com origem, versão, tamanho, data, checksum e assinatura — sem apresentar arquivo como "seguro" sem evidência.
- Regras de integração e uso de dados de terceiros: `docs/pesquisa/integracoes-e-termos.md`.

## 6. MVP (aprovado — D-003)
| Etapa | Escopo |
|---|---|
| **Núcleo — beta fechado** | Cadastro e autenticação · perfis · publicação oficial/comunitária/editorial por links externos · importação básica assistida do GitHub · páginas de projetos · moderação · administração · i18n en/pt-BR/es · fundação de SEO · busca com filtros básicos · favoritos · denúncia, correção e remoção · segurança e observabilidade essenciais |
| **Complementos — antes da abertura pública** | Reivindicação de páginas · votos · temperatura com ativação progressiva · avaliações · comentários · alternativas (com produtos de referência) · vitrines progressivas · comparador inicial · refinamento de busca e filtros · controles comunitários e de moderação |
| **Evolução posterior** | Incubadora · feed de descobertas · seguidores · coleções · alertas · sincronização automática de versões · monetização · hospedagem · personalização · desafios · diário de desenvolvimento ("How I built it") · apoio voluntário · pré-lançamentos · recursos avançados para criadores · curadoria assistida por IA |

Indexação: beta fechado **não indexado** (`noindex`); navegação livre, **cadastro por convite** (D-066); indexação ligada na abertura pública (`04-arquitetura.md` §9).
Cada item da evolução é avaliado individualmente (valor, demanda, viabilidade, custo operacional) antes de entrar.

## 7. Modelo comercial

### 7.1 Sequência aprovada (D-011)
1. Divulgação gratuita e validação do catálogo.
2. Serviços adicionais aos criadores (ex.: tradução da página, revisão de ficha, kit de lançamento).
3. Destaques pagos — **com audiência suficiente** (gatilho proposto: ≥ 20 mil páginas vistas/mês [H]).
4. Publicidade identificada (gatilho proposto: ≥ 50 mil páginas vistas/mês [H]).
5. Afiliados — validação individual por programa.
6. Intermediação de vendas e comissões — quando jurídica e operacionalmente viável (D-006 adiada).
7. Hospedagem e distribuição próprias (V2, D-029).
8. Assinaturas — última prioridade.

Regras: receita internacional inicial via serviços, publicidade e destaques; **não monetizar diretamente páginas comunitárias não reivindicadas** sem análise e autorização; nenhum fornecedor, taxa ou percentual aprovado.

### 7.2 Modelos que não devem ser confundidos (fatos em `pesquisa/pagamentos-e-fiscal.md`)
| Modelo | Quem vende | Implicação principal |
|---|---|---|
| Serviços, destaques, publicidade | A plataforma | Gateway comum; preço fixo sem comissão mantém fora da definição de "plataforma digital" da LC 214 [F/⚖]; conteúdo pago exige moderação prévia (STF 2025) ⚖; Paddle e Polar proíbem listagem/anúncio |
| Afiliados | O criador (no checkout dele) | Comissão sem intermediar pagamento; viabilidade por programa [?] |
| Intermediação com split | O vendedor, com a plataforma no fluxo | Responsabilidade solidária IBS/CBS (LC 214 art. 22) e CDC ⚖; hoje só vendedores BR; CNPJ |
| Merchant of Record | O MoR | Nenhum MoR verificado aceita marketplace de terceiros [F] |
| Produtos próprios do dono (ex.: app de escrita — projeto separado) | O dono via MoR | Listado como qualquer criador |

### 7.3 Marcos de formalização (D-016)
| Momento | Situação | Observação ⚖ |
|---|---|---|
| Planejamento, protótipo, beta fechado, MVP sem receita | Pessoa física | Termos, privacidade, canal de notificação; avaliar representante UE/UK (GDPR) |
| Primeira receita (etapas 2–4) | **CNPJ recomendado antes de abrir qualquer conta de pagamento** (ME/Simples; MEI não cobre software) | No Stripe, PF/PJ não muda depois |
| Afiliados (5) | CNPJ | Contratos dos programas |
| Intermediação (6) | **CNPJ obrigatório** | LC 214, CDC, contrato de vendedor |

### 7.4 Armazenamento próprio — proposta para V2 (D-029; valores e prazos NÃO aprovados)
Separar: **página do projeto** (sempre gratuita, sujeita às regras) · **armazenamento** · **distribuição** · **obrigações com compradores**.
- Ofertas a avaliar: franquia gratuita pequena; armazenamento adicional; transferência; versões; estatísticas avançadas; backups adicionais; entrega a compradores; demonstrações.
- Preço cobre armazenamento, transferência, processamento, segurança, backups, impostos, taxas financeiras, suporte e margem.
- **Política de inatividade (rascunho para discussão):** indicador = custo mensal do arquivo × utilização real (downloads e acessos relevantes nos últimos 12 meses; comentários e atualizações não são indicador suficiente). Fluxo: identificação → notificação antecipada → período para exportar, renovar, migrar para fonte externa ou contratar armazenamento → suspensão da hospedagem gratuita conforme termos divulgados desde o início → **página, avaliações, comentários e histórico preservados**. Arquivos com obrigação comercial seguem regra própria de preservação e nunca entram nessa política enquanto houver obrigação.
- Pagamento amplia limites; nunca dispensa regras jurídicas, técnicas e de segurança.

## 8. Aquisição (partida a frio)
1. **Oferta:** curadoria do dono + publicação comunitária + importação assistida do GitHub (catálogo útil antes de os criadores conhecerem a plataforma); convite ao criador para reivindicar.
2. **Demanda:** páginas "Alternativas a <produto conhecido>" e categorias por problema nos 3 idiomas (SEO); lançamentos e descobertas semanais para entusiastas.
3. **Retorno:** temperatura, comentários, comparação; depois feed, alertas e Incubadora.
4. Programa Fundadores para os primeiros criadores (selo histórico) e produto piloto do dono (app de escrita, projeto separado).

## 9. Riscos de produto (principais)
- Partida a frio e diferencial ainda não comprovado → medir buscas, cliques de saída e reivindicações no beta.
- **Operador único**: moderação em 3 idiomas, denúncias, suporte e curadoria → limites de fila, quarentena automática, metas de melhor esforço (`06-seguranca.md`).
- Páginas comunitárias de terceiros (direitos, contestação, pirataria) → regras de `02-requisitos.md` §2 e `integracoes-e-termos.md`.
- Identidade difusa por elegibilidade ampla → foco de comunicação em software e ferramentas.
