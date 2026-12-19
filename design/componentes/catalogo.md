# Catálogo de componentes (E-F2.5, especificado)

> Estado: **aprovado** (D-055) e **implementado** (E-F3.4, D-076/D-077): base em `assets/css/app.css`, domínio em `apps/core/templates/ui/components/`; vitrine em `/<idioma>/design/`. Base: D-053 (direção visual) e telas D-045 a D-052.
> Valores (cores, tipografia, espaço, raio, movimento): `design/tokens/tokens.json` (fonte única; gerado e com contraste verificado).
> Referência visual navegável: `design/referencias/E-F2.5-design-system.html` (cada componente aparece com o ID abaixo).
> Regras gerais de componentes, acessibilidade e iconografia: `design/README.md` §3.

## Regras que valem para todos
- **Cor por aba:** cada tela usa a cor da aba de origem (Explorar azul, Coleções vermelho, Criadores verde, Perfil amarelo). Telas internas herdam a cor da aba: item → Explorar; coleção aberta → Coleções; perfil do criador → Criadores; Publicar → Perfil.
- **Três usos da cor da aba:** `primary` (preenchimento exato), `primary-strong` (contorno, foco e indicadores, ≥ 3:1) e `primary-text` (texto, ≥ 4,5:1). Os dois últimos são ajustados automaticamente quando a cor exata não tem contraste suficiente.
- **Acabamento Renderizado (20%)** só em: botão primário, seleções (chip, aba e item de menu ativos), checkbox e switch marcados, barra de progresso e logo. Todo o resto fica plano.
- **Estados obrigatórios** de todo componente interativo: padrão, hover, foco visível (anel de 2 px em `focus`, afastado 3 px), pressionado, desabilitado e, quando houver ação assíncrona, carregando.
- **Toque:** alvo mínimo de 44 px no celular, mesmo quando o desenho é menor.
- **Movimento:** 120 ms (hover), 200 ms (card), 320 ms (favoritar, folha e modal). Zerado com "reduzir movimento". Nada se move sozinho.

## Base
| ID | Componente | Variantes | Regras principais |
|---|---|---|---|
| COMP-01 | Botão | Primário (renderizado), secundário (contorno), texto, perigo; tamanhos sm 34 px / md 42 px; só ícone 42 px; largura total no celular | Um primário por tela. Botão que sai do site diz o destino ("Acessar na loja da criadora ↗"). Carregando: spinner + texto mantido. Perigo nunca é primário |
| COMP-02 | Chip / filtro de formato | Padrão, selecionado, removível | Seleção com acabamento renderizado. Removível mostra "×" e fica na linha de filtros ativos |
| COMP-03 | Modos de ver (segmentado) | Galeria, Lista, Feed, Compacto | Só em Coleções (D-048). Ícone + texto; a escolha é lembrada por pessoa |
| COMP-04 | Abas | Linha com sublinhado na cor da aba | Só dentro de perfis (Criações, Coleções, Recomendações). A navegação principal usa o COMP-20 |
| COMP-05 | Campo de texto e área de texto | Vazio, preenchido, foco, erro, desabilitado | Rótulo sempre visível acima. Erro em texto, com a causa e o que fazer, nunca só pela cor |
| COMP-06 | Campo de link (Publicar) | Vazio, verificando, verificado, inacessível | Campo grande com anel na cor do Perfil. Lista as fontes aceitas logo abaixo |
| COMP-07 | Checkbox e switch | Desmarcado, marcado, desabilitado | Marcado com acabamento renderizado. O rótulo inteiro é clicável |
| COMP-08 | Selos e status | Oficial verificado, Comunidade, Escolha da equipe, Patrocinado; status Publicado, Em revisão, Rascunho | No máximo 2 selos por card, em ordem fixa. Cada selo tem tooltip com o critério. "Patrocinado" sempre escrito |
| COMP-09 | Avatar | 28, 32, 36, 56, 96 px; iniciais | Iniciais sobre cor estável por pessoa. Anel na cor do Perfil quando a aba Perfil está ativa |
| COMP-10 | Breadcrumb | — | Em telas internas (item, coleção aberta, perfil do criador, Publicar) |
| COMP-11 | Toast, tooltip, modal, folha inferior | — | Toast com "Desfazer" quando a ação for reversível. No celular, a folha inferior substitui modal e painel lateral. Modal só para confirmar perda de trabalho |
| COMP-12 | Progresso e checklist | — | Usado no Publicar ("Falta pouco: 4 de 8"). O botão final só libera quando os itens obrigatórios estiverem prontos |

