# Design — identidade visual e design system

> Estado (2026-12-15): **direção prioritária aprovada como orientação (D-032) — "Imersão da Netflix com o minimalismo da Apple"**; nenhum artefato visual aprovado ainda (aprovação só por protótipo validado). As direções A, B e C permanecem como **alternativas**. Valores de cor são ponto de partida; contraste verificado por ferramenta antes de qualquer aprovação.
> Fluxo controlado (pacote desenvolvimento-software): brief → especificação com tokens → assets → implementação citando IDs → revisão visual independente → aprovação com versão.
> Telas e fluxos (UX): `docs/05-experiencia.md`.
> **Decisão conjunta (D-020):** as direções abaixo são ponto de partida para conversa; o dono pode trazer referências e ideias que modifiquem, combinem ou substituam as direções. Validação **visual** (protótipos) antes de qualquer aprovação. A temática espacial nunca prevalece sobre clareza comercial.

## Índice de artefatos aprovados
| ID | Artefato | Versão | Status |
|---|---|---|---|
| — | Tokens (`tokens/tokens.json`) | 0.1.1 | Aprovado (D-055) |
| — | Catálogo COMP-01…32 (`componentes/catalogo.md`) | 0.1.1 | Aprovado (D-055) |
| — | Guia visual (`referencias/E-F2.5-design-system.html`) | 0.1.1 | Aprovado (D-055) |

Estrutura: `tokens/tokens.json` (fonte única dos valores, gerado a partir do algoritmo de cor da V3) e `componentes/catalogo.md` (um catálogo único em vez de um arquivo por COMP). A criar quando houver conteúdo: `telas/TELA-nn/`, `assets/AST-nn/`.

## 1. Atributos da marca
Tecnologia · Descoberta · Criatividade · Confiança · Modernidade · Facilidade.
Metáfora: **cada produto é uma estrela; cada criador, um sistema; coleções são constelações; descobrir é navegar.** A metáfora aparece em nomes, ilustrações pontuais e microinterações — **nunca** às custas de legibilidade, contraste ou clareza comercial.
Limites: sem fundo de estrelas atrás de texto; sem gradientes em texto corrido; sem animação contínua em áreas de leitura; metáfora espacial não substitui rótulos claros ("Em alta", não "Supernovas").

## 2. Direções visuais

> **Direção aprovada no E-F2.4 (D-053, 2026-12-18):** neutros (branco, cinzas, preto) + **uma cor primária vibrante por aba**: Explorar azul #0A5CFF, Coleções vermelho #FF1E3C, Criadores verde #00D26A, Perfil amarelo #FFD000 (abas adicionais: variação artística). Acabamento **Renderizado** a 20% (volume, reflexo no topo, halo discreto na cor) em botões, seleções e indicadores. Presença da cor nas superfícies: Média no claro, Sutil no escuro. Tipografia Inter, títulos leves; raio 16; cards com contorno; minimalismo "Apple" (pouca informação por card). Contraste AA garantido por ajuste automático. Referência viva: `referencias/E-F2.4-visual-v3.html`; parâmetros: `referencias/E-F2.4-config-dono.json`. As direções abaixo ficam como histórico.

### Direção D — "Imersão minimalista" (PRIORITÁRIA — D-032)
- **Sensação:** entrar em um universo próprio (Netflix) com disciplina e acabamento de Apple: poucos elementos, muito espaço negativo, tipografia forte, uma ação principal por área.
- **Tema:** **escuro padrão**, claro disponível (paridade de contraste e estados nos dois).
- **Identidade espacial moderada:** profundidade por luz, gradientes sutis de fundo e camadas — não por ilustração de planetas/estrelas; movimento lento e pausável apenas no destaque.
- **Home híbrida:** destaque cinematográfico editorial ocupando parte da primeira dobra + vitrines parcialmente visíveis abaixo (convite à rolagem); destaque rotativo com setas, bolinhas e pausa, sem piscar nem pop-ups (D-094, substitui "sem carrossel automático").
- **Norte estético único (D-032, 2026-12-15):** Netflix (imersão, destaques, vitrines) + Apple (minimalismo, hierarquia, tipografia, acabamento). **Nenhuma outra referência define linguagem visual**; nenhuma tela mistura linguagens.
- **Referências só para componentes pontuais:** Pelando (pílula de temperatura), BoaDica (filtros na URL), 9GAG (fluidez: altura reservada, troca de aba sem recarregar), itch.io/Gumroad (perfil-portfólio e capas por formato). VibeCoder Market: apresentação comercial **a superar** (`docs/pesquisa/benchmarking.md`). Consulta pontual (padrões isolados, não estética): Linear, Raycast (tecnologia, tema escuro), Airbnb (cards, filtros, espaçamento), Behance (projetos e criadores), Cosmos e Pinterest (exploração visual), Spotify (personalização), Steam (loja + comunidade), Stripe (hierarquia e movimento).
- **Ponto de partida de paleta (a validar):** fundo quase preto azulado (ex.: `#07090F`), superfícies em 2–3 níveis de elevação, texto quase branco, **um** acento principal (frio, entre azul e violeta) e um acento secundário raro para temperatura/destaque; cores semânticas dessaturadas. Tipografia: uma família sans de alta qualidade para UI e títulos (ex.: Inter, Geist ou similar com licença livre), peso forte em títulos, escala ampla.
- **Evitar (aprovado):** excesso de estrelas e planetas; neon exagerado; aparência de jogo ou painel administrativo; excesso de gradientes; poluição visual; glassmorphism indiscriminado; ícones e botões desnecessários; aparência genérica de template gerado por IA; carrosséis excessivos; animações que prejudiquem o uso.

