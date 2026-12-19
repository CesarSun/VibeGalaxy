# Benchmarking de plataformas — VibeGalaxy

**Objetivo:** identificar padrões de descoberta, reputação, compra, distribuição e experiência do vendedor que o VibeGalaxy (marketplace web responsivo de soluções digitais de devs independentes e *vibe coders*, internacional desde o lançamento — inglês principal, pt-BR e es; revisado em 2026-12-14 conforme D-014) deve incorporar, adaptar ou evitar.
**Data:** 2026-12-14
**Método:** pesquisa em fontes públicas (WebSearch/WebFetch) com preferência por fontes oficiais (newsrooms, help centers, docs de desenvolvedor). Fontes de terceiros são indicadas como tal. Não houve teste de uso logado, compra real nem entrevistas.

**Legenda**
- **[F]** fato verificado em fonte citada (seção 6).
- **[H]** hipótese ou inferência nossa (recomendação, leitura de padrão).
- **[?]** não verificado nesta pesquisa: conhecimento prévio do padrão, fonte de terceiros conflitante ou dado não encontrado.

> Observação: padrões de interface conhecidos (ex.: layout de vitrines) que não foram reverificados em fonte nesta sessão aparecem como [?]. Use-os como ponto de partida para teste, não como fato.

---

## Correções de 2026-12-14

**Lição de método:** a versão anterior afirmou que "VibeCoder Market" e "CodeBazaar" não existiam porque a busca não os encontrou. **Falha de busca ou de acesso não prova inexistência.** Os dois domínios (vibecoder.market e codebazaar.io) estão no ar e não aparecem nos buscadores usados. Regra a partir de agora: se um nome não for encontrado, registrar "não localizado pelo método X em [data]" como [?] e pedir a URL. Nunca registrar "não existe" como [F].

O que mudou:
1. **2.14 VibeCoder.Market** e **2.15 CodeBazaar**: as seções "não encontrado" foram substituídas pela análise dos sites reais. O CodeBazaar é brasileiro (foro em São Paulo, PIX, BRL) e é o concorrente mais próximo do VibeGalaxy no Brasil.
2. **Nova seção "Concorrentes diretos (2025–2026)"**, depois da 2.19.
3. **Google Play:** a faixa de 10% sobre o primeiro US$1M/ano foi confirmada no Play Console Help. O Brasil entra no "resto do mundo", com prazo até 30/09/2027 [F, oficial].
4. **GitHub Marketplace:** a taxa de 5% está em vigor no Developer Agreement atual e não só no anúncio de 2021. Plano pago exige *verified publisher* [F, oficial].
5. **ChatGPT Apps:** pelas diretrizes oficiais, é **proibido vender bens digitais** (assinaturas, conteúdo, tokens, créditos). Só é permitido comércio de bens físicos com checkout externo, e não pode haver anúncios [F, oficial]. Antes estava como "regra atual não confirmada".
6. **Lemon Squeezy:** o encerramento foi confirmado pelo blog oficial (antes a fonte eram terceiros). **Stripe Managed Payments** cobra 3,5% sobre o processamento, segundo a página oficial, e a versão brasileira da página mostra "Indisponível no seu país" [F, oficial]. A tarifa promocional de 1,5% para quem migra continua [F, terceiros].
7. **Microsoft Store:** o Microsoft Learn confirma 0% só para apps que não são jogos e usam comércio próprio; 15% apps / 12% jogos no comércio Microsoft [F, oficial].
8. **Envato 50%:** o anúncio oficial não foi localizado. A página oficial encontrada é de 2023 e não trata do assunto. O dado continua [F, terceiros], com várias fontes concordando.
9. **Epic Games Store:** não foi possível reverificar (HTTP 403 nas páginas oficiais em 2026-12-14). Mantido conforme a versão anterior.
10. Gumroad, Polar.sh e Apple (Brasil) foram reverificados nas fontes oficiais, sem mudança.

---

## 1. Tabela-resumo

| Plataforma | Modelo | Ponto forte para o VibeGalaxy | Taxa / comissão (dez/2026) |
|---|---|---|---|
| Google Play | Loja de apps Android | Rating ponderado pela recência; programas de taxa reduzida | Nova estrutura: 10% até US$1M/ano; 20–25% acima; +5% se usar billing Google (EUA/UK/EEE desde 30/06/2026; resto do mundo até set/2027) [F] |
| Apple App Store | Loja curada de apps iOS | Revisão prévia e confiança; páginas de produto padronizadas | Brasil (desde 18/06/2026): 10% (Small Business) ou 21% + 5% se usar IAP; 15% em link externo [F] |
| Microsoft Store | Loja Windows (apps + jogos) | Cadastro gratuito; 0% para app não-jogo com comércio próprio | 0% com comércio próprio (apps); 15% apps / 12% jogos com comércio Microsoft [F] |
| Steam | Loja de jogos PC + comunidade | Tags de usuários, reviews com anti-*review bomb*, reembolso simples | 30% / 25% (>US$10M) / 20% (>US$50M); US$100 por app, recuperável [F, terceiros] |
| Epic Games Store | Loja de jogos/apps PC | Taxa agressiva para pequenos | 0% sobre o 1º US$1M por produto/ano; depois 12% [F] |
| Mercado Livre | Marketplace geral BR | Reputação do vendedor (termômetro), confiança do comprador BR | 10–14% (Clássico) / 15–19% (Premium), por categoria [F, terceiros] |
| Amazon | Marketplace + varejo | Reviews com "compra verificada", Q&A, recomendações | Varia por categoria; Appstore Android encerrado em 20/08/2025 [F] |
| Netflix | Streaming por assinatura | Vitrines personalizadas e Top 10 com critério público | n/a |
| Airbnb | Marketplace de serviços | Review duplo-cego, selo baseado em métricas | n/a (não pesquisado) |
| Product Hunt | Lançamentos + comunidade | Ritual de lançamento diário, página permanente de produto | Gratuito [F] |
| itch.io | Loja indie aberta | Divisão de receita escolhida pelo criador; "pague quanto quiser" | Padrão 10%, ajustável de 0% a 100% [F] |
| Gumroad | Loja de criadores / MoR | Checkout simples; merchant of record | 10% + US$0,50 venda direta; 30% via Discover [F] |
| GitHub | Marketplace, Explore, Trending, Sponsors | Credibilidade técnica; Sponsors; trending por tempo/linguagem | Marketplace 5% [F, Developer Agreement, revisado em 2026-12-14]; Sponsors 0% contas pessoais, até 6% organizações [F] |
| VibeCoder.Market (revisado em 2026-12-14) | Vitrine e comunidade de apps *vibe-coded* + área de compra e venda de apps com escrow | "Promover" e "vender" no mesmo lugar; filtro por estágio de maturidade | "Free to list under $1K"; acima disso, não publicado [F, site] |
| CodeBazaar (revisado em 2026-12-14) | Marketplace BR de código-fonte de apps prontos feitos com IA (.zip com front, back e SQL) | Filtro por ferramenta de IA (Lovable, Claude Code, Cursor...); mediação de reembolso | 30% (autor recebe 70% do líquido) [F, termos do autor] |
| Polar.sh (extra) | MoR para devs | Checkout e licenças para software; planos | 5% + US$0,50 (Starter) a 3,4% + US$0,30 (Scale); +1,5% cartão não-EUA [F] |
| Chrome Web Store (extra) | Loja de extensões | Limite de publicação por qualidade; rating por recência | US$5 único [F] |
| Claude Directory / ChatGPT Apps (extra) | Diretórios de conectores, plugins e apps de IA | Níveis "verificado" e "comunidade"; analytics para dev | Gratuito para listar; ChatGPT Apps proíbe vender bens digitais (revisado em 2026-12-14) [F] |
| Envato / CodeCanyon (extra) | Marketplace de templates e scripts | Catálogo de código pronto; revisão de qualidade | 50% fixo de taxa do autor desde 01/07/2026 [F, terceiros] |

---

## 2. Plataformas

### 2.1 Google Play Store
**Observar:** acordo com a Epic (mar/2026) reabriu a estrutura de taxas e criou o programa *Registered App Stores* [F]. A estrutura vigente é escalonada por receita anual: 10% sobre o primeiro US$1M/ano (vale também para billing alternativo e links externos) e 20% (instalações novas) ou 25% (existentes) acima disso. Há billing fee separada de 5% em EUA/UK/EEE. O Brasil entra na fase "resto do mundo", até 30/09/2027 [F, Play Console Help e Android Dev Blog; revisado em 2026-12-14]. As datas para Austrália, Japão e Coreia divergem entre as páginas oficiais [?]. Página de produto com seção de segurança de dados, rating por país/dispositivo e acesso antecipado/pré-registro [?].
- **Incorporar:** taxa menor para pequenos (faixa até US$1M); separar "taxa de serviço" de "taxa de processamento" na comunicação ao vendedor [F→H]; seção padronizada "Dados e permissões" na página do produto [H].
- **Adaptar:** pré-registro/lista de espera como recurso de lançamento [?→H]; programas com taxa reduzida em troca de requisitos de qualidade [H].
- **Evitar:** estrutura de taxas com muitas variantes (instalação nova vs. existente, programa A/B, região); difícil de explicar [H].

### 2.2 Apple App Store
**Observar:** no Brasil (acordo com o CADE, iOS 26.5, 18/06/2026): pagamento alternativo e link externo permitidos ao lado do IAP; lojas alternativas autorizadas; apps fora da loja passam por *Notarization*, revisão mais leve [F]. Para menores de 18 anos, sem link externo de compra e com bloqueio parental em pagamento alternativo [F]. A Apple declara que não reembolsa compras feitas fora do IAP [F].
- **Incorporar:** revisão em dois níveis: revisão completa para selo e verificação básica para listagem [F→H]; proteção reforçada de compra para menores [H].
- **Adaptar:** rótulos de privacidade padronizados para apps web e SaaS [?→H].
- **Evitar:** taxa de 21% + 5% como referência de preço; para indies brasileiros é percebida como alta [H].

### 2.3 Microsoft Store
**Observar:** cadastro gratuito para indivíduos (set/2025) e empresas (mai/2026), com verificação por documento e selfie [F]. Aceita Win32, PWA, Electron etc. sem mudar código [F]. App não-jogo com comércio próprio fica com 100% da receita [F].
- **Incorporar:** **cadastro gratuito com KYC leve (documento + selfie)** [F→H]; "traga seu checkout" com taxa zero ou mínima para quem só quer vitrine [H].
- **Adaptar:** aceitar muitos formatos de entrega (link web, PWA, instalador, repositório) sem obrigar a reempacotar [H].
- **Evitar:** loja percebida como vazia; vitrine com pouca curadoria editorial [?].

### 2.4 Steam
**Observar:** reviews são marcadas como "recomendo/não recomendo"; janelas de *review bomb* fora do tema são retiradas da nota (as reviews continuam visíveis), e o usuário pode desativar o filtro [F]. Há um filtro de utilidade que rebaixa memes e reviews de uma palavra [F]. O reembolso vale por 14 dias e menos de 2 h de uso; assinaturas, 48 h [F]. Também existem tags de usuários, fila de descoberta, curadores e wishlist com aviso de desconto [?].
- **Incorporar:** **política de reembolso simples e mensurável** (ex.: 7 dias + critério de uso) [F→H]; nota resumida em rótulo ("Muito positivas") com nota recente separada da nota total [?→H]; wishlist com alerta de lançamento/desconto [?→H].
- **Adaptar:** tags da comunidade com moderação; "curadores" como listas assinadas por devs/criadores conhecidos [H].
- **Evitar:** taxa de 30% para pequenos; volume sem curadoria (milhares de lançamentos por ano dificultam a descoberta) [H].

