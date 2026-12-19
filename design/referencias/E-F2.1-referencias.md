# E-F2.1 — Referências e exploração conceitual (Direção D "Imersão minimalista")

> Data da coleta: 2026-12-15. Bloco E-F2.1 (`docs/07-roadmap.md`). Este documento **não é decisão**: as escolhas ficam no §4 e, quando aprovadas, vão para `.ia/decisoes.md` e `design/README.md`.
> Direção de base: `design/README.md` §2 (Direção D). Análise de negócio dos concorrentes: `docs/pesquisa/benchmarking.md`.

## 1. Como ler

| Marca | Significado |
|---|---|
| **[F]** | Valor extraído nesta sessão do HTML/CSS público da página indicada (variáveis CSS, regras) ou do texto da página. |
| **[F-doc]** | Fato de documentação oficial pública (guia de marca/design, central de parceiros). |
| **[H]** | Interpretação de designer ou conhecimento documentado de domínio não reverificado nesta sessão. |
| **[?]** | Não verificado (bloqueio, JS não executado, link não testado). |

- **Método:** download só de HTML/CSS públicos (curl) para uma pasta temporária, extração por busca de texto (sem executar nada) e leitura de páginas com WebFetch. A pasta foi apagada ao final.
- **Sem capturas:** para ver cada padrão, abra os **links exatos** indicados. Nada de texto, marca ou imagem de terceiros foi copiado para o projeto. Os hex servem como **referência de calibração**, não para reproduzir a identidade de ninguém.
- "1ª dobra" = viewport inicial de 1440×900 no desktop e 390×844 no mobile.

---

## 2. Referências

> **Hierarquia (D-032, atualizada em 2026-12-15):** só **Netflix + Apple** definem a linguagem visual. As demais servem apenas a **componentes pontuais**, sem trazer cor, tipografia ou composição próprias. Os rótulos "principal" de 9GAG, Pelando e BoaDica abaixo devem ser lidos como **"componente pontual"**: fluidez, pílula de temperatura e filtros na URL, respectivamente.

### 2.1 Netflix — principal (imersão, destaque, vitrines)
**Ver:** landing pública https://www.netflix.com/br-en/ (linha "Trending Now" com números de ranking) · página pública de título https://www.netflix.com/br-en/title/80057281 · Tudum https://www.netflix.com/tudum e https://www.netflix.com/tudum/top10 · marca https://brand.netflix.com/ [?] · newsroom https://about.netflix.com/en/newsroom · artigo técnico "Artwork Personalization at Netflix" https://netflixtechblog.com/artwork-personalization-c589f074ad76 [?].
**Limitação:** a home logada (/browse) não é acessível. Os padrões de browse abaixo são [H], vindos de conhecimento documentado e de materiais públicos.

- **Tipografia [F]:** `Netflix Sans` (proprietária). Pesos usados na landing: 400, 500, 700, 900 e 100 (este em ícones/glyphs). Escala da landing via variáveis `--hcw--local-design--Text-TextFontSize`: 1 · 1,125 · 1,25 · 1,5 · 2 · 3,5 · 4 rem. Títulos de hero vão de 4 a 7,5 rem nos breakpoints largos.
- **Cor [F]:** vermelho de marca `#E50914` (uso pontual: logo e CTA); superfície `#232323` (rgb 35,35,35, a mais usada); borda/superfície 2 `#414141`; texto secundário `rgba(255,255,255,.7)`, terciário `.4`. No Tudum: `#131414`, `#303332`, cinza `#A9A9A9`, `#D8D8D8`. Semânticas: verde `#2BB871`, vermelho `#EB3942`, âmbar `#D89D31`.
- **Forma [F]:** raio de botão 0,25 rem (4 px); cartões/painéis 0,5 rem (8 px); largura máxima do contêiner 120 rem (1920 px).
- **Movimento [F]:** `opacity 250ms cubic-bezier(.32,.94,.6,1) 67ms` (entrada com atraso curto); `all .5s cubic-bezier(.33,0,0,1)`; saída `cubic-bezier(.4,0,.68,.06)`.
- **Composição da página de título [F]:** arte-chave em largura total → título como **imagem de logotipo** → linha de metadados curta (ano · temporadas · classificação · gênero) → sinopse de 1 linha → elenco → CTA. Depois: trailers (linha horizontal: miniatura, duração, rótulo, título) → episódios (abas de temporada + lista vertical) → "Mais detalhes" em blocos rotulados (gêneros, **tags de clima**, áudio, legendas) → recomendações.
- **Browse [H]:** o "billboard" ocupa cerca de 70–80% da 1ª dobra com degradê inferior e lateral (`linear-gradient` para o fundo `#141414`). As fileiras usam miniaturas 16:9, com 5–6 por linha e a próxima **cortada na borda direita** (convite à rolagem). O hover expande a miniatura (~1,3–1,5×) após ~300–500 ms de intenção. Há a fileira Top 10 com numeral grande e a arte personalizada por usuário.

| Aproveitar | Adaptar | Evitar |
|---|---|---|
| Degradê do hero para o fundo (o texto fica sobre área escura e calma); peek da próxima vitrine; metadados em linha curta separados por "·"; tags de "clima" como descoberta espontânea | Top 10 com numeral → "Em alta" com numeral **pequeno** (popularidade não é qualidade); o título-logo vira **tipografia forte** (projetos indie raramente têm logotipo bom); hover-expansão → elevação + 1 linha extra, sem popover | Autoplay de vídeo; hero que empurra as vitrines para fora da 1ª dobra; vermelho saturado como acento; hover com atraso como **único** acesso a informação (falha no toque e no teclado) |

