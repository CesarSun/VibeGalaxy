# 03 · Descoberta, rankings e recomendações

> Estado: **proposta** (D-007). Princípio: **regras simples, mensuráveis, auditáveis e publicadas**. Machine Learning só quando houver dados e necessidade (§7).
> Valores numéricos (pesos, janelas, limiares) são **parâmetros iniciais** a calibrar com dados reais; ficam em configuração versionada, nunca espalhados no código.

## 0. Vitrines com ativação progressiva (aprovado — D-031; beta — D-036; fórmulas pendentes — D-007)

> Planejamento, implementação e **ativação** são etapas distintas: uma vitrine pode estar implementada e desligada até atingir seu critério mínimo. Ativação/desativação é configuração no admin, registrada em auditoria. Limiares são valores iniciais [H] a calibrar.

### 0.1 Indicadores separados (D-030)
| Indicador | Significa | Fonte | Usado em |
|---|---|---|---|
| 🔥 **Temperatura** | Interesse e tendência **recentes** | Votos ponderados + favoritos + cliques de saída dos últimos 7 dias vs. 28 dias | Em alta, Descobertas da comunidade |
| ⭐ **Avaliação** | Qualidade percebida | Média bayesiana das notas | Mais bem avaliados |
| 📈 **Popularidade** | Volume de uso/interesse | `E(30d)` absoluto | Mais populares |
| 💬 **Discussão** | Interação comunitária | Comentários e respostas válidos | Exibido no card/página; não ranqueia sozinho |
| 🏅 **Reputação** | Histórico do criador/usuário | Contribuições aceitas, avaliações dos produtos, ausência de sanções | Desempate, peso de votos |
Um produto pode ser popular, estar esfriando e ter ótima avaliação — os três aparecem separados na página.

### 0.2 Vitrines
| Vitrine | Etapa | Critério | Mínimo para ativar (por idioma/escopo) |
|---|---|---|---|
| Lançamentos | Núcleo (beta) | Publicação contínua (D-012), ordem por data de aprovação | ≥ 4 itens em 14 dias; senão "Recém-chegados" (30 dias) |
| Escolhas da equipe | Núcleo (beta) | Coleções editoriais com curador e justificativa | ≥ 4 itens |
| Descobertas da semana | Núcleo (beta) | **Retrospectiva semanal** (D-012): projetos aprovados na semana anterior, seleção editorial + favoritos/cliques de saída como desempate; publicada uma vez por semana e arquivada | ≥ 4 itens na semana; senão a retrospectiva cobre 2 semanas |
| Mais na categoria | Núcleo (beta) | Mesma categoria/necessidade, ordenada por qualidade da ficha | ≥ 4 itens |
| Produtos semelhantes | Núcleo (beta) | Tags/categoria/necessidade (similaridade) | ≥ 3 com similaridade mínima; senão "Mais na categoria" |
| Alternativas | Complementos | Relação moderada "é alternativa a" | ≥ 3 alternativas aprovadas para o produto de referência |
| Descobertas da comunidade | Complementos | Publicações **comunitárias** recentes com temperatura positiva | ≥ 6 itens com ≥ 5 votos ponderados |
| Em alta | Complementos | Crescimento de temperatura 7d vs. 28d | ≥ 6 itens com `E(7d) ≥ 20` |
| Mais populares | Complementos | Popularidade 30 dias | ≥ 8 itens com `E(30d) ≥ 30` |
| Mais bem avaliados | Complementos | Média bayesiana | ≥ 6 itens com ≥ 3 avaliações válidas |
| Hidden Gems | Complementos | Boa avaliação ou alta taxa de interesse com **pouca exposição** (visualizações abaixo do percentil 40) | ≥ 6 itens; categoria com ≥ 30 projetos |
| Projetos open source | Complementos | Atributo código aberto + licença OSI declarada | ≥ 6 itens |
| Projetos gratuitos | Complementos | Modelo de preço gratuito | ≥ 6 itens |
| Patrocinados / destaques pagos | Etapa comercial 3 | Slot rotulado, fora dos rankings orgânicos; nunca em página não reivindicada | — |
| Recomendações personalizadas | Evolução | Histórico do usuário | Usuário com ≥ 3 interações e base ≥ 5 mil usuários ativos |

### 0.3 Regras contra vitrines vazias, repetitivas ou enganosas
1. Abaixo do mínimo, a vitrine **não aparece** (ou usa o fallback indicado) — nunca é preenchida com itens sem sinal.
2. Diversidade: máx. 2 projetos do mesmo criador por vitrine; um projeto em no máx. 2 vitrines da home ao mesmo tempo.
3. **Contra o favorecimento permanente de antigos:** janelas de tempo em Em alta/Descobertas; Populares e Mais bem avaliados com decaimento (avaliações > 18 meses pesam 0,5); slot de exploração (1 a cada 8) para projetos recentes de ficha completa; Hidden Gems.
4. Rotação diária de empates (semente registrada).
5. Critério de cada vitrine em uma linha + link para "Como funcionam os rankings".
6. Separação rígida: **orgânico** (regras), **editorial** ("Escolha da equipe", curador e justificativa registrados), **patrocinado** ("Patrocinado", slot próprio, máx. 1 a cada 6 cards).
7. **Todos os produtos aparecem**; nas áreas de descoberta (home e vitrines) os independentes são **priorizados** (ex.: ≥ 2/3 das posições de cada vitrine reservadas a independentes quando houver itens elegíveis — parâmetro a discutir em D-007); na busca direcionada a relevância prevalece (D-024); produtos de referência nunca entram em vitrines de descoberta.
8. Auditoria leve: a agregação diária grava a lista do dia de cada vitrine com a versão da regra (`ranking.v1`).