### 2.5 Epic Games Store
**Observar:** 0% de taxa sobre o primeiro US$1M de receita líquida por produto, por ano (reinicia em 1º/jan), depois 88/12 [F]. Webshops próprios [F].
- **Incorporar:** **faixa de taxa zero ou mínima para iniciantes** como argumento de aquisição de vendedores [H].
- **Adaptar:** limite em BRL proporcional ao mercado (ex.: primeiros R$ X mil/ano) [H].
- **Evitar:** exclusividade como condição de vantagem (o *First Run* é opcional, mas gera atrito na comunidade) [?].

### 2.6 Mercado Livre
**Observar:** a reputação do vendedor é um **termômetro de cores** calculado nos últimos 60 dias (ou 365 dias com poucas vendas), com base em reclamações, cancelamentos e atrasos. O selo MercadoLíder soma volume e tempo de casa [F, terceiros; percentuais divergem]. A API documenta `claims_rate` [F]. Dois tipos de anúncio: Clássico (mais barato) e Premium (parcelamento sem juros, mais exposição) [F, terceiros].
- **Incorporar:** **reputação do vendedor separada da nota do produto**, com métricas operacionais (tempo de resposta a suporte, taxa de reembolso, uptime do SaaS) [H]; parcelamento e Pix como padrão de checkout BR [H].
- **Adaptar:** "anúncio Premium" vira **plano de destaque transparente** e rotulado como patrocinado [H].
- **Evitar:** exposição vinculada à taxa paga sem rótulo claro [H].

### 2.7 Amazon
**Observar:** reviews com "compra verificada", programa Vine (reviews independentes de produtos cedidos, sem garantia de nota positiva) [F, terceiros]. A regra da FTC (2024) proíbe reviews falsas, inclusive geradas por IA, com multa por violação; a FTC enviou cartas de advertência em dez/2025 [F]. O Appstore Android foi encerrado em 20/08/2025 [F]. Recursos conhecidos: "quem comprou também comprou", perguntas e respostas, resumo de reviews por IA [?].
- **Incorporar:** **selo "compra verificada"** e review só de quem comprou ou instalou [H]; política explícita contra review incentivada (inspirada na regra FTC) [F→H].
- **Adaptar:** programa tipo Vine: testadores convidados recebem licença e escrevem review rotulada como "acesso cedido" [H].
- **Evitar:** página de produto poluída com anúncios e variantes [?].

### 2.8 Netflix
**Observar:** o Top 10 tem critério público: views = horas assistidas ÷ duração, semana de segunda a domingo, publicado às terças [F]. Netflix admite que "não existe métrica perfeita" [F]. Fileiras temáticas personalizadas e arte personalizada [?].
- **Incorporar:** **rankings com critério explicado na própria página** (janela de tempo + métrica) [F→H].
- **Adaptar:** home em fileiras ("Porque você instalou X", "Novos em agentes de IA") [?→H].
- **Evitar:** personalização opaca sem opção de ver o catálogo neutro [H].

### 2.9 Airbnb
**Observar:** review em duas vias, com 14 dias para enviar; nenhuma das partes vê a avaliação da outra antes de enviar a sua (fica oculta até ambos enviarem ou o prazo acabar) [F]. Para o selo *Guest Favorite*, o mínimo é de 5 reviews em 4 anos, mas os critérios completos não são públicos [F]. Wishlists nomeadas e compartilháveis [?].
- **Incorporar:** **resposta pública do dev à review** e janela de review após um uso mínimo [H]; elegibilidade mínima para selos (n reviews, recência) [F→H].
- **Adaptar:** listas de favoritos nomeadas e compartilháveis ("Stack para minha agência") [?→H].
- **Evitar:** selo com critério opaco [F→H].

### 2.10 Product Hunt
**Observar:** lançamento grátis, entra no ar às 00:01 PT [F]. **O destaque é editorial**: a equipe escolhe o que vai ao leaderboard, cumprir as diretrizes não garante destaque, e a decisão é em geral final [F]. A posição depende de pontos, comentários, tempo desde o lançamento e outros sinais, com fórmula não divulgada "para evitar manipulação" [F]. Compra de votos leva a remoção e ban; só contas pessoais com e-mail verificado lançam [F]. Depois do dia de lançamento, o produto fica numa página permanente [F]. Não destaca produtos que não dá para usar já (waitlist/beta fechado) [F]. Houve um teste de "leaderboard aleatório" [F, data incerta]. Há crítica recorrente à falta de transparência do destaque [F, fóruns].
- **Incorporar:** **"lançamento" como evento**: data marcada, página permanente, comentários do maker, selo "Produto do dia/semana" [F→H]; exigir que o produto esteja utilizável para ir ao destaque [F→H].
- **Adaptar:** curadoria editorial com **critérios publicados e motivo de recusa** [H]; separar fila de "todos os lançamentos" da vitrine destacada, mas sem escondê-la [F→H]; fuso de Brasília [H].
- **Evitar:** dinâmica de "caça a upvotes" e grupos de voto; fórmula 100% secreta [H].

### 2.11 itch.io
**Observar:** desde 2015, o criador define a fatia da plataforma (padrão de 10%, de 0% a 100%) [F]. Aceita preço mínimo e "pague quanto quiser" [F]. Recursos conhecidos: game jams, devlogs, bundles beneficentes [?].
- **Incorporar:** **"pague quanto quiser" com preço mínimo** (bom para e-books, scripts, templates) [F→H]; devlog/changelog como conteúdo de descoberta [?→H].
- **Adaptar:** opção de o dev "gorjetar" a plataforma acima da taxa mínima [H]; *jams* temáticos ("Hackathon VibeGalaxy") [?→H].
- **Evitar:** home caótica e qualidade muito heterogênea sem filtros de qualidade [?].

### 2.12 Gumroad
**Observar:** cobra 10% + US$0,50 em venda direta e 30% em venda vinda do Discover; atua como merchant of record (impostos) desde 01/01/2025; sem mensalidade [F]. Um terceiro relata mínimo de saque de US$100 desde mar/2026 [?].
- **Incorporar:** **taxa diferenciada por origem da venda**: menor quando o dev traz o cliente (link próprio), maior quando a venda vem da descoberta da plataforma [F→H].
- **Adaptar:** MoR para o Brasil (nota fiscal, impostos) como serviço central da plataforma [H].
- **Evitar:** taxa fixa em dólar que pesa em ticket baixo [H].

### 2.13 GitHub (Marketplace, Explore, Trending, Sponsors)
**Observar:** o Trending tem janelas diária, semanal e mensal e filtro por linguagem. O critério não é divulgado (estrelas e outros sinais com peso de recência) [F]. Marketplace: taxa de 5%; o GitHub repassa 95% em USD, conforme o Developer Agreement atual. Plano pago exige organização *verified publisher* [F, oficial; revisado em 2026-12-14]. Sponsors: 0% para patrocínio de conta pessoal; até 6% para organizações (3% processamento + 3% serviço) [F].
- **Incorporar:** **Trending por janela de tempo e por categoria/stack** [F→H]; patrocínio recorrente ao dev (apoio sem compra) [F→H]; vínculo com o repositório (estrelas, último commit, licença) como sinal de confiança [H].
- **Adaptar:** login/verificação via GitHub para provar autoria do código [H].
- **Evitar:** ranking só por estrelas/likes, fácil de manipular [H].

### 2.14 VibeCoder.Market (https://vibecoder.market/) — revisado em 2026-12-14
> A versão anterior dizia "não encontrado". Estava errado: o site está no ar (ver "Correções de 2026-12-14").

**(a) Existência:** o site está no ar e responde. O título é "Promote, Buy & Sell Vibe-Coded Apps — VibeCoder.Market", e o rodapé diz "© 2026 VibeCoder.Market" [F, site]. Ele aparece em busca web pelo nome completo com ponto, mas não pelo nome sem o ".Market" [F].

**(b) Operação comercial:**
- O site tem as páginas Home, Explore (/browse), Market (/marketplace), Submit (/submit), Buy & Sell (/buy-sell), Terms e Privacy [F, site].
- Os Termos (atualizados em 01/01/2026) e a Política de Privacidade (17/03/2026) **não nomeiam pessoa jurídica, endereço nem foro**. O contato é um e-mail de outro domínio (askraa.ai), que não foi identificado na busca [F, site].
- A Privacidade cita Stripe (pagamentos), login Google/GitHub e Resend (e-mail) [F, site].
- A home anuncia "Escrow-protected deals. Verified revenue. Free to list under $1K." Não há detalhe de taxa acima de US$1K, provedor de escrow ou método de verificação de receita [F, site].
- **Não foi observado produto com preço, checkout em funcionamento nem transação** [?]. /marketplace e /buy-sell retornaram 404 para o cliente HTTP, e /submit veio vazio. É provável que o site seja uma SPA renderizada em JavaScript, o que o WebFetch não executa [H].

**(c) Volume:** nenhum número de usuários, apps ou transações aparece no HTML obtido. A seção "What's Hot Right Now" e a lista do /browse vieram vazias (filtros "Built With" e "Builder" sem opções) [F, observado]. Isso pode ser só falta de renderização de JS, então o **volume real é [?]**.

**(d) Relevância de mercado:** não foram encontradas menções independentes (imprensa, Product Hunt, Reddit, X) com esse nome [F, ausência em busca em 2026-12-14; não prova irrelevância]. Não foi consultada fonte pública de tráfego (Similarweb e similares) [?]. A Wayback Machine estava inacessível pela ferramenta [?].

**Análise**
- **Proposta:** "The home for vibe-coded apps". Junta três coisas: vitrine comunitária (explorar, revisar, colecionar apps), submissão de apps e compra e venda do app como ativo (venda do negócio/projeto, com escrow e receita verificada) [F, site]. O modelo lembra Product Hunt + Flippa/Acquire voltado a *vibe coders* [H].
- **Monetização:** listagem grátis para negócios abaixo de US$1K; acima disso, a taxa não é publicada [F/?].
- **Tipos de produto:** apps (web), sem outros tipos declarados [F].
- **Descoberta:** "What's Hot", busca, filtros por **estágio de maturidade (design / prototype / production)**, ferramenta usada ("Built With") e builder, além de ordenação (opções não visíveis) [F, site].
- **Página de produto e perfil do vendedor:** não observados [?].
- **Confiança:** os Termos exigem que o app funcione, esteja descrito com precisão e não tenha código malicioso; proíbem spam, metadados enganosos e reviews falsas [F, site]. O escrow é anunciado, mas o provedor não é identificado [?]. A ausência de pessoa jurídica identificada é um sinal fraco de confiança [H].
- **Incorporar:** filtro por **estágio de maturidade** (protótipo × produção) e por **ferramenta de IA usada**. Os dois são relevantes para *vibe coders* e combinam com o campo "Funciona com"/"Feito com" já previsto [F→H].
- **Adaptar:** venda do app como ativo (transferência de código + domínio + receita verificada via Stripe e similares) como **categoria futura**, separada da venda de licenças [H].
- **Evitar:** home com seções vazias e alegações sem detalhe (escrow e receita verificada sem explicação); termos sem empresa identificada. O VibeGalaxy deve publicar razão social, foro e provedor de pagamento [H].

### 2.15 CodeBazaar (https://codebazaar.io/) — revisado em 2026-12-14
> A versão anterior dizia "não encontrado". Estava errado: o site está no ar (ver "Correções de 2026-12-14").

**(a) Existência:** o site está no ar ("Buy ready-made apps. Built with vibe-coding."), com rodapé "© 2026 CodeBazaar. Built for vibe-coders." [F, site]. Não aparece nos buscadores usados [F, ausência em busca].