### 2.2 Apple (apple.com e App Store web) — principal (minimalismo, hierarquia, acabamento)
**Ver:** https://www.apple.com/ (mosaico de "tiles") · https://www.apple.com/iphone/ · App Store web https://apps.apple.com/us/iphone/today · página de app https://apps.apple.com/us/app/things-3/id904237743 · HIG https://developer.apple.com/design/human-interface-guidelines/ · Modo escuro https://developer.apple.com/design/human-interface-guidelines/dark-mode · Tipografia https://developer.apple.com/design/human-interface-guidelines/typography · Materiais https://developer.apple.com/design/human-interface-guidelines/materials

- **Tipografia [F]:** SF Pro Display/Text (proprietária, não licenciável para web de terceiros). Escala da home, no formato tamanho / altura de linha / peso / tracking: **56/1,07/600/−0,005em**, **48/1,08/600/−0,002em**, **40/1,1/600**, **32/1,125/600/+0,002em**, 28/1,14/600, 24/1,17/600; subtítulo **19/1,21/400/+0,012em**; corpo **17/1,18/400/−0,022em**; links 14/1,29; rodapé 12/1,33. Pesos só 400/500/600, sem 700 nos títulos.
- **Cor [F]:** texto `#1D1D1F`; fundo alternado `#F5F5F7` / `#FFFFFF` / `#000000` (os tiles alternam claro e escuro); link `#0071E3` (variações `#0076DF`, `#006EDB`); secundário `#6E6E73` / `#86868B`. App Store em escuro: `#0D0D0D`, `#141414`, `#282828`; cinzas `#8E8E93`, `#AEAEB2`.
- **Grid e espaçamento [F]:** largura de conteúdo **1068 px** (≥1069 px de viewport), **734 px** para texto e tablet; altura de conteúdo do hero **692 px** (viewport ≥1069×776) e 650 px no tablet; tiles com `gap: 12px` e padding interno **56 px topo / 63 px base**; CTAs lado a lado com gap 17 px; botão pílula com raio **980 px**.
- **App Store [F]:** raios 6/8/10/16/20 px; transição de fundo `.21s ease-out` (hover) e `.14s`; transformação `.18s cubic-bezier(.04,.04,.12,.96)`; larguras máximas 999/1259 px.
- **Página de app [F]:** cabeçalho com ícone, nome, subtítulo, preço, nota (4,8 · 28K), selo editorial, faixa etária, posição no ranking da categoria, desenvolvedor, idiomas e tamanho → capturas → descrição com "mais" → avaliações (resumo + 3 cartões) → novidades da versão → **privacidade** → **acessibilidade suportada** → informações → "Você também pode gostar" (10).

| Aproveitar | Adaptar | Evitar |
|---|---|---|
| Escala de títulos com tracking negativo e peso 600; **uma** ação primária por tile (2 CTAs no máx.); faixa de metadados na página de produto; blocos "Privacidade" e "Acessibilidade" | Mosaico de tiles → blocos editoriais da home (coleções) com 12 px de gap; alternância claro/escuro → alternância de **níveis de superfície** no tema escuro | Depender de fotografia de produto perfeita (o indie não tem); fonte SF (licença); páginas longas de marketing sem densidade de catálogo |

### 2.3 9GAG — principal, **só fluidez**
**Ver:** https://9gag.com/hot · https://9gag.com/trending · https://9gag.com/fresh · https://9gag.com/top
- **[F]:** coluna de leitura com `max-width: 640px`; pesos dominantes 700/600; tamanhos 13–20 px; raios 2/4/8/20 px. A navegação Hot/Trending/Fresh/Top vem por JS [?].
- **[H]:** a fluidez vem de 3 coisas: (1) **feed contínuo** com mídia de altura reservada (sem salto de layout); (2) troca de aba sem recarregar o cabeçalho; (3) ações (voto, comentário, compartilhar) sempre na mesma posição do item.

| Aproveitar | Adaptar | Evitar |
|---|---|---|
| Altura reservada para mídia (aspect-ratio fixo); separação **Novos × Em alta × Mais bem avaliados** | Aba sem recarga → htmx `hx-get` + `hx-push-url` trocando só a lista; rolagem infinita só em feeds, com "Carregar mais" acessível e URL paginável | Estética atual (densidade, anúncios, cor); rolagem infinita na home ou em busca |

