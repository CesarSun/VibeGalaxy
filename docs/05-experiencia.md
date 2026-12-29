# 05 · Experiência — arquitetura da informação, telas e fluxos

> Fonte única de UX (o que aparece, onde, quando e por quê). Aparência: `design/README.md`. Consolidado em 2026-12-15.
> **Decisão conjunta (D-020):** este documento é o ponto de partida da F2; telas e fluxos são fechados com o dono, que traz ideias e referências próprias. Wireframes e protótipos só valem após aprovação com versão.

## 1. Princípios de UX
1. **Loja + comunidade** (D-021) para **qualquer pessoa** (D-033): a home equilibra **pesquisa direcionada** (busca por necessidade, alternativas) e **descoberta espontânea** (destaque cinematográfico, vitrines, comunidade).
1a. **Linguagem acessível:** a interface fala por necessidade e resultado ("Organize suas finanças"); termos técnicos (release, repositório, licença) aparecem em segundo plano, com explicação, para quem quiser.
2. **Descobrir por problema e por alternativa** ("escrever um livro", "alternativa ao Notion"), não só por categoria técnica.
3. **Confiança e origem visíveis em 3 segundos:** modalidade da página (Oficial / Comunidade / Editorial), estágio, classificação do criador, selos (Domínio verificado, Conta vinculada; o selo Verificado tem desenho próprio, planeta com visto e órbita, D-093), indicadores separados (temperatura, avaliação, popularidade, discussão).
4. **Uma ação principal por área**; poucos elementos simultâneos; espaço negativo generoso (D-032).
5. **Transparência:** cada vitrine diz por que o item está ali; patrocinado e editorial sempre rotulados; destino dos links sempre visível ("Abrir no GitHub Releases").
1b. **Públicos-âncora do beta (D-042):** criadores independentes que divulgam fora do meio técnico e pessoas comuns/profissionais práticos com dores do dia a dia. Home e fluxos do beta não são desenhados para empresas e equipes.
1c. **Quatro formatos, uma experiência (D-041):** software/app, planilha/arquivo útil, jogo e livro/guia convivem nos mesmos cards, busca e páginas; o formato aparece como rótulo discreto e filtro, nunca como seções com linguagens visuais diferentes.
6. **Funcionar com conteúdo real indie:** imagens fracas, capturas claras, ausência de mídia (capas geradas) e textos longos em espanhol/português.

## 2. Arquitetura da informação

### 2.1 Navegação principal (E-F2.2, D-045 a D-049)
| Área | Conteúdo | Disposição aprovada (esboço) |
|---|---|---|
| **Explorar** (entrada do site) | Catálogo de itens dos 4 formatos (D-041); formato e "Funciona no navegador" como filtros; destaque como card largo | Catálogo direto: filtros + grade |
| **Coleções** | Listas temáticas da equipe e da comunidade; "em alta na comunidade" (recomendações de itens, D-045) | Revista: coleção em destaque + em alta; abaixo, modos de ver Galeria · Lista · Feed · Compacto (D-048) |
| **Criadores** | Diretório de pessoas pelo que fazem, com portfólio em mosaico | Criador em destaque + grade (D-047) |
| **Perfil** (4ª aba, D-090) | Área pessoal: o que fazer agora, salvos, minhas criações com o estado, coleções que sigo (criar coleções: só administradores no beta, D-059), minhas recomendações, equipes; **Publicar** como extensão; configurações da conta em página própria (engrenagem). Atividade fica fora do beta | Painel (D-047, D-090); Publicar = "Rascunho primeiro" (D-049) |
| **Busca** (sempre visível no cabeçalho) | Não é tela separada (D-051): ao digitar, o Explorar vira resultados com abas Itens · Coleções · Pessoas, relevância e, para frases, "Resposta guiada" com 3 escolhas explicadas | Explorar com busca |
| Alternativas, Comunidade como feed próprio, Incubadora, Desafios | Entram só quando tiverem conteúdo/volume | Evolução |

Página do item: "Loja de apps" (D-049). Coleção aberta: "Playlist" (D-052). Perfil público do criador: "Vitrine + abas"; Reivindicar: "Etapas com status"; Fila de moderação: "Caixa de entrada" (D-050). Recomendação de pessoas para contratar fica para a evolução (D-043, D-045). Esboço em blocos: `design/referencias/E-F2.2-plantas-blocos.html`. Todos os produtos aparecem por padrão; independentes priorizados nas áreas de descoberta; filtros por classificação do criador; na busca, relevância primeiro (D-024). Seletor de idioma e tema sempre acessíveis.