**(b) Operação comercial:**
- O site tem páginas operacionais: catálogo com 12 categorias e filtros, área de venda (/sell), painel do autor, tickets de suporte e páginas de Termos, Termos do Autor, Reembolso e Privacidade [F, site].
- Pelos Termos (atualizados em 18/06/2026), a lei aplicável é a **brasileira, com foro em São Paulo/SP**. Pagamentos por **Stripe, Mercado Pago e PIX**, preços em BRL e/ou outras moedas [F, site].
- **Não há razão social nem CNPJ.** O contato jurídico é legal@codebazaar.app, e o domínio codebazaar.app não resolveu no DNS em 2026-12-14 (pode ter só registro MX) [F/?].
- Parte das categorias aparece em português ("IA & Automação", "Educação"), o que indica origem brasileira com interface parcialmente em inglês [F→H].
- **Não foi observado produto à venda:** /browse mostra "0 apps available", e "Top sellers" e "Just published" mostram "Coming soon. Be the first to publish an item here." [F, observado]. Não houve teste de checkout (proibido criar conta) [?].

**(c) Volume:** **0 itens publicados** no catálogo obtido em 2026-12-14 [F, observado; pode ser estado sem JS, mas o texto "0 apps available" e os blocos "Coming soon" sugerem pré-lançamento ou lançamento recente [H]]. Nenhum número de usuários foi declarado.

**(d) Relevância de mercado:** não foram encontradas menções independentes [F, ausência em busca]. Tráfego: não consultado [?]. Hoje a relevância é de **ameaça potencial**, não atual: é o concorrente com proposta e mercado (Brasil + vibe coders) mais próximos do VibeGalaxy [H].

**Análise**
- **Proposta:** venda de **código-fonte completo de apps prontos** feitos com ferramentas de IA, num único .zip com front-end, back-end, banco e migrations. Entrega automática, "Lifetime license", "Code + SQL included" e "Author support" [F, site]. É um "CodeCanyon para vibe coders" [H].
- **Monetização:** o autor fica com **70% do valor líquido**, e a plataforma com 30%. "Valor líquido" é o bruto menos as taxas do gateway, os impostos retidos e os reembolsos [F, Termos do Autor]. O repasse é mensal (5º dia útil) por PIX ou transferência internacional, com mínimo de R$100. O saldo fica retido por **30 dias** por causa de reembolso e chargeback. O autor não tem exclusividade e mantém o copyright [F].
- **Tipos de produto:** apps completos. Categorias: SaaS, Dashboards & Admin, E-commerce, IA & Automação, Landing & Marketing, CRM & ERP, Social & Comunidade, Fintech, Dev Tools, Educação e Produtividade [F].
- **Descoberta:** filtro por categoria e por **ferramenta de origem** (Lovable, Claude Code, Cursor, Bolt.new, v0, Windsurf, Replit, Outro); ordenação por mais recentes, mais vendidos, mais bem avaliados e preço; blocos "Top sellers" e "Just published". Não foi vista caixa de busca [F, site].
- **Página de produto e perfil do vendedor:** não observados (catálogo vazio) [?].
- **Confiança:**
  - Revisão editorial de função, segurança e qualidade. A página /sell fala em "48 horas em média", e os Termos do Autor em "até 5 dias úteis". **As duas páginas se contradizem** [F].
  - Proibidos: código malicioso, plágio, item abandonado, manipulação de reviews e autocompra [F].
  - **Reembolso:** pedido em até 30 dias, só por motivo objetivo (não funciona e o autor não corrige em cerca de 10 dias úteis, diverge da descrição, malware, violação de PI, cobrança duplicada, fraude). "Mudei de ideia" não dá direito. Fluxo: ticket → autor responde em 5 dias úteis → **"CodeBazaar Mediation"** decide em 10 dias úteis. Reembolso aprovado revoga a licença [F, site].
  - Risco [H]: a política de "não reembolsável após download" pode conflitar com o direito de arrependimento do CDC (art. 49) para consumidor final [?, validar juridicamente].
- **Incorporar:**
  - **Filtro por ferramenta de IA de origem** [F→H].
  - **Fluxo de disputa em etapas com prazos públicos** (autor → mediação da plataforma) [F→H].
  - **Retenção de saldo de 30 dias** como proteção contra chargeback [F→H].
  - Repasse por PIX [F→H].
  - Lista objetiva de motivos de reembolso [F→H].
- **Adaptar:**
  - Taxa: os 30% estão acima da faixa competitiva (0–10% + fixo, seção 4). Isso deixa espaço para o VibeGalaxy entrar com taxa menor [H].
  - Mínimo de saque de R$100: alto para ticket baixo [H].
  - "Lifetime license" genérica: o VibeGalaxy deve ter licenças padronizadas (pessoal/comercial/estendida) [H].
- **Evitar:**
  - Lançar com catálogo vazio e blocos "Coming soon" [H].
  - Prazos contraditórios entre páginas [F→H].
  - Domínio de contato que não resolve [F→H].
  - Termos sem razão social [H].
  - Vender código gerado por IA sem exigir declaração de licenças de dependências e dos termos da ferramenta geradora [H].

### 2.16 Polar.sh (extra: loja/MoR para devs)
**Observar:** planos lançados em mai/2026: Starter (grátis, 5% + 50¢), Pro (US$20/mês, 3,8% + 40¢), Growth (US$100/mês, 3,6% + 35¢) e Scale (US$400/mês, 3,4% + 30¢). Cartão fora dos EUA paga +1,5%, e cada disputa custa US$15 [F]. **Contexto:** o Lemon Squeezy (Stripe) fechou novos cadastros em 16/11/2026 e para de processar pagamentos em 31/03/2027, sem prorrogação. A ferramenta de migração abriu em 02/12/2026 [F, blog e docs oficiais; revisado em 2026-12-14]. O destino natural é o Stripe Managed Payments: +3,5% sobre o processamento Stripe, sem mensalidade [F, oficial]. **A página brasileira da Stripe mostra o Managed Payments como "Indisponível no seu país"** [F, oficial], então dev brasileiro pode não ter MoR da Stripe [H].
- **Incorporar:** chaves de licença, entrega de arquivos e acesso a repositório privado como tipos de entrega nativos [?→H].
- **Adaptar:** planos para o vendedor (taxa menor com mensalidade) só após a escala [F→H].
- **Evitar:** depender de um único MoR estrangeiro: o fechamento do Lemon Squeezy mostra o risco [F→H].

### 2.17 Chrome Web Store (extra)
**Observar:** cadastro de US$5 uma única vez [F]. Atualização de 20/08/2026: testes automáticos de instalação já no rascunho, **limite de publicação por publisher (padrão de 2 extensões, que cresce com qualidade e uso)**, rating que pesa mais as reviews recentes e **fim do selo "Featured"** (o rating passa a ser o principal sinal) [F]. O selo de *publisher* estabelecido exige site verificado [F].
- **Incorporar:** **validação automática no envio** (link funciona, demo abre, arquivo íntegro, sem malware) antes da revisão humana [F→H]; nota ponderada por recência [F→H].
- **Adaptar:** limite de publicações para contas novas, que cresce com a reputação (antispam) [F→H].
- **Evitar:** selo editorial genérico que perde significado [F→H].

### 2.18 Diretórios de IA: Claude Directory e ChatGPT Apps (extra)
**Observar:** o Claude Directory recebe envios de qualquer usuário de plano pago (portal desde 25/09/2026), de dois tipos: conector MCP ou *plugin bundle* (MCP + skills num repositório GitHub). Skills não são enviadas avulsas [F]. Há dois níveis: **"Verified"** (revisor testa cada ferramenta) e **"community"** (só checagens automáticas); o dev acompanha o status e vê analytics de uso [F]. Há relato de mais de 2.000 itens [F, terceiro]. ChatGPT Apps: envios abertos desde 17/12/2025, com revisão e diretório com destaques [F]. **Revisado em 2026-12-14:** as diretrizes oficiais de envio proíbem vender produtos ou serviços digitais (assinaturas, conteúdo, tokens, créditos), direta ou indiretamente. Só é permitido comércio de bens físicos, com checkout externo no domínio do dev. O app não pode exibir planos nem promover upgrade (usuário com conta paga existente pode entrar e usar o que já tem), e anúncios são proibidos [F, oficial]. O Instant Checkout está em beta, restrito a parceiros [F].
- **Incorporar:** **dois níveis de confiança visíveis (Verificado × Comunidade)** [F→H]; categoria nativa para agentes, skills, MCPs e prompts, com campo "funciona com" (Claude, ChatGPT, Cursor etc.) [H].
- **Adaptar:** instalação "1 clique" ou copiar a configuração para MCPs e skills [H].
- **Evitar:** diretório sem monetização para o dev: é a lacuna que o VibeGalaxy pode ocupar [H].

### 2.19 Envato / CodeCanyon (extra)
**Observar:** relatos de que, desde 01/07/2026, a taxa do autor passou a ser fixa em 50% e a exclusividade acabou [F, terceiros, várias fontes concordantes]. Em 2026-12-14 o anúncio oficial não foi localizado; a página oficial do Author Hub encontrada é de 2023 e não trata do assunto [?]. Catálogo grande de scripts e templates, com revisão de qualidade na entrada e licença regular/estendida [?].
- **Incorporar:** **licenças padronizadas** (pessoal / comercial / estendida) explicadas em linguagem simples [?→H].
- **Adaptar:** revisão de qualidade na entrada para templates e código (padrões mínimos de documentação) [H].
- **Evitar:** taxa de 50%: abre espaço para migração de autores [H].

---

## Concorrentes diretos (2025–2026)
Levantamento rápido, sem aprofundar (consulta em 2026-12-14). Nenhum deles mostrou tração relevante verificável. Os números de tração são apenas os exibidos pela própria fonte.

| Nome | URL | Uma linha | Evidência |
|---|---|---|---|
| VibeCoder.Market | https://vibecoder.market/ | Vitrine + compra e venda de apps vibe-coded com escrow (ver 2.14) | [F, site] |
| CodeBazaar | https://codebazaar.io/ | Venda de código-fonte de apps prontos; BR, 30% de taxa (ver 2.15) | [F, site] |
| VibeCode Market | https://vibecode.market/ | Venda de utilitários, scripts, templates e extensões feitos com IA, com bounties; Stripe Connect. **O FAQ se contradiz: 5% e 10% de taxa** (+ Stripe 2,9% + US$0,30) | [F, site] |
| Vibe Codors | https://www.vibecodors.com/ | Classificados de projetos feitos com IA; "No fees, zero commission", sem aprovação e sem escrow; contato direto | [F, site] |
| VibeMarketplace | https://www.vibemarketplace.io/ | Compra e venda de *startups* vibe-coded; receita verificada via Stripe, Lemon Squeezy, RevenueCat ou Shopify; ofertas e escrow; taxa não publicada; contato por Gmail | [F, site] |
| Vibe Marketplace by Greta | https://greta.sh/ | Criadores vendem apps, sites e componentes UI feitos no Greta. Lançou no Product Hunt em 08/03/2026 e ficou em #2 do dia | [F, Product Hunt] |
| VIBE App Store | https://www.producthunt.com/products/vibe-app-store | Launchpad e marketplace de apps indie com ferramentas de marketing e influenciadores (lançado em jan/2026; declara "21+ apps") | [F, Product Hunt via busca; número declarado] |
| Vibe Coded (vibecoded.shop) | https://vibecoded.shop/ | Marketplace de projetos feitos com IA (jan/2026). **O domínio hoje redireciona (301) para outro site (collabonly.com)**, o que sugere descontinuação | [F, observado] |
| VibeCoding.Market | https://www.producthunt.com/products/vibecoding-market | Venda de projetos abandonados ou fracassados (jun/2025) | [F, Product Hunt] |
| vAppHunt | https://www.producthunt.com/products/vapphunt | Diretório de descoberta de apps vibe-coded, sem venda (jan/2026) | [F, Product Hunt via busca] |
| Strawbery | https://www.producthunt.com/products/strawbery | Marketplace que conecta vibe coders a devs para terminar features (jan/2026) | [F, Product Hunt via busca] |
| Vibe Market | https://www.producthunt.com/products/vibe-market | Grade visual de produtos feitos com IA | [F, Product Hunt] |
| Adjacentes: Acquire.com, Flippa, Microns | — | Compra e venda de micro-SaaS/negócios; concorrem só na futura categoria "app como ativo" | [?, não reverificados] |

