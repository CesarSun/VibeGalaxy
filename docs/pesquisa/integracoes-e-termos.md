# Integrações externas e termos de uso

> Data: 2026-12-15 · Autor: análise técnica (não é parecer jurídico). Legenda: [F] verificado em fonte oficial citada (acesso em 2026-12-15) · [H] inferência · [?] não verificado · ⚖ exige validação jurídica.
> Escopo: importação assistida (URL → rascunho revisado por humano → publicação), cache com atualização em job, links de distribuição externos. Nenhuma conta criada, nenhuma API autenticada chamada, nenhum código executado.
> Falha de acesso a uma página **não** prova que a regra não existe; itens marcados [?] devem ser reconferidos antes da implementação.

## 1. Tabela-resumo

| Integração | Permitido | Limites | Riscos | MVP | Futuro |
|---|---|---|---|---|---|
| GitHub REST/GraphQL | Ler metadados públicos via API; API não é "scraping" no AUP [F] | 60 req/h anônimo; 5.000 req/h token; App ≥5.000 (até 12.500) [F] | Uso de dados pessoais para fins não autorizados; tokens compartilhados para furar limite [F]; hotlink de imagens | Token da plataforma (servidor), requisições condicionais, job serial | GitHub App instalado pelo dono + webhooks de release |
| GitLab.com | Ler projetos públicos via API v4 [H] | 60 req/h anônimo por IP; 5.000 req/h e 100 req/min (Free) autenticado [F] | Termos de API não revisados [?] | Token de serviço, mesmo padrão de cache | Webhooks por projeto do dono |
| Codeberg (Forgejo) | API Forgejo pública em `codeberg.org/api/v1` [H] | Limites não publicados/encontrados [?] | Termos focados em quem hospeda; sem regra explícita para terceiros [F]; infra comunitária sem fins lucrativos | Baixa frequência, User-Agent identificável, contato | Pedir orientação ao Codeberg e.V. antes de volume |
| Hugging Face Hub | API pública de modelos/datasets; repositórios públicos licenciam outros usuários [F] | 500 req/5 min anônimo; 1.000 req/5 min Free (API) [F] | Licenças restritivas/gated (ex. modelos com aceite) [H]; ToS sem regra de scraping [F] | Só metadados (card, licença, downloads), link para a página | Sincronização de versões via token |
| YouTube embed | Embed do player oficial sem modificá-lo [F] | Viewport ≥200×200; nada sobreposto ao player; sem autoplay invisível [F] | Cookies/rastreamento antes de consentimento (UE) ⚖; nocookie não elimina coleta [F/H] | Fachada clique-para-carregar + `youtube-nocookie.com` | Consentimento granular por fornecedor |
| Google Play | Badge só para promover conteúdo no Google Play [F] | Não alterar badge; atribuição legal; certos usos exigem aprovação [F] | Badge usado por terceiro (não o dev) ⚖; ícones/capturas copiados | Link textual "Google Play" em páginas comunitárias; badge só em página oficial [H] | Badge quando o dono reivindicar |
| App Store | Badge licenciado ao desenvolvedor do app, membro do programa [F] | Sem modificar; ≥40 px; 1 badge por layout; crédito legal [F] | Uso por terceiro não previsto [F] ⚖ | Link textual; badge só em página oficial | Idem |
| Steam | Links para lojas; Web API com chave [F] | 100.000 chamadas/dia; não implicar relação com Valve [F] | Capsules são propriedade do publicador/Valve [F]; regras de uso por terceiros não encontradas [?] | Só link + dados fornecidos pelo criador | Web API para preço/estado, com chave |
| itch.io | Widget iframe oficial; API ligada à conta do usuário [F] | API não expõe catálogo arbitrário [F] (conforme visão geral) | "Harvesting" de informações proibido nos termos [F]; publicador mantém direitos [F] | Link + widget opcional (iframe oficial) | OAuth do criador para importar seus jogos |
| Marcas/screenshots de terceiros | Uso nominativo do nome em texto [H] ⚖ | — | Sugerir afiliação; logos e capturas protegidos | Texto, sem logos de terceiros salvo kit oficial | Política formal de marcas |
| Licenças OSS | Descrever e linkar; repositório público é acessível [F] | Licença cobre código, não marca [H] ⚖ | Reusar logo/README/imagens como se licenciados | Não copiar arquivos; citar licença SPDX | — |