#### Conteúdo real indie (requisito de design)
| Situação | Tratamento |
|---|---|
| Projeto sem mídia ou página comunitária (sem logos/capturas de terceiros) | **Capa gerada** pela plataforma: composição tipográfica/abstrata a partir de nome, categoria e cor derivada — consistente e bonita, nunca "imagem quebrada" |
| Imagens de baixa qualidade | Moldura e enquadramento padronizados, recorte por proporção fixa, fundo de cor extraída da imagem; a capa gerada pode substituir a imagem no card |
| Capturas claras em tema escuro | Moldura de "dispositivo/janela" com borda e sombra suaves; leve redução de brilho opcional; nunca a captura "solta" sobre o fundo escuro |
| Destaque cinematográfico | Editorial: imagem escolhida/tratada ou capa gerada em grande formato; otimizada (LCP dentro de RNF-01) |
| Textos longos (es/pt) | Componentes testados com +40% de texto; truncamento com reticências e título completo acessível |

### Alternativas preservadas

### Direção A — "Órbita" (clara, comercial, precisa)
- **Conceito:** loja confiável e luminosa; o espaço aparece como **linhas orbitais finas** e pontos de luz, quase como diagramas.
- **Tema padrão:** claro (escuro disponível).
- **Paleta proposta:** fundo `#FFFFFF` / superfície `#F6F7FB` · texto `#0E1220` · primária índigo `#4338CA` · acento ciano `#0891B2` · sucesso `#15803D` · alerta `#B45309` · erro `#B91C1C` · bordas `#E3E6EF`. Escuro: fundo `#0B0E1A`, superfície `#141828`, primária `#818CF8`.
- **Tipografia:** Geist ou Inter (UI e texto) + Geist Mono (dados técnicos). Licenças OFL/livres.
- **Forma:** raio 10–12 px; sombras suaves; cards brancos com borda fina.
- **Referências de sensação:** lojas de apps oficiais, ferramentas de produtividade modernas.
- **Prós:** máxima clareza comercial e acessibilidade; envelhece bem; aproxima consumidores não técnicos. **Contras:** risco de parecer genérica; identidade depende de ilustração e tipografia.

### Direção B — "Nebulosa" (escura, imersiva, criativa)
- **Conceito:** exploração noturna; profundidade com **gradientes de nebulosa** restritos ao hero, cabeçalhos de coleção e estados vazios; conteúdo sobre superfícies sólidas.
- **Tema padrão:** escuro (claro disponível).
- **Paleta proposta:** fundo `#070A14` / superfície `#10142A` / superfície elevada `#181D38` · texto `#EEF0FF` / secundário `#A7ADCC` · primária violeta `#8B5CF6` · acento ciano `#22D3EE` · destaque magenta `#E879F9` (uso raro) · bordas `#262C4D`. Claro: fundo `#FAFAFF`, primária `#6D28D9`.
- **Tipografia:** Space Grotesk (títulos) + Inter (texto) + JetBrains Mono.
- **Forma:** raio 14–16 px; brilho (glow) sutil só em foco e destaque; bordas luminosas finas.
- **Referências de sensação:** lojas de jogos e plataformas de criadores.
- **Prós:** memorável, conversa com o público maker/gamer/IA. **Contras:** maior risco de legibilidade e de "cara de jogo"; consumidor não técnico pode estranhar; screenshots claros de produtos contrastam demais.