**Leitura [H]:** o nicho está fragmentado em dezenas de projetos pequenos, a maioria lançada entre jan e mar/2026, sem catálogo relevante nem empresa identificada. Alguns já estão abandonados (vibecoded.shop). Há três modelos: (1) vitrine/diretório, (2) venda de licença ou código, (3) venda do app como negócio. O diferencial defensável do VibeGalaxy não é o conceito, que é fácil de copiar. É a **execução de confiança** (empresa identificada, MoR/BR, reembolso claro, verificação), a **oferta inicial curada** (não lançar vazio) e o **multilíngue**.

---

## 3. Síntese transversal (padrões recomendados)

### 3.1 Home e vitrines
- Home em **fileiras temáticas** (Netflix/Steam): "Lançamentos de hoje", "Em alta na semana", "Agentes de IA", "Feito no Brasil", "Grátis", "Para sua stack" [?→H].
- **Bloco de lançamento diário** (Product Hunt) separado do catálogo permanente [F→H].
- Vitrine de visitante anônimo neutra; personalização só após sinais explícitos (onboarding de interesses) [H].
- Patrocinados sempre rotulados e limitados por fileira [H].

### 3.2 Busca e filtros
- Busca com autocompletar por produto, dev, tag e "faz X" (busca semântica para descrever problemas) [H].
- Filtros essenciais [H]: tipo (app web, SaaS, extensão, template, agente/skill/MCP, script, e-book), preço (grátis / pague quanto quiser / pago / assinatura), "funciona com" (stack/IA), idioma (PT/EN), selo verificado, atualizado nos últimos X dias, tem demo/trial, licença.
- Taxonomia: **categoria fixa (curada) + tags livres moderadas** (Steam/GitHub topics) [?→H].
- Ordenação: relevância, mais recentes, mais bem avaliados (com mínimo de reviews), em alta, preço [H].

### 3.3 Rankings, destaques e critérios
- Todo ranking deve trazer, na própria página, **janela de tempo + métrica + exclusões** (ex.: "instalações e compras verificadas, últimos 7 dias, sem contas novas") (Netflix) [F→H].
- Janelas de dia, semana e mês e corte por categoria (GitHub Trending) [F→H].
- Destaque editorial com **critérios publicados**, requisito de "utilizável agora" e motivo de recusa enviado ao dev (lições do Product Hunt) [F→H].
- Pesos para contas antigas e verificadas e para uso real (não só likes); a crítica ao Hugging Face Trending por usar likes e expor apps quebrados é o contraexemplo [F→H].
- "Novidades" e "Atualizados recentemente" como listas próprias, que premiam a manutenção [H].

### 3.4 Avaliações e reputação
- Review só de **compra ou instalação verificada**, liberada após uso mínimo (ex.: 24 h ou 1 sessão) [H].
- Nota **ponderada por recência** e exibição de "nota recente × geral" (Chrome Web Store/Steam) [F→H].
- **Resposta pública do dev**; marcação "útil"; filtro de reviews off-topic e de ondas coordenadas (Steam), sem apagar o texto [F→H].
- **Reputação do vendedor separada** da nota do produto: tempo de resposta, taxa de reembolso, disputas, atualização (Mercado Livre) [F→H].
- Política antifraude explícita: proibição de review paga ou incentivada; rótulo "acesso cedido" para testadores (Vine); referência na regra da FTC [F→H].
- Selos com elegibilidade mínima pública (Airbnb) [F→H].

### 3.5 Página de produto
- Topo: nome, tagline, dev (com selo), preço/CTA, "Testar demo" e "Funciona com" [H].
- Mídia: GIF/vídeo curto + capturas + **demo ao vivo/sandbox** quando for web (Hugging Face Spaces como referência de demo executável) [?→H].
- Seções padronizadas: o que faz, para quem, requisitos/compatibilidade, **dados e permissões** (Google Play/Apple), licença, **changelog e data da última atualização**, suporte, política de reembolso [H].
- Para código e agentes: link do repositório, linguagem/stack, modelo de IA usado, custos externos (tokens/API) declarados [H].
- Comentários e Q&A do lançamento preservados (Product Hunt) [F→H].

### 3.6 Perfil do desenvolvedor
- Portfólio, selo de verificação (identidade + domínio + GitHub), métricas de reputação, histórico de lançamentos, botão "seguir" e **apoio recorrente** (GitHub Sponsors) [F→H].
- Devlog/changelog agregado (itch.io) [?→H].

### 3.7 Demonstrações e trials
- Tipos: demo web embutida, trial por tempo, freemium, "pague quanto quiser", amostra de e-book [H].
- Trials controlados pela plataforma (licença com expiração) para templates/scripts não é trivial; priorizar demo hospedada pelo dev + vídeo [H].

### 3.8 Compra e distribuição
- Checkout BR: **Pix, cartão com parcelamento, boleto**; internacional em USD [H].
- **Plataforma como merchant of record no Brasil** (emissão fiscal, impostos) é diferencial frente a Gumroad/Polar para devs BR [H]. Validar viabilidade jurídica e tributária [?].
- Entregas nativas: arquivo, chave de licença, convite a repositório privado, link de acesso SaaS (SSO/webhook), instalação de extensão/MCP [H].
- **Reembolso simples e mensurável** (Steam: 14 dias e menos de 2 h) adaptado a digital: ex.: 7 dias, sem uso substancial (download/instalação) [F→H]. Observar CDC art. 49 (arrependimento em compra online) [?].
- Biblioteca do comprador com versões, atualizações e licenças [?→H].

### 3.9 Experiência do vendedor
- **Cadastro gratuito** com KYC leve (documento + selfie) (Microsoft) [F→H].
- Envio com **validação automática prévia** (links, demo, malware, arquivo) e revisão humana para o selo (Chrome/Claude) [F→H].
- Dashboard: visitas → demo → compra (funil), origem do tráfego (link próprio × descoberta), reviews, reembolsos, payouts (Claude Directory oferece analytics) [F→H].
- Payout via Pix com calendário previsível; mínimo de saque baixo [H].
- Limite de publicação para contas novas que cresce com a reputação (Chrome) [F→H].

### 3.10 Confiança e segurança
- Dois níveis visíveis: **Verificado** (revisão humana e testes) × **Comunidade** (checagens automáticas) (Claude Directory/Apple Notarization) [F→H].
- Scan de malware e de segredos expostos em arquivos e repositórios; para extensões e agentes, declarar permissões e acessos (rede, arquivos, chaves) [H].
- Denúncia de produto e de review com SLA; remoção e ban por fraude de votos (Product Hunt) [F→H].
- Proteção ao comprador: escrow em bounties (VibeCode Market) e retenção de payout em casos de disputa [F→H].
- Proteção a menores: sem compra por link externo e com consentimento (Apple Brasil) [F→H].

### 3.11 Mobile
- **Web responsivo mobile-first**: a descoberta (navegar, favoritar, seguir, comentar no lançamento) acontece no celular; compra e download de arquivos acontecem mais no desktop [H].
- Wishlist com notificação (lançamento, desconto, atualização) por e-mail/push web [?→H].
- PWA antes de app nativo; app nativo nas lojas exporia vendas digitais às taxas de Apple/Google (no Brasil, 10–21% + 5% IAP, ou 15% com link externo) [F→H].

---

## 4. Comissões e taxas de mercado

| Plataforma | Taxa / comissão | Observações | Fonte (acesso 2026-12-14) |
|---|---|---|---|
| Google Play | 10% até US$1M/ano; 20% (instalações novas) / 25% (existentes) acima de US$1M; +5% com billing Google | Em vigor desde 30/06/2026 em EUA/UK/EEE; AU/JP/KR até o fim de 2026 (datas divergem entre páginas oficiais [?]); resto do mundo, incluindo o Brasil, até 30/09/2027. No Brasil, valem as regras antigas até lá [H] | Play Console Help (16954621); Android Dev Blog mar/2026; MacRumors 24/06/2026 — revisado em 2026-12-14 |
| Apple (Brasil) | 10% (Small Business etc.) ou 21%; +5% com IAP; 15% (ou 10%) em link externo; 5% CTC fora da loja | Desde 18/06/2026 | Apple Newsroom 06/2026 |
| Apple (EUA, link externo) | Proposta: 5% SBP / 15% padrão / 10% renovações | Pendente de aprovação judicial [F] | MacRumors 13/08/2026 |
| Microsoft Store | 0% (app não-jogo, comércio próprio); 15% apps / 12% jogos (comércio MS) | Cadastro gratuito | Windows Dev Blog 2025–2026; TechRadar |
| Steam | 30% / 25% (>US$10M) / 20% (>US$50M) | US$100 por app, recuperado após US$1.000 | Guias de terceiros 2026 [F, terceiros] |
| Epic Games Store | 0% no 1º US$1M/produto/ano; depois 12% | Reinicia em 1º/jan. Não reverificado em 2026-12-14 (HTTP 403) | store.epicgames.com |
| Mercado Livre | Clássico 10–14%; Premium 15–19% | + custo fixo/frete por faixa; fontes divergem | Blogs BR 2026 [F, terceiros] |
| Product Hunt | Grátis | — | help.producthunt.com |
| itch.io | Padrão 10%, de 0% a 100% à escolha do criador | — | itch.io docs |
| Gumroad | 10% + US$0,50 (direta); 30% (Discover) | MoR; sem mensalidade | gumroad.com/pricing |
| GitHub Marketplace | 5% | Em vigor pelo Developer Agreement atual; plano pago exige verified publisher (revisado em 2026-12-14) | docs.github.com (Marketplace Developer Agreement) |
| GitHub Sponsors | 0% (pessoal); até 6% (organizações) | — | docs.github.com |
| Polar.sh | 5% + 50¢ (grátis) a 3,4% + 30¢ (US$400/mês) | +1,5% cartão não-EUA; US$15/disputa | polar.sh/resources/pricing |
| Lemon Squeezy | 5% + 50¢ | **Encerra em 31/03/2027** (sem prorrogação); cadastros fechados em 16/11/2026 | lemonsqueezy.com/blog e docs (oficial) — revisado em 2026-12-14 |
| Stripe Managed Payments | +3,5% sobre o processamento Stripe [F, oficial]; 1,5% promocional para quem migra do LS até 01/12/2027 [F, terceiros] | MoR da Stripe. A página BR mostra "Indisponível no seu país" [F, oficial] | stripe.com/managed-payments — revisado em 2026-12-14 |
| CodeBazaar | 30% (autor recebe 70% do líquido de gateway, impostos e reembolsos) | Repasse mensal PIX/transferência; mínimo de R$100; retenção de 30 dias | codebazaar.io/pages/author-terms (2026-12-14) |
| VibeCode Market | 5% ou 10% + Stripe (o FAQ se contradiz) | Stripe Connect | vibecode.market/faq (2026-12-14) |
| VibeCoder.Market | Grátis para listar abaixo de US$1K; acima, não publicado | — | vibecoder.market (2026-12-14) |
| Chrome Web Store | US$5 único | Sem comissão de vendas (não há pagamento na loja) [?] | developer.chrome.com |
| Envato Market | 50% fixo (autor) | Desde 01/07/2026, fim da exclusividade | terceiros [F, terceiros] |
| Hotmart (BR) | 9,9% + R$2,49 por venda | Desde 21/09/2026, segundo terceiros | tactus.com.br; hotmart.com [F, terceiros] |
| Kiwify (BR) | 8,99% + R$2,49 por venda | — | viniensina.com.br [F, terceiros] |