### 2.4 Pelando — principal (participação, temperatura, card de oferta)
**Ver:** https://www.pelando.com.br/ (abas "Em alta" / "Recentes" / "Comentadas" na home [F, rótulos presentes]; URLs das abas [?])
- **Tipografia [F]:** **DM Sans** (OFL), peso 700 dominante (123 ocorrências contra 46 de 400); tamanhos 0,75 / 0,875 / 1 / 1,25 / 1,5 rem, 24 e 32 px.
- **Cor [F]:** marca `rgb(255,107,0)` = `#FF6B00`, tangerina `#FF9525`; frio `rgb(65,181,211)` = `#41B5D3`; fundo claro "porcelana" `#FAF8F5` e escuro `#1A1A1A`; texto `#333333` (grafite).
- **Selo de temperatura [F]:** pílula `border-radius:24px`, borda 1 px, padding ~8 px, 0,875 rem / 700, ícone + número com gap 4 px. A cor varia por **atributo de estado**: `data-temperature-level=cold` → azul, `normal` → texto padrão, `hot` → laranja; `data-inactive=true` → cinza (oferta encerrada).
- **Imagem no card [F]:** contêiner **quadrado 100×100 px (146×146 nos maiores)**, **fundo branco**, `object-fit: contain`, raio 4 px; zoom no hover `transform .5s cubic-bezier(.6,0,.4,1)`. Botão de ação em pílula (raio 36 px). Menu de compartilhar com raio 8 px.
- **Movimento [F]:** curva dominante `cubic-bezier(.76,0,.24,1)` (64 usos).

| Aproveitar | Adaptar | Evitar |
|---|---|---|
| Estado do indicador em **atributo** (`data-level`), não em classe de cor; texto + ícone + cor (não só cor); estado "inativo" cinza | Temperatura → "Pulso" de 7 dias com 3 níveis e número; caixa de imagem neutra com `contain` → **moldura para capturas claras** | Laranja saturado em tudo; temperatura confundida com qualidade (manter separada da nota) |

### 2.5 BoaDica — principal (pesquisa e filtros densos)
**Ver:** https://www.boadica.com.br/ · mosaico de preços em `https://www.boadica.com.br/mosaico/<categoria>/precos` [F, rota presente no HTML; conteúdo via JS]
- **[F]:** SPA (Angular). Fonte **Figtree** (OFL). Tema claro **padrão sempre**, escuro só por escolha salva. Tokens em português: `--fundo #F4F7F3 / #0F1512`, `--superficie #18211C` (escuro), `--marca #17884A / #34C27A`, `--destaque #F2C94C`, `--borda #E4E9E2 / #2B3A32`. Larguras 40/48/64/80/96 rem.
- **[F]:** a rota de mosaico pré-carrega a lista em paralelo ao JS e mantém os filtros na **query string** (`URLSearchParams`, paginação `pag`).
- **[H]:** densidade de tabela de preços (loja × preço × data); comparação direta.

| Aproveitar | Adaptar | Evitar |
|---|---|---|
| Filtros na URL (compartilhável, voltar funciona); tokens semânticos claro/escuro pareados | Densidade só na **página de resultados** (modo lista opcional), nunca na home | Experiência de planilha para descoberta casual |

### 2.6 VibeCoder Market — **a superar**
**Ver:** https://vibecoder.market/ · https://vibecoder.market/browse
- **[F] tokens (estilo shadcn/Tailwind):** `--background` hsl(0 0% 2%) ≈ `#050505`; `--card` 5% ≈ `#0D0D0D`; `--border` 11% ≈ `#1C1C1C`; texto 95% ≈ `#F2F2F2`; secundário 50% = `#808080`; **primária verde** hsl(142 71% 45%) ≈ `#22C55E`; acento ciano hsl(190 89% 42%) ≈ `#0BB5D9`. Fontes **Inter** 400–700 + **JetBrains Mono**. Raios 6–24 px. Contêineres padrão do Tailwind (64/80/96 rem).
- **[F] linguagem:** estética de "terminal": rótulos como `[view_all]`, `_`, `//`, `$` no texto da home. O `#root` começa com `opacity:0` até a hidratação (tela em branco sem JS). A seção "What's Hot Right Now" veio **vazia** no HTML.
- **Crítica [H]:** (1) cinza neutro puro e verde "hacker" = identidade genérica de template; (2) secundário `#808080` sobre `#050505` dá ~5,2:1, no limite e cansativo; (3) o conteúdo depende de JS (SEO e LCP fracos); (4) nenhuma camada de profundidade (fundo, card e borda quase iguais: 2% → 5% → 11%); (5) o tom de terminal exclui o público geral.

| Aproveitar | Adaptar | Evitar |
|---|---|---|
| Filtros "estágio" e "feito com" (já previstos) | Mono só para dados técnicos (versão, stack), nunca como voz da marca | Página vazia sem JS; cinza neutro sem matiz; verde-terminal; linguagem de console para consumidor |

### 2.7 Linear — complementar (escuro, níveis, tipografia)
**Ver:** https://linear.app/ · https://linear.app/now/how-we-redesigned-the-linear-ui [?]
- **Fonte [F]:** `Inter Variable` com `font-feature-settings: "cv01","ss03"` e `font-variation-settings: "opsz" auto`; pesos **400 / 510 / 680** (meio-termos do eixo variável); mono Berkeley Mono; serif de display Tiempos Headline (pontual).
- **Escala [F]:** texto regular **15 px / 1,6 / −0,011em**, small 14 / 1,5 / −0,013em, large 17 / 1,6; títulos de 1,0625 rem a **4,5 rem**, tracking **−0,022em** e line-height 1,06–1,125 nos grandes.
- **Níveis escuros [F]:** `bg-level-0 #08090A` → `level-1 #0F1011` → `level-2 #141516` → `level-3 #191A1B`; marketing `#010102`; texto `#F7F8F8` / `#D0D6E0` / `#8A8F98` / `#62666D`; bordas `#23252A` / `#34343A` / `#3E3E44` (ou translúcidas `#FFFFFF0D`–`#FFFFFF26`); acento `#7170FF` (hover `#828FFF`, tinta `#18182F`).
- **Layout/motion [F]:** página 1024 px de largura máxima, padding 24 px lateral e 64 px vertical; cabeçalho 64 px com `#0B0B0BCC` + blur 20 px; raios 4/6/8/12/16/24/32 px; velocidades **.1s** (rápida) e **.25s** (regular); fade de destaque 0/.15s; curvas nomeadas (ease-out-quint `.23,1,.32,1`, ease-in-out-quad `.455,.03,.515,.955`).