## Domínio
| ID | Componente | Variantes | Regras principais |
|---|---|---|---|
| COMP-20 | Cabeçalho do site | Desktop 64 px; celular 56 px | Logo, Explorar · Coleções · Criadores com ponto na cor de cada aba, busca sempre visível, Publicar, avatar. Vidro com desfoque |
| COMP-21 | Barra inferior (celular) | 5 itens | Explorar, Coleções, Criadores, Buscar, Perfil. O item ativo fica na cor da aba |
| COMP-22 | Card de produto | Padrão, sem temperatura, livro (capa vertical), patrocinado, destaque largo | Área clicável única. Capa 16:10, nome, uma linha, formato · autor, preço. Temperatura só com dados |
| COMP-23 | Indicador de temperatura | Morno, Quente, Fervendo | Cor própria (não é a cor da aba). Some quando não há dados |
| COMP-24 | Card de coleção e linha de playlist | Card com mosaico de 3 capas; linha numerada | Card: nome, autor ou "Da equipe", nº de itens, seguidores. Linha: posição, capa, nome, nota "por que está aqui", formato e preço, favoritar |
| COMP-25 | Recomendação (post) | — | Pessoa, coleção de origem, frase entre aspas, card do item, ações (curtir, salvar, ver item). Só recomendações de itens no beta (D-045) |
| COMP-26 | Card de criador | Mosaico de 1, 2 ou 3 obras | Obras primeiro, pessoa depois. Classificação (Solo, Indie Team…) e "o que faz" |
| COMP-27 | Faixa de modalidade | Oficial (selo verificado), comunitária (faixa com Sou o criador · Corrigir · Remover) | Sempre logo abaixo do breadcrumb na página do item |
| COMP-28 | Ficha de confiança | — | Sempre 6 campos na mesma ordem: quem publicou, leva para, preço, funciona em, contém macros/scripts, atualização. Campo sem dado mostra "Não informado" |
| COMP-29 | Faixa de indicadores do item | 5 indicadores (3 no celular) | Indicadores sempre separados, nunca somados numa nota única (D-030) |
| COMP-30 | Linha do tempo | Atividade, status de pedido | Ícone + evento + data. Atividade pessoal marcada "só você vê" |
| COMP-31 | Item da fila de moderação | — | Tipo, item, quem enviou, idade, checagens automáticas, prioridade (D-050) |
| COMP-32 | Capa gerada | App, planilha, jogo, livro | Usada quando não há imagem autorizada. Degradê profundo escolhido pelo nome (sempre o mesmo para o mesmo item), desenho do formato e nome em Inter branco (contraste ≥ 6,3:1). Nunca usa logo de terceiros |

## Estados de página
| Estado | Regra |
|---|---|
| Carregando | Skeleton com a forma final do conteúdo; nunca tela inteira bloqueada |
| Vazio | Ícone, o que aconteceu e uma ação ("Sugerir um item") |
| Erro | Linguagem humana, causa provável, "Tentar de novo"; detalhes técnicos recolhidos; filtros mantidos |
| Fonte externa indisponível | Mostra os dados da última data conhecida; o botão de acesso continua funcionando |
| Sem permissão / offline | Aviso no topo, sem perder o conteúdo já carregado |

## Pendências para a aprovação
- Revisão visual independente (critério do roadmap): a verificação feita até aqui é por código (contraste, estrutura, SVG); falta alguém ver renderizado.
- Ícones: as telas usam traço próprio provisório; a biblioteca definitiva (ex.: Lucide, ISC) entra na implementação.
- Logo: tipográfico provisório até a escolha do nome (`design/README.md`).