**Leitura [H]:** a faixa "competitiva para indie" em 2026 está entre **0% e 10% + fixo**. Uma taxa de 30% só se justifica quando a plataforma gera a venda (modelo Gumroad Discover). Sugestão a testar: taxa baixa (ex.: 5–8%) quando o dev traz o cliente; taxa maior (ex.: 15–20%) quando a venda vem da descoberta do VibeGalaxy; faixa promocional para os primeiros R$ X mil por ano. Taxas fixas devem estar em BRL e ser pequenas por causa do ticket baixo (e-books, scripts).

---

## 5. Lacunas e itens não verificados
- **Limitações das evidências sobre VibeCoder.Market e CodeBazaar (2026-12-14):**
  - O acesso foi só por WebFetch, que não executa JavaScript. Listas vazias e 404 em rotas internas (/marketplace, /buy-sell) podem ser efeito de SPA e não ausência real de conteúdo.
  - Não houve criação de conta, teste de checkout nem compra.
  - A Wayback Machine estava inacessível pela ferramenta.
  - Não foram consultadas fontes de tráfego (Similarweb e similares).
  - A busca não encontrou nenhum dos dois, o que mostra a baixa cobertura dos buscadores para sites novos.
  - Empresa responsável e CNPJ/registro não foram identificados em nenhum dos dois [?].
- Concorrentes diretos (seção "Concorrentes diretos"): levantamento superficial; números de Product Hunt vindos de resumo de busca, não conferidos página a página [?].
- Microsoft Store: taxas confirmadas no Microsoft Learn (2026-12-14); o contrato (App Developer Agreement) não foi lido.
- Steam: tabela de faixas vem de guias de terceiros (a documentação do Steamworks não foi lida).
- Mercado Livre: percentuais do termômetro e das tarifas divergem entre fontes. Conferir na Central do Vendedor.
- Envato: anúncio oficial da taxa de 50% não localizado (só fontes de terceiros concordantes).
- Epic Games Store: páginas oficiais com HTTP 403 em 2026-12-14; taxa não reverificada.
- Stripe Managed Payments no Brasil: o indicativo "Indisponível no seu país" vem da página localizada; confirmar com a Stripe [?].
- Gumroad: mínimo de saque não consta da página oficial de preços [?].
- Amazon: resumo de reviews por IA e mudanças em "compra verificada" não confirmados.
- Netflix: arte personalizada não confirmada nesta pesquisa.
- Airbnb: critérios completos do *Guest Favorite* não são públicos.
- Padrões de UI conhecidos marcados [?] não foram reverificados visualmente.

---

## 6. Fontes (acesso em 2026-12-14)

**Lojas de apps**
- https://techcrunch.com/2026/03/04/google-settles-with-epic-games-drops-its-play-store-commissions-to-20/
- https://android-developers.googleblog.com/2026/03/a-new-era-for-choice-and-openness.html
- https://macrumors.com/2026/06/24/google-play-store-fee-change/
- https://www.apple.com/newsroom/2026/06/apple-announces-changes-to-ios-in-brazil/
- https://www.macrumors.com/2026/08/13/app-store-fees-apple-link-outs/
- https://apple.com/newsroom/2026/08/apple-announces-changes-for-apps-in-the-european-union
- https://blogs.windows.com/windowsdeveloper/2025/09/10/free-developer-registration-for-individual-developers-on-microsoft-store/
- https://blogs.windows.com/windowsdeveloper/2026/05/07/publish-to-microsoft-store-as-a-company-now-with-free-registration-and-faster-onboarding/
- https://www.techradar.com/pro/microsoft-just-dropped-its-store-fees-for-windows-developers
- https://developer.chrome.com/blog/cws-review-updates-2026
- https://developer.chrome.com/docs/webstore/register

**Jogos**
- https://store.steampowered.com/steam_refunds/
- https://partner.steamgames.com/doc/store/reviews
- https://www.pcgamer.com/valve-takes-steps-against-steam-review-bombs
- https://www.gamesradar.com/games/valve-targets-humorous-but-unhelpful-steam-reviews-by-auto-enabling-a-new-helpfulness-filter-that-pushes-down-jokes-memes-and-ascii-art
- https://www.steampageanalyzer.com/blog/steam-revenue-share-explained (terceiro)
- https://store.epicgames.com/distribution/revenue-programs/revenue-share
- https://store.epicgames.com/news/epic-games-store-updates-revenue-share-keep-100-of-the-first-1m-per-product-per-year
- https://itch.io/docs
- https://itch.io/updates/introducing-open-revenue-sharing

**Marketplaces e serviços**
- https://developers.mercadolivre.com.br/pt-br/reputacao-de-vendedores
- https://www.mercadopago.com.br/blog/reputacao-vendedor-mercado-livre-avaliacoes
- https://ecommercenapratica.com/reputacao-mercado-livre (terceiro)
- https://www.ruacep.com.br/guias/ecommerce/comissao-marketplace-ml-amazon-shopee-magalu-2026/ (terceiro)
- https://techcrunch.com/2024/08/14/ftc-finalizes-rule-banning-fake-reviews
- https://www.dlapiper.com/en-be/insights/publications/2025/12/ftc-warning-letters-ai-consumer-reviews
- https://salesduo.com/blog/amazon-crackdown-fake-reviews/ (terceiro)
- https://techcrunch.com/2025/02/20/amazon-is-shutting-down-its-app-store-on-android/
- https://about.netflix.com/en/news/top-10-things-about-netflix-top-10
- https://www.hollywoodreporter.com/tv/tv-news/netflix-viewership-data-metric-explained-1235521282/
- https://www.airbnb.com/help/article/13
- https://www.airbnb.ca/resources/hosting-homes/a/why-reviews-matter-41

**Lançamentos, criadores e devs**
- https://help.producthunt.com/en/articles/17734306-1-how-product-hunt-works
- https://help.producthunt.com/en/articles/9883485-product-hunt-featuring-guidelines
- https://www.producthunt.com/p/producthunt/introducing-randomized-leaderboard-day-on-product-hunt
- https://producthunt.com/discussions/new-on-product-hunt-product-hunt-s-latest-homepage-overhaul
- https://gumroad.com/pricing
- https://github.blog/news-insights/company-news/github-reduces-marketplace-transaction-fees-revamps-technology-partner-program/
- https://docs.github.com/en/billing/concepts/third-party-payments/github-sponsors
- https://github.blog/news-insights/company-news/explore-what-is-trending-on-github/
- https://polar.sh/resources/pricing
- https://checkoutpage.com/blog/lemon-squeezy-shutting-down
- https://mjtsai.com/blog/2026/11/19/lemon-squeezy-shutting-down/
- https://discuss.huggingface.co/t/trending-is-it-serving-new-ai-discovery/73754
- https://discuss.huggingface.co/t/change-trending-spaces-mcp/172529

**IA (diretórios)**
- https://claude.com/docs/directory/publish
- https://claude.com/changelog/claude-directory-submission-portal
- https://claude.com/docs/connectors/directory
- https://bleepingcomputer.com/news/artificial-intelligence/anthropic-turns-claude-into-an-ai-marketplace-with-2-000-plus-plugins-and-connectors (terceiro)
- https://openai.com/index/developers-can-now-submit-apps-to-chatgpt/
- https://news.bloomberglaw.com/tech-and-telecom-law/openai-says-developers-can-submit-apps-to-chatgpt

**Revisão de 2026-12-14 (consulta em 2026-12-14)**
- https://vibecoder.market/ ; https://vibecoder.market/browse ; https://vibecoder.market/terms ; https://vibecoder.market/privacy (/marketplace e /buy-sell: HTTP 404 para o cliente; /submit vazio)
- https://codebazaar.io/ ; https://codebazaar.io/browse ; https://codebazaar.io/sell ; https://codebazaar.io/pages/terms ; https://codebazaar.io/pages/author-terms ; https://codebazaar.io/pages/refund (/pages/licenses: HTTP 404; codebazaar.app: DNS não resolveu)
- https://vibecode.market/faq
- https://www.vibecodors.com/
- https://www.vibemarketplace.io/
- https://vibecoded.shop/ (301 para collabonly.com)
- https://www.producthunt.com/products/gretabyquestera/launches
- https://www.producthunt.com/products/vibe-app-store ; https://www.producthunt.com/products/vapphunt ; https://www.producthunt.com/products/strawbery (via resultados de busca)
- https://support.google.com/googleplay/android-developer/answer/16954621 (via resultado de busca)
- https://android-developers.googleblog.com/2026/03/a-new-era-for-choice-and-openness.html
- https://docs.github.com/en/site-policy/github-terms/github-marketplace-developer-agreement (via resultado de busca)
- https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/why-distribute-through-store (via resultado de busca)
- https://developers.openai.com/apps-sdk/app-submission-guidelines
- https://www.lemonsqueezy.com/blog/saying-goodbye-to-lemon-squeezy ; https://docs.lemonsqueezy.com/migration (via resultado de busca)
- https://stripe.com/managed-payments
- https://author.envato.com/hub/update-to-elements-author-agreement-and-market-author-terms (oficial, de 2023; não trata da taxa de 50%)
- https://gumroad.com/pricing ; https://polar.sh/resources/pricing ; https://www.apple.com/newsroom/2026/06/apple-announces-changes-to-ios-in-brazil/ (reverificados)
- Inacessíveis: store.epicgames.com (403); web.archive.org (bloqueado para a ferramenta)

**Código e templates / BR**
- https://www.producthunt.com/products/vibecode-market
- https://www.producthunt.com/products/vibecoding-market
- https://www.producthunt.com/products/codemarket
- https://alternativeto.net/software/code-market/
- https://www.chargepanda.com/blog/post/envato-july-2026-changes-wordpress-authors-guide (terceiro)
- https://help.author.envato.com/hc/en-us/articles/360000471226
- https://tactus.com.br/taxas-da-hotmart-para-produtor/ (terceiro)
- https://viniensina.com.br/taxas-plataformas-infoproduto/ (terceiro)

---

## Complementar (2026-12-15) — referências trazidas pelo dono

> Origem: pesquisa do dono com outra IA (fontes citadas lá: sites oficiais e centrais de ajuda das plataformas, Semrush nov/2026). **Não reverificado por esta pesquisa** → tratar como [H] até conferência; não repetir pesquisa completa sem necessidade. Aprendizados aplicados: `docs/01-produto.md` §2.

| Plataforma | Aprendizado incorporado | Evitar |
|---|---|---|
| Pelando | Temperatura, inteligência coletiva, comunidade alimentando o catálogo, alertas | Popularidade desproporcional à qualidade (separar temperatura × avaliação × popularidade) |
| BoaDica | Pesquisa estruturada, filtros densos, comparação | Experiência pouco convidativa para descoberta casual |
| 9GAG | Fluidez; separação novidades × tendências (Fresh/Trending/Hot/Top) | **Estética atual**; toxicidade; popularidade sobre qualidade |
| OpenSea | Perfil/loja do criador, coleções, identidade comercial; selo ≠ garantia de qualidade | Complexidade, especulação, fraude |
| Product Hunt | Lançamentos, rankings, pontuação considerando qualidade das contas | Visibilidade concentrada no dia do lançamento |
| itch.io | Liberdade do criador, experimentais, preço flexível ("pague quanto quiser"), game jams | Descoberta difícil em catálogo heterogêneo |
| AlternativeTo | "Alternativas a X" orientado ao problema do consumidor; SEO | Dependência da qualidade dos registros |
| Kickstarter | Validação de ideias, interesse antes do produto | Incerteza de entrega (sem arrecadação no início) |
| Gumroad | Página de produto simples; comissão por origem da venda (10% + US$ 0,50 direta; 30% Discover) [F em §2] | Comissões altas na descoberta |
| Instructables | Processo de criação documentado ("How I built it") | Esforço de documentação e qualidade irregular |