| Aproveitar | Adaptar | Evitar |
|---|---|---|
| Escala de 4 níveis com passos de ~2–3% de luminosidade; bordas translúcidas; texto em 4 níveis; tracking −0,022em em títulos | Acento violeta-azulado como referência de faixa (não do hex); cabeçalho translúcido só ao rolar | Densidade de ferramenta de trabalho; cinza demais = "painel administrativo" |

### 2.8 Raycast e Raycast Store — complementar (loja escura de extensões)
**Ver:** https://www.raycast.com/ · https://www.raycast.com/store · exemplo de extensão https://www.raycast.com/thomas/color-picker [?]
- **[F]:** Inter + JetBrains Mono/Geist Mono; Instrument Serif pontual. Superfícies `#101111` / `#18191A` / `#313133` / `#494B4D`; borda `#242728`; texto `#F4F4F6`, `#C2C7CA`, `#78787C`, `#5E6366`; azul `#57C1FF`, verde `#59D499`, vermelho `#FF6161`, amarelo `#FFC533`, todos com versão transparente a 15% (`…26`) para fundos de selo. Raio de janela 26 px; botão claro `#FFFFFFD0` com texto `#18191A`.
- **Store [F]:** busca com atalho ⌘K no topo → "Featured" → grade de cards com **nome, descrição (1–2 linhas), autor, nº de comandos, nº de instalações** (ex.: "874,901") e botão Install. Grades de 1/2/3 colunas.

| Aproveitar | Adaptar | Evitar |
|---|---|---|
| Card de catálogo com informação mínima e contagem de uso; cores semânticas com fundo a 15% | Atalho de busca (`/` ou ⌘K) com sugestões; contagens arredondadas ("12 mil") por idioma | Botão "Install" em cada card (poluição; para nós, área clicável única) |

### 2.9 Airbnb — complementar (cards, filtros, espaçamento)
**Ver:** https://www.airbnb.com/ · https://airbnb.design/ [?]
- **[F]:** Airbnb Cereal VF (proprietária); marca `#FF385C` (Rausch); fundo escuro `#111111`, hover `#222222`, desabilitado `#2C2C2C`; raios **8/12/16/20/24/32** (12 e 8 os mais usados); corpo 1 rem, 0,875, 0,8125; curvas `cubic-bezier(.4,0,.2,1)`, `(.1,.9,.4,1)` (entrada), `(.8,0,1,1)` (saída); imagens com `aspect-ratio` por variável e 1:1.
- **[H]:** card = imagem 20:19 / ~1:1 com raio 12 px, informação em 3–4 linhas curtas **abaixo** da imagem; filtros em barra de chips rolável + modal "Filtros" com contagem de resultados no botão.

| Aproveitar | Adaptar | Evitar |
|---|---|---|
| Botão do modal de filtros com nº de resultados ("Mostrar 128"); texto do card abaixo da imagem | Chips de categoria com ícone → chips **só texto** (menos ícones) | Dependência de fotografia excelente |

### 2.10 Behance — complementar (projetos e criadores)
**Ver:** https://www.behance.net/galleries · perfil qualquer em https://www.behance.net/<usuario>
- **[F]:** download bloqueado por desafio de JS (`js_challenge`). **[H]:** capa de projeto ~**4:3** (808×632 px), nome do criador + avatar abaixo, contadores discretos (apreciações/visualizações) no hover; página de projeto em coluna única de ~1400 px de mídia empilhada.
- **Aproveitar:** criador sempre visível no card; página de projeto narrativa ("como construí"). **Evitar:** contadores de vaidade como métrica principal.

### 2.11 Steam (loja) — complementar (loja + comunidade)
**Ver:** https://store.steampowered.com/ · especificação oficial de artes https://partner.steamgames.com/doc/store/assets/standard
- **[F]:** Motiva Sans; azul de link `#67C1F5`; fundo de loja `#1B2838`; texto `#C6D4DF`, secundário `#8F98A0`; largura **940 px** (coluna) e **1200 px** (home); corpo 12–14 px (denso). Vitrines da home: "Featured & Recommended", "Discovery Queue", "Top Sellers", "Popular New Releases", "Trending Free", faixas de preço ("Under R$ 10/20"), "Browse by Category".
- **[F-doc, a conferir no link]:** cápsulas com proporções fixas (header ~2,14:1; principal ~1,75:1; vertical 2:3) → o criador entrega a arte por formato.
- **Aproveitar:** **fila de descoberta** (um item por vez, "próximo"); vitrines por faixa de preço; proporções fixas documentadas para criadores. **Evitar:** densidade de texto 12 px e excesso de faixas.