## 2. Detalhe por integração

### 2.1 GitHub
- **Termos de API** (ToS seção H, vigência 2026-04-27) [F]: uso abusivo ou excessivo pode suspender o acesso; **proibido compartilhar tokens para exceder limites**; proibido baixar dados para spam ou vender informações pessoais (recrutadores etc.); uso sujeito ao GitHub Privacy Statement. Acesso de alto volume/revenda pode exigir assinatura. Fonte: https://docs.github.com/en/site-policy/github-terms/github-terms-of-service
- **AUP** (https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies) [F]:
  - §7: "scraping" é extração automatizada; **coleta pela API não é scraping**. Scraping do site só para pesquisa (dados não pessoais, publicação open access) ou arquivamento → **VibeGalaxy não deve raspar HTML do GitHub** [H].
  - §8: dados pessoais só para a finalidade autorizada pelo usuário; protegê-los; atender pedidos de remoção e "do not contact" prontamente.
  - §9: uso excessivo pode levar a throttling/suspensão.
- **Rate limits** (https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api) [F]: anônimo 60/h por IP; token pessoal 5.000/h; instalação de GitHub App mínimo 5.000/h, +50/h por repositório e por usuário acima de 20, teto 12.500/h (15.000 em Enterprise Cloud). Secundários: ≤100 requisições concorrentes; 900 pontos/min REST e 2.000 GraphQL; GET = 1 ponto.
- **Cache/ETag** (https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api) [F]: enviar `If-None-Match`/`If-Modified-Since`; **304 autenticado não consome o limite primário**; requisições em série; respeitar `x-poll-interval`; preferir webhooks a polling.
- **Campos disponíveis** em `GET /repos/{owner}/{repo}` [F]: `license`, `stargazers_count`, `homepage`, `pushed_at`, `owner.avatar_url`, entre outros. Releases: `/releases/latest`; assets têm `download_count` e `browser_download_url` (pode responder 302) [F].
- **Link "latest"** [F]: `https://github.com/<o>/<r>/releases/latest` e `.../releases/latest/download/<arquivo>` (só para assets enviados manualmente). Fonte: https://docs.github.com/en/repositories/releasing-projects-on-github/linking-to-releases
- **Dados de usuários (nome, avatar)**: ToS D.5 dá a outros usuários licença de exibir conteúdo **"através do Serviço"** [F] — não cobre explicitamente sites terceiros [H] ⚖. Recomendação: exibir apenas login/organização como atribuição do projeto, avatar como link/hotlink do CDN do GitHub ou omitido; não montar perfis de pessoas; base legal LGPD/GDPR (interesse legítimo) ⚖.
- **Imagens do repositório** (social preview, imagens do README): direitos do autor do repositório; a licença do código pode não cobri-las [H] ⚖. Social preview é configurado manualmente pelo dono [F]; disponibilidade via GraphQL (`openGraphImageUrl`) [?] — não confirmado na página consultada.
- **Hotlink de assets de release**: linkar a página de release é seguro; linkar o download direto funciona tecnicamente [F], mas transfere tráfego e pode parecer distribuição pela plataforma [H]. Preferir link para a página de release.
- **Contagem de downloads**: `download_count` existe por asset [F]; não inclui clones, pacotes ou downloads fora de releases [H] → exibir como "downloads de assets no GitHub", nunca como "downloads totais".
- **Token da plataforma vs. GitHub App do dono** [H, base nos limites F]: token = polling, limite compartilhado por todos os projetos, só dados públicos. App instalado pelo dono = prova de controle (útil para **reivindicação**), webhooks `release`/`repository` eliminam polling, limite por instalação; exige gerenciar segredos, verificar assinatura de webhook e permissões mínimas (metadata read-only, contents read para releases).