**Casos de encerramento (lições interpretativas):** CodePlex (comunidade ativa é essencial), Steam Greenlight (popularidade não deve ser o único critério de entrada), Google+ (funções sociais não garantem engajamento), Nifty Gateway (planejar continuidade, exportação e preservação dos ativos dos usuários).

**Referências visuais:** principais — Netflix (imersão, vitrines), Apple (minimalismo); complementares — Linear, Raycast, Airbnb, Behance, Cosmos, Pinterest, Spotify, Steam, Stripe, Framer, Dribbble, Epic Games Store. Uso: padrões de interação e qualidade de acabamento, **nunca** cópia de layout, marca ou estética (`design/README.md` Direção D).

---

## Público geral e assistentes de IA (2026-12-15)

**Escopo:** concorrentes que atendem o **público geral** (quem procura "um app para X"), não só makers; impacto da IA generativa no tráfego de diretórios; verificação dos números trazidos pelo dono. **Método:** WebSearch/WebFetch em 2026-12-15, investigação proporcional (sem teste logado, sem download de instaladores, sem Similarweb pago). Lojas oficiais (Google Play, Apple, Microsoft) já têm taxas e regras em §1–§4; aqui só o ângulo de público geral, confiança e reclamações. Relatos de usuários (Trustpilot, fóruns) são marcados **[relato]**: indicam padrão, não prevalência.

### P.1 Tabela-resumo por concorrente

| Concorrente | Público / diferencial | Aquisição e retenção | Descoberta e visual | Confiança / reputação | Monetização | Problemas recorrentes (fonte) |
|---|---|---|---|---|---|---|
| **Softonic** (ES, global) | Leigo que busca "baixar X grátis" em vários idiomas; catálogo Windows/Mac/Android | SEO de cauda longa por nome de app e idioma [H]; recebe tráfego de IA (Semrush fev/2026: ~67 mil visitas/mês de ChatGPT, 35 mil de Gemini, 21 mil de Perplexity) [F, terceiros] | Página por app com nota, versões, alternativas; muito anúncio [?] | Selo de "verificado por antivírus" [?]; Trustpilot ~3,6/5 com ~2,2 mil reviews [F, terceiros] | Anúncios; historicamente **downloader próprio com ofertas** (descontinuado em 2014, segundo a própria Softonic) [F, Intego]. Receita 2025 €32,4 mi (+14,1%) [?, Wikipedia citando relatório de fev/2026] | Adware via instalador 2013–2014 (Intego; Malwarebytes "PUP.Optional.Softonic") [F]; reviews negativas citam bloatware e "scans" enganosos [relato, Trustpilot] |
| **Uptodown** (ES, Málaga) | Android fora do Google Play (APK), versões antigas, 17+ idiomas; forte em países sem Play pleno | SEO + app próprio (loja alternativa); declara **100 mi usuários ativos/mês e 450 mi downloads/mês** (fev/2024) e 130 mi MAU (página Unity) — números inconsistentes [F, declaração própria] | Histórico de versões de cada app é o diferencial valorizado [relato] | Escaneamento por VirusTotal antes de publicar [F, terceiros; não achado em doc oficial]; VirusTotal limpo ≠ seguro (só assinaturas conhecidas) [F, terceiros] | Anúncios; distribuição de jogos (parceria Unity) [F] | APK modificado/infectado quando o usuário baixa sem conferir [relato, Trustpilot]; risco legal/segurança de APK de terceiros [H] |
| **Baixaki** (BR, NZN/TecMundo) | Brasileiro leigo; marca histórica desde 2000 | SEO em pt-BR + conteúdo editorial (listas, tutoriais) [F, site] | "Mais baixados", "Baixaki Recomenda", categorias Apps/Jogos [F, site 2026-12-15] | **Não explica como verifica arquivos** [F, site]; banner "verifique de graça e elimine vírus" é anúncio externo [F, site] | Anúncios pesados, afiliados (trials Adobe/Canva), guia de apostas, links rastreados [F, site] | Anúncio que parece ferramenta de segurança; mistura editorial × publicidade [F→H] |
| **TechTudo** (BR, Globo) | Leitor de notícias e tutoriais | SEO editorial + audiência Globo [H] | Hoje só **páginas temáticas editoriais** ("softwares", "tudo sobre WhatsApp"); catálogo de download não encontrado [F, site 2026-12-15; ausência não prova fim] | Marca de mídia grande [H] | Anúncios [H] | Conteúdo editorial de "melhores apps" sem relação com uso real [H] |
| **FileHippo** (UK) | Usuário Windows que quer versão antiga ou atualizar programas | SEO por nome + versões [H] | Lista de versões por app | Pouca evidência recente | Anúncios | **Anúncios que imitam botão de download** (Computer Active, 2021) [F, imprensa]; teste de download manager com adware (gHacks, 2014; depois removido) [F]; sites falsos com nome parecido [relato] |
| **SourceForge** | Projetos open source (hoje também diretório B2B de software) | SEO legado + diretório de comparação [?] | Páginas de projeto + estatísticas de download | Perdeu confiança em 2015 | Anúncios; programa DevShare | **2015: empacotou o instalador do GIMP para Windows com adware** sem autorização; recuou para "opt-in" [F, The Register/Engadget]; novos donos encerraram o DevShare (PCWorld; data provável 2016) [F, terceiros; data ?] |
| **F-Droid** | Entusiasta de privacidade; só apps FOSS | Comunidade; sem marketing pago [H] | Visual simples, foco em metadados (anti-features) [?] | Compila do código-fonte; marca "anti-features" (rastreamento, anúncios) [?, padrão conhecido] | Doações [?] | **Ameaça existencial:** exigência do Google de verificação de desenvolvedor para instalar em Android certificado a partir de set/2026; F-Droid recomenda não aderir (carta aberta 24/02/2026) [F, f-droid.org] |
| **Flathub** (Linux) | Usuários Linux desktop | Integrado às lojas das distros [H] | Coleções, "populares", páginas ricas | **Selo "verificado" pelo autor original**: 2.230 de 3.768 apps desktop (página de estatísticas, data variável) [F, oficial] | Doações/pagamentos previstos [?] | Apps não verificados empacotados por terceiros [H]. 2025: ~439,6 mi downloads (+22%); Brasil 3º país (14,7 mi) [F, oficial] |
| **Google Play** | Todo usuário Android | Pré-instalado; busca e rankings | Editorial + personalização | Revisão automática + humana; Play Protect. 2025: 1,75 mi apps barrados, 80 mil contas banidas, 160 mi avaliações spam bloqueadas [F, Google, fev/2026] | Taxas (§4); anúncios de busca | Malware que passa a revisão: campanhas Anatsa com apps "leitor de PDF" (77 apps, 19 mi instalações, Zscaler ago/2025) [F, imprensa de segurança] |
| **Microsoft Store** | Usuário Windows | Pré-instalada; winget [?] | Melhorou, mas percebida como vazia (§2.3) [?] | Cadastro com KYC (§2.3) | Taxas (§4) | **Cópias pagas de apps gratuitos/open source** (OBS, ScreenToGif, "GIMP PRO") com reviews falsas [F, AlternativeTo News 2019; relatos em Microsoft Answers]; política de jul/2022 contra isso gerou atrito com devs legítimos [F, Windows Central] |
| **Apple App Store** | Usuário iOS | Pré-instalada; editorial forte (Today) [?] | Curadoria e páginas padronizadas | 2025: >2 mi envios rejeitados, ~195 mi avaliações fraudulentas bloqueadas, ~7.800 apps enganosos retirados da busca; US$2,2 bi em fraudes evitadas [F, Apple Newsroom mai/2026, autodeclarado] | Taxas (§4) | Apps que passam na revisão e depois mudam o código para fraude (a própria Apple relata) [F]; "fleeceware" de assinatura [?] |
| **Listas "melhores apps para…" e YouTube** | Quem pesquisa problema, não nome de app | SEO de listas + afiliados; YouTube como busca | Formato lista/vídeo | Confiança no autor/canal | Afiliados, patrocínio, AdSense | Listas de grandes portais com pouco teste real superam sites independentes (caso HouseFresh: −91% a −95% do tráfego Google em 2023–24; recuperou via YouTube) [F, Search Engine Land; relato do próprio site] |
| **Assistentes de IA** (ChatGPT, Gemini, Perplexity, AI Overviews) | Qualquer pessoa que pergunta "qual app para X?" | Embutidos no fluxo de busca; 95% dos usuários do ChatGPT também usam Google (Similarweb) [F, terceiros] | Resposta pronta, poucas opções, link de saída | Confiança na marca do assistente; risco de citar app inexistente/desatualizado [H] | Assinaturas; anúncios em respostas começando [?] | Recomendam o que é **mais citado na web** (viés para marcas grandes e diretórios com dados estruturados) [H]; 58,8% das indicações do ChatGPT caem na home do site citado (Similarweb, mai/2026) [F, terceiros] |

**Padrões transversais [H]:** (1) o público geral busca **pelo problema** ("app para dividir conta"), não pelo nome; (2) a confiança nos sites de download foi corroída por *bundlers*, anúncios-armadilha e versões desatualizadas; (3) as lojas oficiais publicam números de segurança, mas ainda vazam malware e cópias; (4) nenhum dos agregadores gerais oferece **reputação do criador**, histórico de manutenção visível nem distribuição transparente pela fonte oficial; (5) a descoberta está migrando para respostas de IA, que privilegiam fontes estruturadas e citáveis.

### P.2 Impacto dos assistentes de IA e das respostas por IA no tráfego

| Achado | Dado | Grau de evidência | Fonte (acesso 2026-12-15) |
|---|---|---|---|
| Cliques com AI Overview | Com resumo de IA, clique em link tradicional em **8%** das visitas vs. **15%** sem; clique dentro do resumo ~1%; fim de sessão 26% vs. 16%; ~18% das buscas geraram resumo (60% das perguntas) | **Forte** (painel comportamental, 900 adultos EUA, mar/2025; só Google) | Pew Research, 22/07/2025 |
| CTR da posição 1 | AI Overview correlacionado a **−58%** de CTR na posição 1 (dez/2023 → dez/2025; 300 mil palavras-chave); estudo anterior: −34,5% | **Médio** (correlação, empresa de SEO) | Ahrefs, 04/02/2026 |
| Posição do Google | "Volume total de cliques orgânicos relativamente estável" e "cliques de mais qualidade"; admite que alguns tipos de site perdem | **Fraco** (declaração sem dados publicados) | blog.google, 06/08/2025 (Liz Reid) |
| Tráfego vindo de IA | Plataformas de IA geraram em média **770,7 mi visitas de referência/mês** (jun/2025–mai/2026), +117% a/a; ChatGPT ~75% das referências de IA; ainda pequeno frente à busca | **Médio** (painel Similarweb; números variam entre relatos) | aisearch.similarweb.com; SE Ranking |
| Diretórios de software B2B | G2 declara **tráfego de LLM 10× a/a** e >1 mi visitas humanas de chatbots em 2025; 51% dos compradores B2B começam a pesquisa num chatbot (pesquisa G2, 2026) | **Fraco–médio** (autodeclarado, interesse próprio) | learn.g2.com; diginomica |
| Agregadores legados | G2, Capterra e afins perderam ~61% do tráfego em 48 meses (~2,9 mi visitas/mês) | **Fraco** (terceiro, metodologia não exibida) | softwarefinder.com |
| Sites de download | Softonic recebe tráfego de ChatGPT/Gemini/Perplexity (~120 mil visitas/mês somadas) e receita 2025 cresceu 14% | **Fraco** (Semrush + Wikipedia) | Semrush fev/2026; Wikipedia |
| Mídia | Business Insider corta 25% da equipe citando respostas de IA (dez/2026) | **Médio** (notícia; causa declarada pela empresa) | The Next Web / Al Jazeera, 02/12/2026 |