### 2.12 Spotify (web) — complementar (personalização, prateleiras)
**Ver:** https://open.spotify.com/ · https://spotify.design/
- **[F]:** SpotifyMixUI / SpotifyMixUITitle (proprietárias); fundo `#121212`, elevado `#181818` / `#1F1F1F`, hover `#282828`, secundário `#B3B3B3`, acento `#1ED760`; raios 4/8 px (cards 8), 16 px; títulos até 3–4 rem. **Prateleira [F]:** `repeat(auto-fill, minmax(min(100%, clamp(210px, 24cqw, …)), 1fr))` → largura de card por **container query**, mínimo 210 px.
- **Aproveitar:** prateleiras que mostram só 1 linha e "Mostrar tudo"; card por container query; saudação/contexto no topo da home. **Evitar:** cinza neutro sem matiz (parecido demais com o VibeCoder).

### 2.13 Cosmos — complementar (exploração visual)
**Ver:** https://www.cosmos.so/
- **[F]:** fonte própria (cosmosOracle) + basisMono; escuro `gray-975 #141414` (primário), `gray-950 #212020` (card), `gray-900 #323131` (elevação); texto secundário em **cinza quente**; badge `#1437FF`; raios 0,25–2 rem; curva `cubic-bezier(.23,1,.32,1)`; grades de 2/3/4/6 colunas.
- **Aproveitar:** mosaico de imagens sem bordas nem texto sobre a imagem; neutros levemente quentes. **Adaptar:** mosaico só em "Explorar visual" (coleções), não na busca.

### 2.14 Pinterest — complementar (masonry)
**Ver:** https://www.pinterest.com/ideas/ · Gestalt https://gestalt.pinterest.systems/
- **[F]:** Pin Sans. **[H]:** colunas de ~236 px, gap 16 px, raio 16 px, alturas variáveis.
- **Aproveitar:** proporção livre para capturas verticais (mobile). **Evitar:** masonry na busca (ordem de leitura ambígua e foco de teclado confuso).

### 2.15 Stripe — complementar (hierarquia, movimento)
**Ver:** https://stripe.com/
- **[F]:** fonte `sohne-var` (proprietária); **títulos em peso 300** (hero/xl/xxl), xs/xxs 400; hero 2,5 rem e xxl **3–3,5 rem**; marca `#533AFD` (hover `#665EFD`); escala brandDark `#E4EAFF` → `#5D64FE`; largura de conteúdo **1264 px**; acordeão `.36s`, abas `.22s cubic-bezier(.45,.05,.55,.95)`, cards `.3s cubic-bezier(.46,.03,.52,.96)`.
- **Aproveitar:** durações 220–360 ms com curvas suaves e simétricas; título grande e **leve** como alternativa ao "pesado". **Evitar:** gradientes animados de fundo atrás de texto.

### 2.16 Epic Games Store — complementar
**Ver:** https://store.epicgames.com/en-US/
- **[F, parcial]:** a página serviu desafio anti-bot; dele só se extraiu `#101014` (fundo), `#202024` (superfície) e `#61CDFF` (acento) [?: podem ser da página de desafio]. **[H]:** hero em carrossel com lista lateral de 5–6 títulos (clique troca o hero); vitrines com capas **verticais 3:4**; selo de desconto em pílula.
- **Aproveitar:** hero com **seletor lateral** (o usuário controla, sem autoplay). **Evitar:** carrossel rotativo automático.

---

### 2.17 Referências trazidas pelo dono (2026-12-15, capturas enviadas por ele)
**Conceito pedido:** interface **monocromática** (superfícies, bordas e textos em tons de uma só cor), com **cor forte e saturada só nos destaques** (ação principal, seleção, selos); o colorido vem do **conteúdo** (capas). Paleta definitiva: o dono vai propor uma; as P1–P3 deixam de ser a base. Primeira impressão do dono sobre o painel: "meio xoxo".
| Referência | Aproveitar | Adaptar | Evitar |
|---|---|---|---|
| iTunes (biblioteca, c. 2010) | **Barra lateral de biblioteca** (seções Biblioteca/Loja/Listas); grade de capas com título e autor abaixo; abas de visão (Álbuns/Artistas/Gêneros) | Barra lateral → Formatos, Necessidades e Comunidade; abas de visão → alternar formatos/necessidades | Cromado e gradientes da época |
| Netflix na TV | Barra lateral só de ícones; destaque com texto à esquerda sobre imagem; fileira logo abaixo do destaque | Fileira "Lançamentos" encostada no destaque | Texto longo no destaque |
| EduNova (modelo de site) | Monocromia lilás/índigo com botão forte; seções em tom suave da mesma cor; categorias em cartões claros com ícone tingido | Cartões de necessidade com ícone em fundo da cor a 10–16% | Números de vaidade ("50.000+"), ilustrações genéricas, fotos de banco |
| OpenSea (perfil) | **Perfil-portfólio**: banner, avatar sobreposto, abas com contagem, grade com filtro e alternância de grade | Cartão de criador com banner, avatar, mistura de formatos e miniaturas | Preço/criptomoeda em destaque; contadores de curtidas |
**Composição para avaliação:** `design/referencias/E-F2.1-composicao.html`. Home fictícia, desktop e celular, com alternância de estrutura (cabeçalho × barra lateral), tema, paleta monocromática por matiz (inclui "sua cor"), destaque, tipografia, busca, ambientação e temperatura sem dados.

## 3. Síntese cruzada para o VibeGalaxy