### 2.2 Mapa de telas
```mermaid
flowchart TD
  subgraph Publico[Público]
    T01[TELA-01 Home / Descobrir]
    T02[TELA-02 Busca, filtros e resultados]
    T03[TELA-03 Categoria / Tipo]
    T04[TELA-04 Página do projeto]
    T05[TELA-05 Perfil do criador]
    T06[TELA-06 Coleção editorial]
    T07[TELA-07 Lançamentos]
    T08[TELA-08 Alternativas a X - C]
    T09[TELA-09 Comparador - C]
    T10[TELA-10 Como funcionam os rankings - C]
    T11[TELA-11 Institucionais e legais]
    T12[TELA-12 Entrar / Cadastrar]
  end
  subgraph Conta[Usuário logado]
    T13[TELA-13 Conta, idioma, privacidade]
    T14[TELA-14 Favoritos]
    T15[TELA-15 Minhas publicações e contribuições]
  end
  subgraph Pub[Publicação]
    T20[TELA-20 Publicar: escolher modalidade]
    T21[TELA-21 Importar do GitHub / colar link]
    T22[TELA-22 Assistente da ficha]
    T23[TELA-23 Reivindicar página - C]
    T24[TELA-24 Correção / remoção]
    T25[TELA-25 Painel do criador e métricas]
  end
  subgraph Admin[Moderação e admin]
    T30[TELA-30 Painel operacional]
    T31[TELA-31 Fila unificada]
    T32[TELA-32 Caso: publicação, reivindicação, denúncia]
    T33[TELA-33 Usuários e criadores]
    T34[TELA-34 Taxonomia, atributos, produtos de referência]
    T35[TELA-35 Coleções editoriais e ativação de vitrines]
    T36[TELA-36 Auditoria]
  end
  T01 --> T02 & T03 & T04 & T06 & T07 & T08
  T02 --> T04 & T09
  T04 --> T05 & T23 & T24 & T09
  T20 --> T21 --> T22
  T31 --> T32
```
"C" = complementos; demais telas no núcleo (vitrines e recursos comunitários dentro delas seguem a etapa de cada requisito).

### 2.3 Administração (D-074)
- Aba **Administração** só para contas com papel; começa com convites, contas e papéis e cresce com cada funcionalidade (fila de moderação, coleções, reivindicações). Telas a desenhar em blocos e aprovar.
- **Disposições aprovadas (D-075):** aba no cabeçalho com contador; menu lateral; convites em lista + formulário; contas em caixa de entrada; tela de equipe por papel; registro de ações em linha do tempo (esboço: `design/referencias/E-F3.6-administracao-blocos.html`).
- **Ações rápidas no conteúdo** (botão "⋯ Administrar" na página e "⋯" nos cards; remoção com janela de motivo; página de aviso no lugar do conteúdo removido) para quem tem papel, nas próprias páginas do site (ex.: remover com o aviso "isso viola as nossas regras de conduta"), sempre com confirmação e registro na auditoria.