**Leitura [H]:**
- A evidência mais sólida (Pew, Ahrefs) é de **menos cliques por busca informativa** quando há resposta de IA. Consultas do tipo "melhor app para X" e "alternativa a X" são exatamente informativas, portanto **listas e diretórios genéricos estão no grupo mais exposto**.
- A IA não elimina o diretório: ela **cita** fontes. Quem tem dados estruturados, únicos e verificáveis (reviews de uso real, compatibilidade, data de atualização, preço) tende a ser citado. G2 e AlternativeTo indicam esse caminho (AlternativeTo +7,8% em nov/2026, segundo Semrush).
- O tráfego vindo de IA cai em grande parte na **home** (58,8%) e converte em visitantes já decididos. Isso favorece páginas de produto canônicas e permanentes e uma home que explique a proposta em segundos.
- Implicação para o VibeGalaxy: não apostar o crescimento em SEO de "listas de melhores"; investir em **dados próprios citáveis** (ver P.4) e em canais diretos (comunidade, criadores trazendo o próprio público, newsletter).

### P.3 Verificação dos dados trazidos pelo dono

| Afirmação | Resultado | O que é | Fonte (acesso 2026-12-15) |
|---|---|---|---|
| Product Hunt ~17,28 mi visitas/mês (Semrush nov/2026) | **Verificado**: 17,28 mi visitas em nov/2026, +7,35% vs. out (16,1 mi) | **Estimativa de terceiro** (Semrush). Visitas ≠ usuários | semrush.com/website/producthunt.com/overview |
| AlternativeTo ~3,46 mi visitas/mês | **Verificado**: 3,46 mi em nov/2026, +7,76% vs. out | Estimativa Semrush | semrush.com/website/alternativeto.net/overview |
| AlternativeTo "166.735 aplicativos/alternativas, 2,8 mi opiniões" | **Verificado, com ajuste**: "166,735 Apps & Software Alternatives – Ranked by **2,864,047** User Opinions" (≈2,86 mi) | **Declaração da plataforma** (cabeçalho do site). "Apps" = itens cadastrados; "opiniões" = contribuições de usuários (inclui likes/votos, não só reviews escritas [?]) | alternativeto.net (home) |
| SaaSHub 481 mil visitas e +84,77% | **Verificado**: 481,29 mil visitas em nov/2026, +84,77% vs. out | Estimativa Semrush; salto mensal de +85% pede cautela (possível variação de modelo ou pico) [H]. Site oficial respondeu HTTP 403 | semrush.com/website/saashub.com/overview |
| Uneed "110 mil criadores" | **Ajustado**: o site diz "join **110,000 makers**" | **Declaração da plataforma**; provavelmente contas/comunidade cadastrada, não criadores ativos [H]. Mesmo site: **950 produtos lançados em nov/2026** (+13% vs. out). Terceiro cita ~90 mil visitantes/mês e 22 mil assinantes da newsletter [?] | uneed.best; peerlist.io (terceiro) |
| Launching Next "45.669 startups" | **Verificado**: "45,669 startups we've featured" | **Declaração da plataforma**, acumulado histórico (não ativas). Newsletter: "5,000+ founders" | launchingnext.com |
| Microlaunch ">6.100 produtos" | **Não verificado**: número não localizado no site nem em busca | Home mostra "153 products" (dez/2026, mês corrente) e "2739 daily visitors" (declaração própria); /about deu 404 | microlaunch.net |
| Launch Index "36.309 lançamentos no Product Hunt em 28 dias" | **Não verificado**: ferramenta "Launch Index" não localizada por busca [?, pedir URL]. Fonte alternativa: **Product Hunt Pulse (hunted.space)**, últimos 30 dias: **27.660 lançamentos no total, sendo 998 destacados (featured)** e 26.662 não destacados; taxa histórica de destaque 21,5% (no período recente ≈3,6%) | Terceiro (contagem de todas as publicações, destacadas ou não); janela de 30 dias sem data explícita; outra captura em cache mostrava 942 destacados / 17.386 não destacados | hunted.space/product-hunt-pulse |

**Observações sobre o Product Hunt [F/H]:**
- O volume bruto de publicações (dezenas de milhares por mês) é muito maior que o destacado (~1 mil/mês, ~30/dia). Para comparar com o VibeGalaxy, use o número **destacado**, que é a vitrine efetivamente vista.
- O changelog do Product Hunt informa a retirada do seletor "Featured | All" do leaderboard (substituído por "See all") [F, via busca; data dez/2026 não confirmada]. Contagens de terceiros podem mudar de método por isso.
- Os 36.309 do Launch Index e os 27.660 do Pulse não são diretamente comparáveis (janela, data e critério de "lançamento" diferentes) [H].
- **Esclarecimento do dono (2026-12-15):** o Launch Index conta **todas** as publicações listadas no Product Hunt, inclusive as não destacadas. Portanto os 36.309 são volume bruto de publicações, **não** lançamentos destacados; não usar esse número como medida de vitrine. A URL da ferramenta continua não verificada.

### P.4 Top 8 oportunidades de diferenciação para o VibeGalaxy

1. **Download só pela fonte oficial, nunca rehospedado** (GitHub Releases, loja oficial, site do criador), com link verificado (domínio do criador, release assinado/hash quando houver). Ataca de frente o problema histórico de *bundlers* e anúncios-armadilha (Softonic, SourceForge, FileHippo) [F→H].
2. **Zero anúncio que imite botão de download**: um único CTA "Obter na fonte oficial" e patrocínio sempre rotulado e fora da área de ação. É promessa simples de comunicar ao público geral [F→H].
3. **"Mantido?" visível**: data do último release, frequência de atualização, compatibilidade com o SO atual e alerta de "possivelmente abandonado". Responde à reclamação de versões desatualizadas e dá ao público leigo um sinal que lojas e diretórios não mostram de forma clara [H].
4. **Busca pelo problema, em linguagem comum e em 3 idiomas** ("app para organizar receitas", "alternativa grátis ao X"), com páginas de "necessidade" curadas por pessoas. É o formato que o público geral usa e o que a IA cita [H].
5. **Dados estruturados e citáveis por IA** (schema.org SoftwareApplication, preço, plataformas, licença, data de atualização, reviews de uso verificado) e páginas permanentes por produto. Objetivo: ser a **fonte citada** pelos assistentes, não competir com eles [H].
6. **Reputação do criador + selo verificado em dois níveis** (§3.10), com cópias e "repacks" proibidos e verificação de autoria (conta GitHub/domínio). Resolve o problema das cópias pagas de apps gratuitos (Microsoft Store) [F→H].
7. **Reviews de uso real com contexto** ("uso há 3 meses no Android 15"), resposta do criador e nota recente × geral. Diferencia de listas editoriais genéricas e de reviews compradas [H].
8. **Ponte comunidade ↔ público leigo**: os criadores trazem o próprio público (link de perfil, selo "disponível no VibeGalaxy"), e a plataforma devolve visitantes vindos da busca por problema. É um canal de aquisição que não depende do Google nem da IA [H]. Complemento: espaço para apps fora das lojas (F-Droid/Flathub/GitHub) num momento em que o Android restringe a instalação direta (verificação de desenvolvedor desde set/2026) [F→H].

### P.5 Fontes (acesso em 2026-12-15) e limitações

**Fontes**
- Público geral: https://www.intego.com/mac-security-blog/another-problematic-softonic-installer-brings-adware/ ; https://www.malwarebytes.com/it/blog/detections/pup-optional-softonic ; https://ca.trustpilot.com/review/www.softonic.com (relato) ; https://en.wikipedia.org/wiki/Softonic (terceiro) ; https://cw.semrush.com/website/softonic.com/overview (terceiro, fev/2026)
- Uptodown: https://www.pr.com/press-release/908373 (declaração própria, 2024) ; https://api-udp.unity.com/partners/Uptodown ; https://www.tomsguide.com/computing/vpns/should-you-download-a-vpn-from-uptodown ; https://uk.trustpilot.com/review/uptodown.com (relato)
- https://www.baixaki.com.br/ (observado) ; https://www.techtudo.com.br/tudo-sobre/ (observado)
- FileHippo: https://www.pressreader.com/uk/computer-active-uk/20210224/282226603439682 ; https://www.ghacks.net/2014/07/08/beware-filehippo-tests-adware-distributing-download-manager/
- SourceForge: https://www.theregister.co.uk/2015/06/03/sourceforge_to_offer_only_optin_adware_after_gimp_grump/ ; https://www.engadget.com/2015/05/29/gimp-sourceforge-fight/ ; https://www.pcworld.com/article/419579/new-sourceforge-owners-kill-contentious-devshare-bloatware-program.html
- F-Droid: https://f-droid.org/en/2026/02/24/open-letter-opposing-developer-verification.html
- Flathub: https://flathub.org/statistics ; https://flathub.org/year-in-review/2025 ; https://docs.flathub.org/blog/over-one-million-active-users-and-growing
- Google Play: https://blog.google/security/keeping-google-play-android-app-ecosystem-safe-2025/ ; https://securityaffairs.com/181528/malware/malicious-apps-with-19m-installs-removed-from-google-play-because-spreading-anatsa-banking-trojan-and-other-malware.html
- Microsoft Store: https://alternativeto.net/news/2019/6/the-microsoft-store-has-several-fraudulent-paid-versions-of-free-and-open-source-apps ; https://www.windowscentral.com/software-apps/windows-11/microsoft-responds-to-controversial-store-policy-change ; https://answers.microsoft.com/en-us/windows/forum/all/why-microsoft-store-is-full-of-scam-apps/8c759f96-44a8-40e0-b987-7db7c0f711da (relato)
- Apple: https://www.apple.com/newsroom/2026/05/the-app-store-stopped-over-2-point-2-billion-usd-in-fraudulent-transactions-in-2025/
- Listas/afiliados: https://searchengineland.com/review-site-google-traffic-affiliate-seo-content-440143 ; https://ppc.land/housefresh-achieves-notable-traffic-recovery-after-google-algorithm-impacts-2/
- IA e tráfego: https://www.pewresearch.org/short-reads/2025/07/22/google-users-are-less-likely-to-click-on-links-when-an-ai-summary-appears-in-the-results/ ; https://ahrefs.com/blog/ai-overviews-reduce-clicks-update/ ; https://blog.google/products/search/ai-search-driving-more-queries-higher-quality-clicks/ ; https://www.searchenginejournal.com/google-pushes-bounce-clicks-explanation-for-ai-overview-traffic-loss/572986 ; https://aisearch.similarweb.com/blog/gen-ai-stats/ ; https://aisearch.similarweb.com/blog/chatgpt-referral-traffic-triples/ ; https://seranking.com/blog/chatgpt-referral-traffic-may-2026/ ; https://learn.g2.com/g2-traffic-momentum ; https://diginomica.com/ai-answer-engines-are-changing-how-software-gets-discovered-heres-how-g2-adapting ; https://softwarefinder.com/resources/ai-citation-paradox ; https://thenextweb.com/news/business-insider-cuts-25-percent-staff-ai
- Verificação de dados: https://www.semrush.com/website/producthunt.com/overview/ ; https://www.semrush.com/website/alternativeto.net/overview/ ; https://www.semrush.com/website/saashub.com/overview/ ; https://alternativeto.net/ ; https://www.uneed.best/ ; https://www.launchingnext.com/ ; https://microlaunch.net/ ; https://www.hunted.space/product-hunt-pulse ; https://producthunt.com/changes (via busca) ; https://peerlist.io/praneetbrar/articles/10-best-startup-launch-platforms-in-2026-where-should-you-la (terceiro)