### 3.1 Home híbrida
- **Destaque [H]:** **55–62% da 1ª dobra** no desktop. Em 1440×900: cabeçalho 64 px + destaque **~500–540 px** + título da 1ª vitrine (40 px) + **50–60% da altura dos cards** visível. No mobile (390×844): destaque **~420–460 px**, com 15–25% da próxima vitrine visível. A Netflix usa ~75% (vende vídeo); a Apple usa 692 px de hero (vende 1 produto). Nós vendemos **catálogo**: a vitrine precisa aparecer.
- **Busca:** campo de busca **dentro do destaque ou logo acima dele**, largura 560–640 px, com atalho `/`. Sugestões de "problemas do dia a dia" (rotuladas, sem autoplay).
- **Destaque editorial:** 1 projeto por vez + **seletor de 3–5 itens** (padrão Epic: pontos ou miniaturas), troca só por clique, com degradê inferior para o fundo (Netflix). Texto à esquerda em até 560 px: rótulo da vitrine (12–13 px, caixa alta, tracking +0,06em), nome (48–64 px), slogan (17–19 px), 1 CTA primário + 1 secundário fantasma.
- **Ordem sugerida (alinhada às vitrines do beta — D-036):** Destaque com busca → Lançamentos → Escolhas da equipe (tiles estilo Apple, 2 por linha) → Descobertas da semana → Por necessidade (chips) → Criadores. "Em alta", "Populares" e a fila de descoberta (Steam) entram com a ativação progressiva (complementos).
- **Contraste verificado (2026-12-15, cálculo local WCAG):** valores das paletas confirmados; P1 `subtle #737C96` = 4,8:1 sobre o fundo mas **3,7:1 sobre surface-3** → usar só sobre o fundo. Painel visual: `design/referencias/E-F2.1-painel.html`.

### 3.2 Cards
- **Proporção da capa:** **16:10** padrão (landscape, cabe captura web e capa gerada); **1:1** compacto (listas, busca em modo lista); **4:5** só em coleções visuais. Raio **12 px** no card e 8 px na mídia interna.
- **Informação mínima (máx. 4 linhas abaixo da capa):** nome (16–17 px/600, 1 linha) · slogan (14 px, 2 linhas) · criador ou categoria (13 px, muted) · **1** indicador (Pulso **ou** nota (n)) + 1 chip (preço/estágio). Texto fora da imagem (Airbnb/Raycast), nunca sobre a captura.
- **Capturas claras:** moldura "janela" (`surface-2`, borda 1 px `#FFFFFF14`, barra superior de 20 px com 3 pontos neutros), padding interno 8 px, `filter: brightness(.92)` opcional; captura em `object-fit: cover` ancorada no topo. Logo ou imagem fraca: **caixa neutra com `contain`** (padrão Pelando) sobre cor extraída da imagem a 12–16% de opacidade.
- **Quatro formatos no mesmo card (D-041) [H]:** moldura **16:10 única** em todas as vitrines, para manter o ritmo das fileiras (Netflix). Tratamento da imagem por formato: **software** → captura na moldura "janela"; **planilha/arquivo** → captura da planilha/documento na mesma moldura, com chip do aplicativo ("Excel · Sheets"); **jogo** → arte de capa em `cover` (as capas do itch.io são quase 5:4 e perdem pouco ao recortar); **livro/guia** → capa vertical (~2:3) em altura total, centralizada, com sombra leve de "objeto" sobre fundo tingido pela cor da capa (nunca recortada). O formato aparece só como texto na linha de metadados ("Livro · Finanças"), sem ícone grande nem cor própria. Na página do produto, a mídia aparece na proporção nativa.
- **Capa gerada:** fundo com 2 cores derivadas do nome (matiz por hash, L 18–28%), gradiente radial, nome em 28–40 px/700, categoria em 12 px; ruído a 3–4%.

### 3.3 Vitrines/carrosséis
- Rolagem nativa (`overflow-x:auto; scroll-snap-type:x mandatory; scroll-padding-inline: <margem>`); **4,3 a 4,6 cards visíveis** em 1280 px (cards de ~272–288 px, gap 16 px); no mobile, ~2,2 cards compactos (~160 px) ou ~1,15 card no formato destaque. Setas só no desktop, no hover da linha, com `aria-controls`. "Ver tudo" no título da vitrine. Largura do card por container query (padrão Spotify, mín. 220 px).
- No máximo **5–6 vitrines** na home antes do rodapé de descoberta; sem autoplay.

### 3.4 Busca e filtros
- **Resultados:** grade (padrão) ou lista densa (alternância, padrão BoaDica). Filtros em barra lateral de 264–280 px no desktop e folha inferior no mobile. **Todos na URL** (`?q=&cat=&preco=&estagio=&feito_com=`), aplicados por htmx (`hx-get`, `hx-push-url`, `hx-trigger="change, keyup changed delay:250ms"`).
- Chips de filtros ativos acima dos resultados + "Limpar". O botão da folha mobile mostra a contagem ("Mostrar 128", padrão Airbnb). Facetas com contagem entre parênteses.
- Ordenação: Relevância · Em alta · Mais bem avaliados · Novos · Preço.