## 3. Conteúdo das telas principais
| Tela | Essencial | Não aparece |
|---|---|---|
| TELA-01 Home | Destaque cinematográfico editorial (1 projeto ou coleção, imagem tratada ou capa gerada); vitrines ativas parcialmente visíveis abaixo; busca proeminente; categorias por problema; CTA discreto "Publicar" | Vitrines abaixo do limiar; carrossel sem setas, bolinhas e pausa (D-094); banners piscando; mais de uma ação principal no destaque |
| TELA-02 Busca | Campo com sugestões; filtros (painel lateral no desktop, folha inferior no mobile); chips ativos; Independentes/Todos; ordenação; "comparar" (C); estado vazio com sugestões e "sugira um projeto" | — |
| TELA-04 Projeto | Topo: capa/mídia, nome, slogan, criador + classificação, **faixa de modalidade** (comunitária: "não administrada pelo criador" + Sou o criador / Corrigir / Remover), estágio, selos, indicadores separados; ação principal "Acessar" com destino explícito; favoritar; galeria (se houver mídia autorizada); descrição; atributos; distribuição (origem, versão, data); avaliações e comentários (C); alternativas e semelhantes | Download direto de executável em página não reivindicada; logos/capturas sem autorização; badge oficial de loja em página não reivindicada |
| TELA-05 Criador | **Portfólio multidisciplinar (D-041):** identidade (banner opcional), bio, classificação, todas as criações agrupáveis por formato com destino explícito ("Na Amazon", "No itch.io", "No GitHub"), reputação; botão "Falar com quem fez" (D-092) | Conversas no site (D-092, Parte 2) |
| TELA-08 Alternativas a X | Produto de referência (texto, sem logo), aviso "não oficial", lista de alternativas com atributos lado a lado e filtros | Imagens de marca do produto de referência |
| TELA-21 Importar | Colar URL → pré-visualização dos metadados com origem; campos marcados "reescreva com suas palavras"; detecção de duplicidade | Cópia automática do README |
| TELA-23 Reivindicar | Escolha da prova (GitHub, domínio, arquivo, análise manual), instruções claras nos 3 idiomas, estado do pedido | — |
| TELA-31 Fila | Itens por prioridade e idade; checagens automáticas; tradução interna de apoio; ações com motivo | — |

**Estados obrigatórios:** carregando (skeleton), vazio (explica e sugere ação), erro (humano + tentar de novo), sem permissão, offline (aviso), **fonte externa indisponível** ("dados de <data>"), **vitrine desativada** (some sem deixar buraco).

## 4. Fluxos principais

### 4.1 Descobrir e acessar
```mermaid
flowchart LR
  A[Home, busca, Google, alternativa a X] --> B{Sabe o que quer?}
  B -->|sim| C[Busca + filtros / comparador]
  B -->|não| D[Vitrines, categorias, coleções]
  C --> E[Página do projeto]
  D --> E
  E --> F{Confia?}
  F -->|sim| G[Acessar fonte oficial - clique registrado]
  F -->|depois| H[Favoritar - login se anônimo]
  F -->|não| I[Alternativas / semelhantes]
  I --> E
```

### 4.2 Publicar (oficial, comunitária ou editorial)
Escolher modalidade (Oficial exige prova de vínculo — RF-PUB-01) → colar URL: **repositório GitHub** (importação de metadados via API) ou **site** (apenas checagens automáticas — URL ativa, HTTPS, proteção SSRF — sem extrair metadados) → rascunho → completar ficha (descrição original, estágio, atributos, idioma, mídia autorizada ou capa gerada) → aceitar política → checagens automáticas → fila de moderação → decisão com motivo (e-mail no idioma do usuário) → publicado em Lançamentos. Comunitária publicada → convite ao criador (C).

### 4.3 Reivindicar (complementos; obrigatório antes da abertura)
Página comunitária → "Sou o criador" → prova → verificação (automática ou caso manual) → contestação possível → administração transferida com histórico → página Oficial; avaliações e comentários preservados.

### 4.4 Corrigir ou remover
Qualquer pessoa → motivo + evidência → fila (prioridade conforme o tipo) → decisão motivada → resposta → contestação única.

### 4.5 Avaliar, votar, comentar (complementos)
Ação → login se necessário → regras do nível da conta (`03-descoberta.md` §1) → publicação ou fila → criador notificado → resposta oficial identificada.

## 5. Navegação
- **Desktop:** cabeçalho mínimo (logo, Explorar, Coleções, Criadores, Perfil como 4ª aba (D-090), busca, idioma, tema; Administração só para a equipe). Rodapé com transparência, legal, idioma e tema.
- **Mobile:** cabeçalho compacto com busca; barra inferior com 5 itens (Explorar, Coleções, Criadores, Buscar, Perfil); ação "Acessar" fixa na página do item.
- **Idioma:** troca mantém a página; aviso "Original em português" quando a descrição não estiver no idioma da interface.
- **Painéis:** barra lateral recolhível; filtros persistidos na URL.

## 6. Sequência de design e prototipagem (F2, em conjunto)
Ver blocos E-F2.x em `07-roadmap.md`. Testes obrigatórios dos protótipos: 3 idiomas + pseudolocalização; desktop e mobile; tema escuro (padrão) e claro; conteúdo real (projetos indie com mídia fraca, sem mídia e com capturas claras); orçamento de desempenho visual (destaque cinematográfico dentro de RNF-01).