### Direção C — "Constelação" (editorial, humana, curada)
- **Conceito:** catálogo editorial; **constelações desenhadas a traço** ligam produtos em coleções; ênfase em curadoria e nas pessoas (criadores).
- **Tema padrão:** claro quente (escuro disponível).
- **Paleta proposta:** fundo papel `#FBFAF7` / superfície `#F2F0EA` · texto tinta `#1A1A2E` · primária azul-noite `#1E3A8A` · acento âmbar estelar `#D97706` (estrelas, votos, destaques) · sucesso `#166534` · erro `#B42318` · bordas `#E5E1D8`. Escuro: fundo `#11131F`, texto `#F3EFE6`, âmbar `#F59E0B`.
- **Tipografia:** Fraunces ou Newsreader (títulos editoriais) + Inter (UI) + IBM Plex Mono.
- **Forma:** raio 6–8 px; mais respiro; ilustrações a traço; fotos dos criadores em destaque.
- **Referências de sensação:** revistas digitais, lojas indie com curadoria.
- **Prós:** diferenciação forte, transmite curadoria e confiança humana. **Contras:** exige mais ilustração e conteúdo editorial; pode parecer menos "tech".

### Laboratório visual (D-039 — planejado para E-F2.4; não implementado)
Ferramenta **local** (HTML/htmx/Alpine, a mesma base do produto) para experimentar e aprovar **individualmente**: paletas, tipografias, fundos, ambientações, espaçamentos, cards, botões, controles, navegação, vitrines, carrosséis, indicadores comunitários, animações, microinterações, estados, temas claro/escuro e responsividade. Cada elemento aprovado recebe ID e versão (`COMP-nn`/`AST-nn`) e passa a compor a **biblioteca visual reutilizável** que alimenta os tokens (`tokens/tokens.json`) e o design system em código (E-F3.4).

### Referências (E-F2.1)
Documento com valores extraídos e aproveitar/adaptar/evitar: `design/referencias/E-F2.1-referencias.md`. Painel visual para avaliação: `design/referencias/E-F2.1-painel.html` (abrir localmente).

### Como validar (F2)
Primeiro a Direção D em 2–3 variações (home e card, **tema escuro**, desktop + mobile, com conteúdo real indie); A/B/C só como contraste se o dono quiser. Critérios: sensação de imersão, clareza (tarefa concluída), confiança percebida, distinção frente a VibeCoder Market, legibilidade/contraste, desempenho, custo de assets. Escolha registrada em `.ia/decisoes.md`.

## 3. Plano do design system (independente da direção)

### Em código (E-F3.4, D-076)
- Fluxo: `design/tokens/tokens.json` → `scripts/build_tokens.py` → `assets/css/tokens.css` (variáveis `--vg-*`; cor por `data-tab` e tema por `data-theme` ou pelo aparelho) → `assets/css/app.css` (Tailwind v4 + componentes `vg-*`) → `apps/core/static/core/app.css` (`scripts/tools.py css`).
- Componentes: classes `vg-btn`, `vg-chip`, `vg-seg`, `vg-tabs`, `vg-field`/`vg-input`, `vg-check`, `vg-switch`, `vg-badge`, `vg-avatar`, `vg-crumbs`, `vg-toast`, `vg-modal`, `vg-progress`, `vg-alert`, `vg-state`, `vg-skeleton`, `vg-header`, `vg-tabbar`; acabamento `vg-fx`. Telas antigas (allauth, administração) usam `.vg-auto`, que estiliza HTML simples.
- Modelos: `ui/base.html` (páginas públicas, sem sessão, regra de cache) e `ui/app_base.html` (páginas com login). Ícones: `{% icon "nome" %}` (lista em `scripts/tools.py`, depois `tools.py icons`).
- Componentes de domínio (parte 2, D-077): tags em `apps/core/templatetags/ui.py` (`product_card`, `feature_card`, `heat`, `collection_card`, `playlist_row`, `recommendation`, `creator_card`, `modality`, `trust_sheet`, `item_stats`, `timeline`, `queue_item`, `cover`), modelos em `apps/core/templates/ui/components/`. Recebem dicionários ou objetos com os campos documentados em cada tag; o `core` não importa os modelos do catálogo. Capa gerada: `apps/core/covers.py` (SVG no servidor, sem script nem estilo embutido). Grades: `vg-grid`, `vg-grid--3`; linha de vitrine: `vg-shelf`.
- Tema (D-077): segue o aparelho; botão alterna e guarda a escolha. Administração usa a cor do Explorar.
- Vitrine: `/<idioma>/design/` (`?tab=colecoes|criadores|perfil`). Acessibilidade: `tests/test_a11y.py` (axe, WCAG 2.2 AA, claro/escuro/celular).