### 3.5 Indicadores comunitários (três sinais, nunca misturados)
| Sinal | Pergunta | Forma | Cor |
|---|---|---|---|
| **Pulso** (temperatura, 7 dias) | Está em evidência agora? | Pílula com ícone de chama/onda + número; `data-level=frio/morno/quente` (padrão Pelando) | Frio: azul-acento a 70%; morno: texto padrão; quente: acento secundário âmbar |
| **Avaliação** | É bom? | ★ 4,6 (128); só com n ≥ 5 | Texto padrão; estrela em `text`, não em amarelo |
| **Popularidade** | Quantos usam? | "12 mil usuários" em texto muted (padrão Raycast) | Muted |

Limite: **1 sinal no card**, os 3 na página do produto.

### 3.6 Tema escuro
- **Níveis (lição Linear):** fundo → 3 superfícies com passos de **+3 a +4 pontos de L\*** cada, com leve matiz azul (evita o cinza "template" do VibeCoder). Bordas translúcidas brancas a 6–12%. Elevação = superfície mais clara, nunca sombra preta.
- **Texto:** primário ≥ 15:1; secundário 7–9:1; terciário (só metadados) ≥ 4,5:1. Nunca usar `#808080` puro.
- **Imagens claras:** moldura, brilho 0,92 opcional e véu `linear-gradient(to top, bg 0%, transparent 40%)` só no hero.
- **Tema claro:** fundo `#FFFFFF`/`#F6F7FB` com o mesmo acento escurecido (ver paletas).

### 3.7 Tipografia — candidatas livres (OFL)
| Fonte | Licença | Por quê | Risco |
|---|---|---|---|
| **Inter Variable** (com Inter Display, opsz) | OFL 1.1 | Usada pela Linear com pesos 510/680 e `cv01, ss03`; cobre pt/es; eixo opsz dá títulos "Apple-like" em 48–64 px | Muito comum (pode parecer genérica sem ajuste de tracking e pesos) |
| **Geist** + Geist Mono | OFL 1.1 | Desenho mais geométrico e técnico, mono irmã para dados técnicos; fica bem em −0,02em | Associada à Vercel; menos calor para o público geral |
| **Instrument Sans** (eixo de largura) | OFL 1.1 | Mais identidade nos títulos (largura condensada) com corpo neutro; usada pontualmente pela Raycast | Família menor; menos testada em UI densa |

**Recomendação [H]:** Inter Variable em tudo (títulos 600–680 com tracking −0,022em; corpo 400 em 16 px / 1,5; UI 510), + Geist Mono só para dados técnicos. Escala proposta: 12 · 13 · 14 · 16 · 18 · 20 · 24 · 32 · 40 · 48 · 64 (o hero sobe a 64; o atual 36/48 fica curto para "tipografia forte").

### 3.8 Cor — 3 paletas iniciais para avaliar (escuro; contraste estimado sobre o fundo)
**P1 "Índigo profundo" (recomendada para teste)**
| Token | Hex | Contraste |
|---|---|---|
| bg | `#07090F` | — |
| surface-1 / 2 / 3 | `#0E1220` / `#151A2B` / `#1D2338` | — |
| border | `#FFFFFF14` (≈ `#262D45`) | — |
| text / muted / subtle | `#EEF1F8` / `#A3ABC2` / `#737C96` | 17,5:1 / 8,7:1 / ~4,7:1 |
| primary | `#7C83FF` | 6,2:1 (texto de botão **escuro** `#07090F`: 6,2:1; branco só 3,2:1 ✗) |
| accent (Pulso/destaque raro) | `#FFB547` | 11,3:1 |
| claro: bg / text / primary | `#FFFFFF` / `#0E1220` / `#4A4FD8` | branco sobre primary 6,2:1 |

**P2 "Grafite Apple" (neutra, mínima)**
| bg `#0A0A0C` · surfaces `#131316` / `#1B1B1F` / `#242429` · text `#F5F5F7` (18,2:1) · muted `#A1A1AA` (7,7:1) · primary azul `#4DA3FF` (7,5:1; botão com texto escuro) · accent `#FF7A45` (7,6:1) |
|---|

**P3 "Nebulosa contida" (mais identidade)**
| bg `#0B0A14` · surfaces `#13121F` / `#1B1A2B` / `#252338` · text `#F3F1FA` (17,6:1) · muted `#A9A5C0` (8,2:1) · primary violeta `#9B87FF` (6,8:1) · accent âmbar `#F2B84B` (11,0:1) |
|---|

Semânticas (as três): sucesso `#4ADE80`→ dessaturar para `#5CC98A`, alerta `#E0A93B`, erro `#F07070`, sempre com fundo a 15% (padrão Raycast). Contrastes calculados pela fórmula WCAG de luminância relativa; **conferir com ferramenta** antes de aprovar.

### 3.9 Movimento
| Uso | Duração | Curva | Referência |
|---|---|---|---|
| Hover/cor/foco | 120 ms | `cubic-bezier(.2,0,0,1)` | Linear .1s; App Store .14s |
| Elevação de card, abas, chips | 200–220 ms | `cubic-bezier(.45,.05,.55,.95)` | Stripe abas .22s |
| Painéis, folha inferior, acordeão | 320–360 ms | entrada `cubic-bezier(.23,1,.32,1)`; saída `cubic-bezier(.4,0,1,1)` | Stripe .36s; Linear/Cosmos ease-out-quint |
| View Transition entre documentos (card → produto) | 250–300 ms | `cubic-bezier(.32,.94,.6,1)` | Netflix 250 ms |
| Troca do destaque | 500 ms crossfade | `cubic-bezier(.33,0,0,1)` | Netflix .5s |
Tudo cai para 0–1 ms (ou só opacidade) em `prefers-reduced-motion`. Sem movimento contínuo, exceto luz lenta do hero (≥ 20 s por ciclo, pausável).