### 2.2 GitLab.com e Codeberg
- GitLab.com (https://docs.gitlab.com/user/gitlab_com/rate_limits/) [F]: não autenticado 60/h por IP; autenticado Free 5.000/h com burst de 100/min por usuário; novos limites para Premium/Ultimate previstos para jan/2027. Termos específicos de API do GitLab não revisados [?].
- Codeberg (Terms of Use, commit `638715b9b1`, 2026-08-05: https://codeberg.org/codeberg/org/src/branch/main/TermsOfUse.md) [F]:
  - Hospedagem restrita a **projetos com licença livre/aberta** que permita uso comercial; proíbe projetos majoritariamente gerados por IA e projetos de criptomoeda.
  - Os termos **não tratam** de acesso automatizado, API ou reuso por terceiros; uso da plataforma não transfere direitos autorais.
  - Documentação de uso da API (`docs.codeberg.org/advanced/api-usage/`) retornou 404 em 2026-12-15 [?]; swagger em `codeberg.org/api/swagger` existe, sem limites expostos [F].
  - Risco [H]: Codeberg é mantido por associação sem fins lucrativos e combate crawlers agressivos; volume deve ser mínimo e identificável (User-Agent com contato).

### 2.3 Hugging Face Hub
- ToS (vigência 2022-09-15, https://huggingface.co/terms-of-service) [F]: conteúdo público concede licença a cada **usuário**; licenças dos repositórios prevalecem; ninguém pode remover referência à licença; HF pode remover conteúdo a qualquer momento. Não há cláusula de scraping.
- Rate limits (set/2025, https://huggingface.co/docs/hub/rate-limits) [F]: janelas de 5 min; API 500 (anônimo/IP), 1.000 (Free), 2.500 (PRO); 429 com cabeçalhos `RateLimit`.
- Riscos [H]: modelos "gated" ou com licenças de uso responsável (OpenRAIL, Llama etc.) — exibir licença exatamente como declarada e não resumir permissões ⚖; não espelhar pesos/arquivos.

### 2.4 YouTube
- Developer Policies (https://developers.google.com/youtube/terms/developer-policies) [F]: não modificar, bloquear nem sobrepor o player, links e anúncios; sem playback em segundo plano; não cobrar nem condicionar a reprodução; política de privacidade deve citar a do Google e uso de cookies; verificar status "Made for Kids" e desligar rastreamento nesses casos; autoplay desligado reduz coleta antes da interação.
- Required Minimum Functionality (https://developers.google.com/youtube/terms/required-minimum-functionality) [F]: viewport ≥200×200 px; nada à frente do player; autoplay só com >50% visível; miniatura que inicia reprodução ≥120×70 px.
- Privacy-enhanced mode (https://support.google.com/youtube/answer/171780) [F]: views não influenciam a experiência no YouTube e anúncios ficam não personalizados; a página **não afirma** ausência de cookies/armazenamento local.
- **Fachada clique-para-carregar** [H]: não há regra explícita; aceitável se a imagem **substitui** (não sobrepõe) o iframe até o clique e a miniatura é a oficial (≥120×70). Na UE/Brasil, carregar o iframe só após consentimento ou clique informado ⚖ (diretiva ePrivacy; GDPR; LGPD).

### 2.5 Google Play e App Store
- Google Play (https://developer.android.com/distribute/marketing-tools/brand-guidelines) [F]: badge disponível para **desenvolvedores** que distribuem o app, para promover conteúdo no Google Play; criativos com marcas Google devem ser aprovados pela equipe de marca; nome "Google Play" e ícone da loja com restrições. Regras detalhadas do badge (Partner Marketing Hub) não acessadas — URL deu 404 [?].
- App Store (https://developer.apple.com/app-store/marketing/guidelines/) [F]: licença do badge vale para **seus** apps e enquanto membro do Apple Developer Program; sem modificar, ≥40 px na tela, um badge por layout, App Store primeiro se houver outros; linha de crédito de marca; não sugerir associação com a Apple.
- Implicação [H] ⚖: em páginas comunitárias/editoriais o VibeGalaxy **não é o desenvolvedor** → usar link textual ("Disponível no Google Play"); badges oficiais só em páginas oficiais/reivindicadas, com o criador como responsável. Ícones e capturas das fichas pertencem aos desenvolvedores/lojas → não copiar; pedir ao criador.

### 2.6 Steam e itch.io
- Steam Web API Terms (https://steamcommunity.com/dev/apiterms) [F]: 100.000 chamadas/dia; chave confidencial; sem marketing não solicitado; dados de usuários só quando o próprio usuário pede; não implicar relação com a Valve; links Valve sem `nofollow`.
- Capsules/screenshots (https://partner.steamgames.com/doc/store/assets) [F]: especifica formatos; **não regula uso por terceiros** → tratá-los como obra do publicador [H]. Usar só com autorização do criador ou envio próprio.
- itch.io: API servidor ligada à **conta do usuário** via chave/OAuth; widget iframe gerado pelo publicador ou link "Embed" na página [F] (https://itch.io/docs/api/overview). Termos proíbem "harvesting" de informações sobre outros e publicadores mantêm direitos [F] (https://itch.io/docs/legal/terms) → sem raspagem; widget oficial ou link.

### 2.7 Marcas, logos e capturas de terceiros ⚖
- [H] Citar o nome de um produto para identificá-lo ("Alternativas a X") tende a ser uso nominativo/referencial admitido em várias jurisdições, desde que: só o necessário (texto, não logo estilizado), sem sugerir patrocínio/afiliação, sem comparação enganosa. No Brasil, LPI art. 132, IV e regras de publicidade comparativa (CONAR) ⚖; nos EUA, doutrina de nominative fair use ⚖; na UE, Diretiva 2015/2436 art. 14 ⚖.
- [H] Logos são marcas **e** obras protegidas; evitar no MVP, salvo kits oficiais com regras atendidas (ex. GitHub, Google, Apple têm diretrizes próprias).
- [H] Capturas de tela de software alheio contêm obra protegida (UI, conteúdo); usar apenas capturas enviadas/autorizadas pelo criador; em página "Alternativas" não usar screenshot do produto famoso.
- Rótulo obrigatório de páginas comunitárias: "Página não oficial, criada pela comunidade; não afiliada a <produto>" [H].

### 2.8 Licenças de código aberto
- [H] A licença do repositório cobre o que o titular declarou (normalmente código); **não** concede direitos de marca (Apache-2.0 §6 exclui expressamente marcas [F, texto da licença]; MPL-2.0 §2.3 idem [F]); documentação, logo e imagens podem ter licença diferente ou nenhuma.
- [H] Descrever o projeto, citar o identificador SPDX e linkar não é redistribuição; copiar README, imagens ou binários seria. HF exige manter referência à licença [F].
- [H] Licença ausente (`license: null`) = todos os direitos reservados → exibir "sem licença declarada" e não copiar nada.

## 3. Regras práticas para o produto

**Copiar (armazenar em cache e exibir)**
1. Fatos/metadados curtos da API: nome, dono/organização (login), linguagem, licença (SPDX), estrelas, datas de atualização e release, tag da versão, URL do site/docs. Fatos não são protegidos por direito autoral na maioria das jurisdições [H] ⚖.
2. Descrição curta do repositório (1–2 frases) com atribuição e link; a revisão humana pode reescrevê-la [H].

**Só linkar (não copiar)**
3. README, documentação, imagens do README, social preview, capsules, ícones e capturas de lojas, binários e assets de release.
4. Downloads: link para a página do release ou da ficha da loja; nunca espelhar arquivos; "latest" via URL oficial `/releases/latest`.
5. Imagens próprias da página só por upload/autorização do criador (página oficial) ou arte genérica gerada pela plataforma.

**Cache e consultas**
6. Nenhuma consulta externa por visualização; job em fila serial, com ETag/`If-None-Match` (GitHub) e backoff em 429/403; intervalo adaptativo (ativo: diário; inativo: semanal) [H].
7. Um token de serviço por provedor, guardado em segredo; nunca vários tokens para somar limites (proibido no GitHub [F]).
8. User-Agent identificável com URL de contato; respeitar `Retry-After`/`x-poll-interval`.
9. Registrar data da última sincronização e exibir "dados de <fonte> em <data>".

**Atribuição**
10. Toda página mostra fonte e link ("Dados do GitHub"), licença declarada e tipo da página (oficial/comunitária/editorial).
11. Marcas de terceiros só em texto; badges oficiais só em páginas reivindicadas pelo desenvolvedor.

**Dados pessoais**
12. Guardar o mínimo do dono (login, tipo usuário/organização); não coletar e-mails, seguidores nem contribuidores; não usar para contato/marketing (proibido em GitHub e Steam [F]).
13. YouTube via fachada + `youtube-nocookie.com`, iframe só após clique/consentimento.

**Remoção**
14. Canal de remoção/correção em toda página (criador, titular de marca, pessoa citada), com prazo de resposta e processo de notificação e contranotificação ⚖.
15. Se o repositório sumir, ficar privado ou retornar 404/451, despublicar dados importados no próximo ciclo e manter só o registro mínimo [H].
16. Reivindicação via GitHub App/OAuth do provedor (prova de controle) antes de liberar badges e sincronização automática.

**Agente de curadoria (futuro)**
17. Usa só APIs oficiais, gera sugestões para revisão humana; nunca publica nem raspa HTML [H].

## 4. Pontos para o advogado ⚖
1. Base legal (LGPD/GDPR) para exibir login/avatar de criadores obtidos de APIs públicas e para páginas comunitárias sem consentimento prévio; necessidade de aviso aos titulares.
2. Alcance da licença do ToS GitHub D.5 ("através do Serviço") e equivalente do HF ("each User"): cobre exibição em site terceiro de descrição e avatar?
3. Copiar descrição curta de repositório: citação, fato ou obra protegida? Limite seguro de extensão.
4. Páginas "Alternativas a <produto>": uso nominativo de marca e publicidade comparativa no Brasil, UE e EUA; necessidade de disclaimer.
5. Uso de badges Google Play/App Store por plataforma que não é a desenvolvedora; se proibido, redação do link textual.
6. Hotlink de imagens e de assets de terceiros: responsabilidade e risco de violação de direitos.
7. Procedimento de notificação e remoção (Marco Civil art. 19/21, DMCA §512, DSA na UE) e enquadramento do VibeGalaxy como provedor de aplicação/hospedagem.
8. Consentimento de cookies para embed do YouTube (ePrivacy/GDPR, ANPD) e responsabilidade conjunta por dados coletados pelo iframe.
9. Compatibilidade de uso comercial (monetização futura) com os termos do Steam Web API e com dados do Codeberg.
10. Licenças de modelos de IA (OpenRAIL, Llama etc.): como exibir sem parecer interpretação jurídica.

## 5. Não verificado / a reconferir
- [?] Regras detalhadas do badge Google Play no Partner Marketing Hub (404 em 2026-12-15).
- [?] Limites e política de automação do Codeberg (página `api-usage` 404).
- [?] Termos específicos de API do GitLab.com e do itch.io (só termos gerais/visão geral lidos).
- [?] Campo GraphQL `openGraphImageUrl` do GitHub e regras de uso de imagens de usuários do CDN do GitHub.
- [?] Diretrizes da Valve para uso de capsules por imprensa/sites (página "Graphical Asset Rules" não lida).
- [?] Diretrizes de marca do GitHub (`brand.github.com`) não lidas.
- [?] Se 304 também não conta no GraphQL do GitHub (documentação lida trata de REST).