## 1. Sinais (entradas)

Todos registrados por RF-EVT-01 (`02-requisitos.md` §7), deduplicados por **(ator, produto, tipo, dia)**. Ator = usuário logado ou visitante anônimo (identificador de sessão com hash e rotação; sem IP bruto armazenado).

| Sinal | Peso inicial | Observação |
|---|---|---|
| Visualização da página do produto (≥ 5 s ou rolagem) | 1 | Barato de forjar → peso baixo |
| Clique de saída (acessar/comprar/demo) | 4 | Principal sinal de intenção no MVP |
| Favorito | 6 | Só conta logado |
| Voto | 5 | Conta logada nível Padrão+; peso `t` por nível (tabela de níveis abaixo) |
| Avaliação publicada | 8 | Só conta logado; nota entra separadamente na qualidade |
| Compra / download (V2) | 15 / 6 | Sinal mais forte; compra reembolsada é removida |

**Níveis de conta (definição única, usada em rankings, avaliações e moderação):**

| Nível | Critério | Peso `t` | Pode avaliar | Avaliação publicada |
|---|---|---|---|---|
| Anônimo | Sem login | 0,3 | Não | — |
| Nova | E-mail verificado, conta com < 3 dias | 0,5 | Não | — |
| Padrão | E-mail verificado, ≥ 3 dias, sem sinalizações | 0,8 | Sim | Na hora, moderação posterior |
| Confiável | Padrão + OAuth vinculado + ≥ 30 dias **ou** compra verificada (V2) | 1,0 | Sim | Na hora |
| Suspeita | Sinalizada por regra ou moderador | 0 | Não | Fila de moderação |

Interação do próprio criador ou dos membros da equipe = 0.

**Engajamento ponderado** de um produto numa janela *J*: `E(J) = Σ peso_sinal × t_ator`.

## 2. Fórmulas de referência (detalhe das vitrines de §0.2; etapas e ativação valem as de §0; **a lista única de vitrines é a de §0.2** — linhas marcadas "adiada" são só referência futura)

| Vitrine | Pergunta que responde | Critério conceitual | Janela | Elegibilidade |
|---|---|---|---|---|
| **Lançamentos** | O que acabou de chegar? | Ordem por data de publicação (aprovação); no MVP, agrupado por semana do ciclo de lançamento | 14 dias | Aprovado e com ficha completa |
| **Em alta** | O que está crescendo agora? | `Score = E(7d) / (E_base + k)`, com `E_base = E(28d anteriores)/4` e `k = 10` (suaviza produtos pequenos); mínimo absoluto `E(7d) ≥ 20` | 7 d vs. 28 d | Aprovado há ≥ 3 dias |
| **Populares** | O que mais gente usa? | `E(30d)` absoluto | 30 dias | — |
| **Mais baixados** (V2) | — | Downloads únicos | 30 dias | Produtos com arquivo hospedado |
| **Mais vendidos** (V2) | — | Vendas líquidas (sem reembolso) | 30 dias | Produtos pagos |
| **Mais bem avaliados** | O que tem melhor qualidade percebida? | Média bayesiana: `(C·m + Σnotas) / (C + n)` com `m` = média global e `C = 5`; exige `n ≥ 3` | Todo o histórico, com notas > 18 meses pesando 0,5 | Nota válida (não oculta pela moderação) |
| **Atualizados recentemente** — *adiada; fora da lista única de §0.2* | O que está vivo e evoluindo? | Data da última versão com changelog não trivial (≥ 40 caracteres); no máximo 1 entrada a cada 7 dias por produto | 30 dias | Produto com ≥ 30 dias de vida (lançamento não conta como "atualização") |
| **Destaques editoriais** | O que a curadoria recomenda? | Seleção manual em coleções temáticas com período, justificativa e autor registrados | Definida na coleção | Rótulo "Escolha da equipe" |
| **Patrocinados** (etapa comercial 3) | — | Venda de slot; **nunca** misturado nos rankings orgânicos; rótulo "Patrocinado" visível; máx. 1 a cada 6 cards; mesma régua de qualidade da moderação | Contrato | Criador em dia, produto aprovado |
| **Recomendados para você** (V3) | O que combina comigo? | Afinidade de conteúdo: categorias/tags dos favoritos, avaliações e visualizações do usuário × produtos não vistos, ponderados por qualidade; fallback para Populares da categoria preferida | 90 dias de histórico | Usuário logado com ≥ 3 interações |
| **Semelhantes** | E se eu quiser alternativas? | MVP: similaridade de Jaccard de tags + mesma categoria + mesmo tipo; V3: co-favoritos ("quem favoritou X também favoritou Y") | — | Exclui produtos do mesmo criador (vão em "Mais deste criador") |
| **Novos criadores** — *adiada; fora da lista única de §0.2* | Quem está chegando? | Criadores cujo primeiro produto foi aprovado há ≤ 60 dias, ordenados por qualidade da ficha + E(14d) | 60 dias | Conta vinculada |
| **Estrelas nascentes** (potencial e pouca exposição) — *adiada; fora da lista única de §0.2* | O que é bom mas pouco visto? | Produtos com `visualizações(30d)` abaixo do percentil 40 **e** taxa de interesse alta: `(cliques + favoritos) / visualizações` acima do percentil 70, com `visualizações ≥ 30` | 30 dias | Não aparece em Em alta/Populares no mesmo período |