**Limitações**
- Números de tráfego (Semrush/Similarweb) são **estimativas de painel**, com erro desconhecido; não comparar diretamente com dados internos. Visitas ≠ usuários ≠ cadastros.
- Números de comunidade (Uneed, Launching Next, Uptodown, AlternativeTo) são **autodeclarados** e acumulados; não indicam atividade atual.
- "Launch Index" não foi localizado e o ">6.100" da Microlaunch não foi encontrado. Isso **não prova** que os números estejam errados: pedir a URL de origem ao dono.
- Reclamações de adware em Softonic, SourceForge e FileHippo são majoritariamente de **2013–2021**. Não houve teste atual de instaladores (proibido executar código), então o estado atual é [?].
- TechTudo: o catálogo de downloads não foi encontrado na página temática consultada; não foi confirmado encerramento oficial.
- SaaSHub (HTTP 403) e microlaunch.net/about (404) ficaram inacessíveis. Os dados de segurança de Apple e Google são autodeclarados.
- Não foram analisados vídeos do YouTube nem respostas reais dos assistentes de IA para consultas de exemplo; isso pode ser um teste futuro, simples e de baixo custo (perguntar "melhor app para X" em 3 assistentes e registrar quais fontes são citadas).

---

## Recorte final: formatos e públicos-âncora (2026-12-15)

**Escopo (complemento do dono):** benchmarking limitado a **5 referências de papéis distintos**: Uptodown/Baixaki (descoberta pelo público geral; já em P.1), **itch.io** (ecossistema de criadores e formatos variados), **Gumroad** (venda direta de arquivos, planilhas e livros por criadores solo), ChatGPT e Perplexity (IA na descoberta; já em P.1/P.2 e `ia-como-canal.md`). Os demais nomes (Softonic, FileHippo, SourceForge, F-Droid, Flathub, lojas oficiais, TechTudo) ficam só como consulta pontual: o que já existe em P.1 não será expandido. **Ângulo novo:** perfil-portfólio, múltiplos formatos e capas (D-041). Pesquisa web em 2026-12-15, cerca de 12 acessos.

| | itch.io | Gumroad |
|---|---|---|
| Papel | Jogos indie e cultura criativa; livros usam o mesmo mecanismo de publicação que jogos [F, itch.io/blog/32835] | Checkout e loja para quem **já tem público**; não é vitrine |
| Perfil-portfólio | Página do criador lista os projetos dele; cada projeto tem tema próprio (6 cores, banner, fundo, Google Fonts) [F, itch.io/docs/creators/design]. Itens externos no perfil: [?] | Perfil com várias páginas e seções (produto em destaque, posts, inscrição/newsletter) [F-com, help 124]. Itens externos: [?] |
| Formatos | Filtro "Project Type": jogos, assets, livros, quadrinhos, mods, jogos físicos, trilhas, ferramentas, outros [F, itch.io/directory] | Qualquer arquivo, assinatura ou curso; o produto não tem tipo visual próprio [H] |
| Capas | **630×500 (≈1,26:1)** [F-com, fórum oficial] | Capa **1280×720 (16:9)** ou vertical; **miniatura quadrada ≥600×600** usada no Discover, na biblioteca e no perfil [F, repositório oficial antiwork/gumroad] |
| Descoberta | Por tipo, tags, preço, plataforma e filtro "No AI"; devlogs [F, /directory] | Discover com destaques sazonais; criadores relatam **descoberta orgânica quase nula** e item que só aparece após a 1ª venda [relato, Indie Hackers] |
| Confiança | 24/07/2025: retirou da busca todo conteúdo adulto por pressão de processadores de pagamento, com remoções; depois reintroduziu parte [F, itch.io/blog/993255; F-com]. Declaração obrigatória de IA generativa em assets desde fim de 2024 [F-com, PC Gamer/Engadget] | Revisão de risco antes do 1º repasse; muitos estornos levam a suspensão [F, help 160/281]; relatos de saldo retido sem explicação [relato] |
| Aquisição | Game jams: ~650 no calendário e 639.952 jogos criados em jams [F, itch.io/jams]; bundles, seguidores | O criador traz o próprio público; posts e newsletter no perfil |

**Aproveitar:** tipo de projeto explícito e filtrável; declaração de uso de IA; devlog/atualização como sinal de atividade; posts e inscrição no perfil para reter o público do criador; capa separada da miniatura.
**Adaptar:** o tema de página do itch.io vira personalização **limitada e segura** do perfil (banner, cor de destaque), nunca CSS livre; a capa única vira moldura comum com tratamento por formato (`design/referencias/E-F2.1-referencias.md` §3.2).
**Evitar:** descoberta que depende de vendas (crítica ao Gumroad); política de conteúdo vaga aplicada em massa e sem aviso (itch.io 2025); decisões de risco sem explicação.

**Oportunidades [H]:**
1. **Portfólio multiplataforma de verdade:** nenhum dos dois reúne no perfil criações hospedadas em outros lugares (não confirmado para ambos). Um perfil que junta GitHub, Amazon, itch.io, Gumroad e lojas de apps é a lacuna central para o criador multidisciplinar (D-041).
2. **Card com formato e destino explícitos** ("Livro · na Amazon", "Jogo · no itch.io"), com indicação de grátis ou pago.
3. **Descoberta que não depende de vendas:** sem checkout próprio, a ordem pode usar curadoria, atividade e avaliação. É bom para o criador iniciante, o público-âncora (a) de D-042.
4. **Menor exposição a processadores de pagamento** enquanto não houver transação própria, o que exige política de conteúdo própria e clara desde o início.
5. **Confiança verificável:** link comprovadamente do criador, verificação periódica de link quebrado, declaração de IA mais granular ("assistido" × "gerado").

**Fontes (2026-12-15):** https://itch.io/docs/creators/design ; https://www.itch.io/directory ; https://itch.io/blog/32835/itchio-isnt-just-for-games-check-out-our-non-gaming-content ; https://itch.io/blog/993255/an-update-on-itch ; https://itch.io/updates/update-on-nsfw-content ; https://itch.io/jams ; https://itch.io/t/4263954/what-are-the-wide-image-requirements-for-a-home-page-featuring ; https://www.pcgamer.com/games/itch-io-releases-list-of-the-adult-content-you-cant-put-on-its-store-anymore-after-anti-nsfw-crackdown-including-stuff-thats-not-illegal-but-just-icky/ ; https://www.engadget.com/ai/itchio-marketplace-now-requires-asset-creators-to-disclose-their-use-of-generative-ai-130031999.html ; https://raw.githubusercontent.com/antiwork/gumroad/main/app/views/help_center/articles/contents/_60-adding-a-cover-image.html.erb ; https://gumroad.com/help/article/124-your-gumroad-profile-page ; https://gumroad.com/help/article/160-suspension ; https://gumroad.com/help/article/281-payout-delays ; https://www.indiehackers.com/post/gumroad-has-zero-organic-discovery-im-cross-listing-my-data-product-everywhere-e9c4d8b629 (relato) ; https://www.trustpilot.com/review/gumroad.com (relato)
**Limitações:** não confirmamos se os perfis aceitam itens externos, nem o estado atual do conteúdo adulto pago no itch.io, nem mudanças oficiais no Discover em 2025–2026. As páginas de ajuda do Gumroad dependem de JavaScript; o tamanho da capa veio do repositório oficial.

## Navegação e seções: comunidade, criadores e área pessoal (E-F2.2, 2026-12-16)
Levantamento estrutural (sem estética) de 6 plataformas, feito a pedido do dono para decidir Comunidade (aba × filtro) e Criadores (seção × via itens). Fatos [F] com fonte; [?] não verificado. Limitações: Mercado Livre e Behance bloquearam leitura automatizada (dados de ajuda oficial, trechos indexados e terceiros); home desktop do OpenSea e do Mercado Livre não verificadas; apps de celular não inspecionados; Steam muda por usuário.

| Plataforma | Navegação principal | Comunidade/recomendação | Descobrir pessoas | Área pessoal |
|---|---|---|---|---|
| OpenSea (OS2) | Home · Explore · Feed · Activity · More [F] | Aba **Feed** (For You/Following) com ações de quem você segue [F] | Ranking "Traders", "People to Follow" [F]; perfil com abas [F] | Portfolio, Activity [F] |
| Mercado Livre | Categorias · Ofertas · Cupons · verticais · Vender [F, trechos] | Só dentro do item (opiniões 1–5, perguntas) [F]; **listas compartilháveis** e "Perfil Social" de afiliados/criadores [F] | Perfil do vendedor com reputação objetiva por cor e medalhas [F]; sem diretório [H] | Minhas compras, Favoritos com listas nomeadas [F] |
| Steam | Store · Community (site à parte) [F] | **Curadores**: qualquer conta; recomendação curta (~200 caracteres) positiva/negativa/informativa; seguir; aparecem na home ("The Community Recommends"), em tags e no item [F] | Creator Homepage com "seguir" → aviso de lançamento e selo "de criador que você segue" [F] | Wishlist no menu; perfil gamificado [F] |
| Product Hunt | Best Products · Launches · Community (fóruns, eventos) [F] | Upvotes/comentários no lançamento; reviews; coleções; fórum por produto [F] | Sem diretório; via aba Team, leaderboard e fóruns [F/H]; perfil com abas Upvotes/Collections/Stacks/Reviews [F] | Notificações, seguidos e coleções no perfil [F] |
| Behance | Explore · Jobs · Resources · Hire [F] | Dentro do item: appreciations, comentários; moodboards no perfil [F/H] | Aba **People** na busca + área **Hire** com filtros e serviços com preço [F] | Distribuída no perfil e no feed [H] |
| itch.io | Browse · Jams · Upload · Devlogs · Community [F] | Fóruns, jams, devlogs como seções; comentários no item; **"Supported by"** e coleções públicas no perfil [F] | Sem busca de pessoas; via itens, jams e fóruns [H] | My feed, coleções, biblioteca [F] |

**Padrões observados:**
- O social costuma morar dentro do item e no perfil. Aba própria de feed só no OpenSea; Steam e Product Hunt separam a "comunidade" em site/menu à parte, com fóruns.
- Recomendação de pessoas para pessoas aparece quase sempre como **lista/coleção feita por alguém**: curadores do Steam, "Supported by" e coleções do itch.io, listas do Mercado Livre, coleções/Stacks do Product Hunt e moodboards do Behance. Ela é exibida no item ("recomendado por…") e em um bloco da home.
- Descobrir pessoas: aba "Pessoas" na busca (Behance), ranking/sugestões (OpenSea) ou "seguir criador" a partir do item (Steam). Diretório próprio de criadores é raro fora de contratação (Behance Hire).
- O seletor único de tipo com filtros comuns (itch.io) confirma o Explorar com formato como filtro (D-045).
- Evitar: muitas verticais no menu (OpenSea, Mercado Livre), mais de 10 blocos na home (Steam), rankings diários competitivos e gamificação/jargão (Product Hunt, Steam, OpenSea), excesso de filtros (itch.io).

Fontes: opensea.io/feed; opensea.io/llms.txt; support.opensea.io/en/articles/14995942 e /14995994; opensea.io/blog (OS2, 29/05/2025); developers.mercadolivre.com.br (reputação de vendedores; opiniões); mercadolivre.com.br/l/crie-listas; mercadolivre.com.br/l/afiliados-home; store.steampowered.com; store.steampowered.com/about/curators; partner.steamgames.com/doc/marketing/curators; partner.steamgames.com/doc/store/creator_homepage; producthunt.com; producthunt.com/forums; producthunt.com/products/notion; producthunt.com/@rrhoover; producthunt.com/changes; adobe.com/products/creativecloud/behance-community.html; help.behance.net (Hire Me; serviços; For You); behance.net/blog/hire-freelance-artists-from-behance; itch.io; itch.io/games; itch.io/community; leafo.itch.io; itch.io/updates/introducing-the-games-feed; itch.io/updates/game-collections-and-updated-profile-pages.