### 3.10 Ambientação espacial moderada
1. **Luz de fundo:** 1–2 `radial-gradient` grandes (60–80vw) do primary a **6–10% de opacidade**, fixas no topo da página, sob o hero; nunca atrás de texto corrido.
2. **Ruído:** textura SVG `feTurbulence` em data-URI a **3–4%** (`mix-blend-mode: overlay`) para tirar o "banding" dos gradientes escuros.
3. **Profundidade:** níveis de superfície + borda superior 1 px a 8% branco ("aresta de luz", padrão `edge-glow` da Linear `#FFFFFF08`).
4. **Horizonte:** curva sutil (elipse de 1 px a 10% do primary) na base do hero, como linha de "órbita", no lugar de estrelas.
5. **Estrelas:** no máximo 20–40 pontos estáticos de 1 px a 20–40% **só no hero**, desligáveis.

### 3.11 Responsividade
- Breakpoints existentes (360/640/768/1024/1280/1536). Conteúdo até **1280 px** (entre Apple 1068, Stripe 1264 e Steam 1200); vitrines sangram até a borda da viewport com `scroll-padding` alinhado à margem.
- Margens: 16 px (≤640) · 24 px (≤1024) · 40 px (≤1280) · auto acima.
- Hero: texto empilhado sobre imagem no mobile; 2 colunas (texto | mídia) ≥1024.
- Cards por container query; alvos ≥ 44 px; folha inferior para filtros < 1024.

---

## 4. Perguntas de escolha visual para o dono

1. **Altura do destaque na 1ª dobra (desktop):** (a) ~45% · (b) **~55–62%** · (c) ~75% (Netflix). → **Recomendo (b).**
2. **Posição da busca na home:** (a) só no cabeçalho · (b) **campo grande dentro do destaque** · (c) faixa própria acima do destaque. → **(b)**: une pesquisa e descoberta.
3. **Troca do destaque:** (a) item único fixo do dia · (b) **3–5 itens com seletor manual** · (c) carrossel automático. → **(b)** ((c) já é vetado).
4. **Proporção e tratamento da capa (com os quatro formatos — D-041):** (a) **moldura 16:10 única, com tratamento por formato** (livro vertical centralizado sobre fundo tingido) · (b) proporção nativa por formato (livros 2:3 em fileiras próprias) · (c) 1:1 para todos · (d) 16:9 única. → **(a)**: mantém o ritmo das vitrines mistas e não recorta capas de livro; (b) só em vitrines de um único formato, se surgirem.
5. **Informação do card:** (a) mínima (nome + slogan) · (b) **nome, slogan, criador/categoria e 1 indicador** · (c) completa (nota, popularidade, preço, selos). → **(b).**
6. **Paleta para prototipar:** (a) **P1 Índigo profundo** · (b) P2 Grafite Apple · (c) P3 Nebulosa contida. → **(a)**, com P3 como variação no teste.
7. **Família tipográfica:** (a) **Inter Variable** · (b) Geist · (c) Instrument Sans nos títulos + Inter no corpo. → **(a)**; (c) se a identidade parecer genérica no teste.
8. **Peso dos títulos grandes:** (a) leve 300 (Stripe) · (b) **semibold 600–680 com tracking negativo** (Apple/Linear) · (c) bold 800. → **(b).**
9. **Raio de borda:** (a) 6–8 px (sóbrio) · (b) **12 px card / 8 px interno / pílula em chips** · (c) 16–24 px (macio). → **(b).**
10. **Forma do indicador "Pulso":** (a) **pílula com número e nível textual** · (b) só ícone colorido · (c) barra de calor. → **(a)**: não depende só de cor.
11. **Intensidade da ambientação espacial:** (a) só gradiente e ruído · (b) **gradiente, ruído, aresta de luz e linha de horizonte** · (c) acrescentar estrelas estáticas no hero. → **(b).**
12. **Visualização dos resultados de busca:** (a) só grade · (b) só lista · (c) **grade padrão com alternância para lista densa**. → **(c).**

## 5. Limitações
- **Netflix:** a área logada (browse, hover, Top 10 personalizado) não foi acessada. Esses padrões são [H]. Os valores [F] vêm da landing pública, da página pública de título e do Tudum.
- **Bloqueados por desafio anti-bot:** Behance e Epic Games Store (os hex da Epic podem ser da página de desafio). **Conteúdo via JS não executado:** 9GAG (abas), BoaDica (mosaico), VibeCoder (/browse, Market), Pelando (lista de ofertas; os estilos foram extraídos), Pinterest (grade).
- Fontes proprietárias (SF Pro, Netflix Sans, Airbnb Cereal, Söhne, Spotify Mix, Pin Sans, Motiva) servem só de referência; as candidatas do §3.7 são OFL.
- Contrastes estimados por cálculo manual de luminância. Validar com ferramenta (ex.: APCA/WCAG) na F2.
- Links marcados [?] não foram abertos nesta sessão. As especificações de cápsula da Steam estão a conferir no link oficial.
- Sites mudam com frequência. Valores válidos em 2026-12-15.
- Os CSS são minificados e contêm muitas variantes; os valores mais frequentes foram tomados como representativos [H].