## 3. Produtos novos sem histórico (cold start)
1. Vitrine **Lançamentos** garante exposição por 14 dias.
2. **Slots de exploração**: em Em alta e Populares, 1 a cada 8 posições é sorteada entre produtos com < 30 dias e ficha de qualidade alta (sorteio registrado).
3. **Qualidade da ficha** (0–100, objetiva): descrição ≥ 300 caracteres, atributos universais preenchidos, mídia própria ou autorizada, demo/vídeo, notas de versão, domínio verificado, link de suporte. Páginas comunitárias não são penalizadas por não terem mídia (capas geradas). Usada como desempate.

## 4. Diversidade
- Regras de §0.3; com volume (categoria ≥ 30 projetos), também **3 da mesma categoria** a cada 10 posições.
- A home alterna vitrines de critérios diferentes (crescimento, qualidade, editorial, novidade).
- Busca: relevância textual primeiro; desempate por qualidade da ficha e média bayesiana — **nunca** por patrocínio.

## 5. Relevância por categoria
Toda vitrine existe também filtrada por categoria e tipo (ex.: "Em alta em Escrita"). Percentis e limiares são calculados **dentro da categoria** quando ela tiver ≥ 30 produtos; senão, usa-se o global.

## 6. Prevenção de manipulação
| Ameaça | Controle |
|---|---|
| Votos/favoritos de contas falsas | Peso por confiança (§1); conta nova pesa menos; Turnstile no cadastro; e-mail verificado; limite de ações por hora |
| Anel de votos (grupos que se votam) | Núcleo/complementos: limites por conta, peso por nível, revisão manual de picos; detecção estatística de pares recíprocos e rajadas (> 3 desvios) só quando houver volume (gatilho de §0.2) |
| Autopromoção | Interações do criador e da equipe = 0; mesmo dispositivo/sessão do criador = 0 |
| Avaliações falsas | 1 por conta e produto; só nível Padrão ou superior (§1); texto mínimo; moderação pós-publicação com sinalização; selo "compra verificada" na V2 |
| Tráfego artificial de cliques | Deduplicação por ator/dia; bots filtrados por user-agent, rate limit e Cloudflare; anônimos com peso 0,3 |
| "Atualização falsa" para subir | Regras de changelog (§2) e intervalo mínimo |
| Pagamento por destaque disfarçado | Patrocinado só no slot rotulado; editorial com autor e justificativa registrados |
| Denúncias coordenadas para derrubar concorrente | Ocultação provisória só por regra ponderada (nível e histórico de quem denuncia), nunca por contagem bruta; revisão humana antes de remoção |
| Publicação comunitária maliciosa (link para pirataria/malware) | Só links para fontes oficiais; checagens automáticas; nível Padrão+ para publicar; quarentena em denúncia de segurança |

Toda penalidade é **registrada** (motivo, regra, data) e reversível pela moderação.

## 7. Auditoria e transparência
- **Agregação diária** grava a lista de cada vitrine (`SHELF_RESULT`): vitrine, versão da regra, parâmetros e posição — suficiente para auditoria no MVP; cálculo horário só se Em alta exigir.
- Fórmula e parâmetros versionados em código/configuração (`ranking.v1`), com teste automatizado de cada regra.
- Página pública **"Como funcionam os rankings"** explicando os critérios sem expor limiares antifraude.
- O criador vê no painel em quais vitrines o produto apareceu e por quê ("Em alta: crescimento de 3,2× na semana").

## 8. Evolução (só com dados)
| Gatilho | Evolução |
|---|---|
| > 5 mil usuários ativos/mês com ≥ 3 interações | Filtragem colaborativa item-item (co-favoritos) para "Semelhantes" e "Para você" |
| Buscas em linguagem natural frequentes sem resultado | Busca semântica com embeddings (pgvector) + reranking |
| Volume de abuso que a regra não detecta | Modelo de risco de conta/avaliação |
| Teste A/B estatisticamente possível | Learning-to-rank sobre os sinais atuais |

Pré-requisito comum: eventos limpos e históricos desde o MVP (por isso RF-EVT-01 é MVP).