### Tokens (fonte única: `tokens/tokens.json` → CSS variables → Tailwind)
| Grupo | Conteúdo |
|---|---|
| Cor | Primitivas (escalas 50–950) → semânticas (`bg`, `surface`, `surface-raised`, `text`, `text-muted`, `primary`, `accent`, `success`, `warning`, `danger`, `border`, `focus`, `sponsored`) por tema |
| Tipografia | Escala 12/14/16/18/20/24/30/36/48; altura de linha 1,5 texto / 1,2 títulos; pesos 400/500/600/700 |
| Espaçamento | Base 4 px: 4, 8, 12, 16, 24, 32, 48, 64, 96 |
| Raio | `sm`, `md`, `lg`, `full` |
| Elevação | 0–3 (sombra no claro; superfície mais clara no escuro) |
| Movimento | Durações 120/200/320 ms; curvas padrão e de entrada/saída; tudo zerado em `prefers-reduced-motion` |
| Breakpoints | 360 (base), 640, 768, 1024, 1280, 1536 |
| Grid | 4 colunas (mobile), 8 (tablet), 12 (desktop); largura máxima de conteúdo 1280 px; gutter 16/24 px |

### Componentes (inventário inicial — IDs atribuídos na F2)
Base: Botão (primário, secundário, fantasma, perigo; tamanhos; ícone), Link, Campo de texto, Área de texto, Select, Checkbox, Radio, Switch, Tag/Chip, Badge, Avatar, Tooltip, Popover, Modal, Folha inferior (mobile), Toast, Abas, Accordion, Paginação, Breadcrumb, Skeleton, Estado vazio, Estado de erro, Tabela de dados.
Domínio: **Card de produto** (compacto, padrão, destaque, patrocinado), Linha de vitrine (carrossel com rolagem nativa + setas no desktop), Campo de busca com sugestões, Painel de filtros + chips ativos, Nota/estrelas com contagem, Selos (Domínio verificado, Conta vinculada, Fundador, Novo; rótulos de vitrine: Escolha da equipe, Destaque pago/Patrocinado), Bloco "Por que está aqui", Galeria de mídia, Changelog, Avaliação + resposta, Cabeçalho de criador, Assistente em etapas, Indicador de qualidade da ficha, Item da fila de moderação.

### Regras de componentes-chave
- **Card de produto:** capa (mídia autorizada ou **capa gerada**), nome, slogan (2 linhas máx.), criador + classificação, modalidade (Oficial/Comunidade/Editorial) quando relevante, 1–2 chips (estágio/preço); **logo só em página reivindicada**; **nota (n) só quando houver avaliações** (complementos); área clicável única; favoritar acessível por teclado; variante patrocinada com rótulo textual "Patrocinado" (não só cor).
- **Carrosséis:** rolagem nativa com snap; nunca autoplay; "Ver tudo" leva a página com grade.
- **Badges:** no máximo 2 por card; ordem de prioridade fixa; cada selo tem tooltip explicando o critério.
- **Selo Verificado (D-093):** desenho próprio, planeta azul-violeta com visto branco atravessado por uma órbita amarela (`{% seal %}`); 18 px ao lado do nome em cards e listas, 24 px na faixa verde, 56 px no convite, 104 px na comemoração. Cores fixas, legíveis no tema claro e no escuro.
- **Estados de interação:** padrão, hover, foco visível (anel 2 px `focus` com contraste ≥ 3:1), ativo, desabilitado, carregando.
- **Carregamento:** skeleton com a forma final; spinner só em ações < 1 s; nada de tela inteira bloqueada.
- **Vazio:** ilustração pequena da metáfora + explicação + ação ("Nenhum produto aqui ainda — explore Em alta").
- **Erro:** linguagem humana, causa provável e ação; código técnico só em detalhe recolhível.

### Acessibilidade (WCAG 2.2 AA)
Contraste 4,5:1 texto / 3:1 elementos de UI e texto grande; alvos ≥ 44 px no toque; ordem de foco lógica; rótulos e descrições em todos os campos; nada comunicado só por cor; leitores de tela testados (NVDA + VoiceOver) nos fluxos principais.

### Animações e microinterações
Uso com propósito: confirmar ação (favoritar: "brilho" curto de estrela, ≤ 320 ms), orientar transição (expandir card → página), indicar progresso (publicação em etapas como "órbita" sendo completada). Hero pode ter movimento lento de partículas **pausável** e desligado com redução de movimento.

### Iconografia
Biblioteca de ícones de linha com licença permissiva (ex.: Lucide — ISC) + 6–10 ícones próprios da metáfora (órbita, constelação, estrela nascente, foguete de lançamento) desenhados no mesmo grid e traço.

### Logo e nome
Nome comercial em investigação (`docs/pesquisa/nomes.md`); VibeGalaxy é codinome. **Nenhum logo ou arte final antes da escolha do nome**; protótipos usam marca provisória neutra (logotipo tipográfico).
