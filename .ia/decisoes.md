# Decisões do projeto

Estados: aprovada · proposta · em-investigacao · adiada · rejeitada (descartada) · substituida (também ideia/sugestao, legado). Só o usuário aprova.
Formato: `## D-NNN · título`, linhas `- Estado:`, `- Data:`, `- Origem:` e 1–3 linhas de texto. Mais recente embaixo.

## D-001 · Pacotes de skills do projeto
- Estado: aprovada
- Data: 2026-12-14
- Origem: usuario
desenvolvimento-software, engenharia-ia e gestao-conhecimento (.ia/pacotes.json).

## D-002 · Estrategia de reaproveitamento de codigo: C
- Estado: aprovada
- Data: 2026-12-14
- Origem: ia
Arquitetura propria; repositorios de terceiros utilizados inicialmente apenas como referencia (aprovado pelo usuario em 2026-12-14). Nota tecnica: codigo do Open Launch nao pode ser incorporado (licenca exige selo). Ver docs/pesquisa/repositorios.md.

## D-003 · Escopo do MVP: nucleo, complementos e evolucao
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Nucleo (beta fechado): cadastro/autenticacao, perfis, publicacao oficial/comunitaria/editorial por links externos, importacao basica assistida do GitHub, paginas de projetos, moderacao, administracao, i18n en/pt-BR/es, fundacao de SEO, busca com filtros basicos, favoritos, denuncia/correcao/remocao, seguranca e observabilidade essenciais. Complementos (antes da abertura publica): reivindicacao (obrigatoria antes de abrir), votos, temperatura progressiva, avaliacoes, comentarios, alternativas, vitrines progressivas, comparador inicial, refinamento da busca, controles comunitarios. Evolucao: incubadora, feed, seguidores, colecoes, alertas, sincronizacao, monetizacao, hospedagem, personalizacao, desafios. Enxuto em funcionalidades, profissional em qualidade.

## D-004 · Stack: Django monolito modular
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Python, Django, monolito modular, PostgreSQL, renderizacao no servidor, htmx, Alpine.js, Tailwind CSS; processamento assincrono e processo worker quando justificado; React em componentes isolados so com necessidade comprovada (Vite como opcao); separar dominio, regras, apresentacao, integracoes e infraestrutura; permitir APIs e apps moveis futuros.

## D-005 · Hospedagem por estagio
- Estado: em-investigacao
- Data: 2026-12-15
- Origem: ia
Em investigacao ate antes da implementacao (salvo necessidade arquitetural comprovada); desenvolvimento e prototipagem locais; investigar infraestrutura inicial confiavel com objetivo de economia de R$ 50-100/mes (nao e teto; sem sacrificar seguranca, integridade, continuidade ou confiabilidade); nada contratado. Comparacao: docs/08-operacao.md secao 9.

## D-006 · Modelo e provedor de pagamentos
- Estado: adiada
- Data: 2026-12-15
- Origem: ia
Intermediacao de vendas de terceiros adiada ate ser juridica e operacionalmente viavel (D-011 etapa 6). Nenhum fornecedor, taxa ou percentual aprovado. Pesquisa: docs/pesquisa/pagamentos-e-fiscal.md.

## D-007 · Rankings por regras auditaveis
- Estado: proposta
- Data: 2026-12-15
- Origem: ia
Formulas de ranking pendentes de aprovacao; apresentar formulas, componentes, pesos, justificativas e exemplos numericos e discutir cada indicador individualmente com o dono antes de aprovar. Beta usa regras simples (D-036).

## D-008 · Idioma: pt-BR primeiro, pronto para ingles
- Estado: substituida
- Data: 2026-12-14
- Origem: ia
Interface e conteudo em pt-BR no lancamento; i18n desde a fundacao; ingles completo na V3. [2026-12-14] Substituida por D-014 (ingles principal; pt-BR e es no lancamento).

## D-009 · Referencias externas isoladas
- Estado: aprovada
- Data: 2026-12-14
- Origem: usuario
Repositorios de terceiros em Triagem/, somente leitura, fora do git (.gitignore); nao executar scripts deles.

## D-010 · Nome VibeGalaxy provisorio
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
VibeGalaxy e o nome provisorio e o favorito atual (aprovado); investigacao de alternativas pode continuar (docs/pesquisa/nomes.md) sem substituir o nome ou renomear arquivos.

## D-011 · Sequencia comercial
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
1 divulgacao gratuita e validacao do catalogo; 2 servicos aos criadores; 3 destaques pagos com audiencia suficiente; 4 publicidade identificada; 5 afiliados com validacao individual; 6 intermediacao e comissoes quando viaveis; 7 hospedagem e distribuicao proprias; 8 assinaturas por ultimo. Receita internacional inicial via servicos, publicidade e destaques. Sem fornecedores ou percentuais aprovados. Nao monetizar paginas comunitarias nao reivindicadas sem analise e autorizacao.

## D-012 · Ciclo de lancamentos
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Publicacao continua (qualquer dia, respeitando a moderacao) com retrospectiva semanal.

## D-013 · Direcoes aprovadas do produto
- Estado: aprovada
- Data: 2026-12-14
- Origem: usuario
Aplicacao web responsiva; arquitetura modular; desenvolvimento incremental; MVP com produtos por links externos e publicacao moderada; pagamentos intermediados e hospedagem de arquivos de terceiros somente depois.

## D-014 · Mercado internacional e idiomas
- Estado: aprovada
- Data: 2026-12-14
- Origem: usuario
Internacional desde o lancamento; ingles principal; pt-BR e espanhol no lancamento; arquitetura preparada para novos idiomas; i18n desde a fundacao.

## D-015 · Diretrizes de orcamento
- Estado: aprovada
- Data: 2026-12-14
- Origem: usuario
Priorizar desenvolvimento e validacao gratuitos; baixo custo quando justificado; sem teto mensal definido; nao sacrificar confiabilidade, seguranca ou integridade; evitar servicos que arrisquem produtos de terceiros por inatividade/suspensao/limites; nenhum custo sem aprovacao.

## D-016 · Formalizacao empresarial
- Estado: aprovada
- Data: 2026-12-14
- Origem: usuario
Sem CNPJ hoje; iniciar como pessoa fisica onde permitido; abrir empresa quando necessario; planejamento, prototipo e desenvolvimento local nao dependem de CNPJ.

## D-017 · Foco de produtos
- Estado: aprovada
- Data: 2026-12-14
- Origem: usuario
Foco em software e solucoes digitais; arquitetura expansivel a outros produtos digitais (arquivos, custos, seguranca, direitos autorais, suporte); e-books e imagens nao descartados, sem prioridade inicial.

## D-018 · Modalidades de monetizacao
- Estado: aprovada
- Data: 2026-12-14
- Origem: usuario
Explorar comissoes, destaques pagos, publicidade, servicos adicionais e assinaturas; assinaturas por ultimo; sequencia das demais a ser avaliada; nem todas no lancamento.

## D-019 · Gestao por blocos de entrega
- Estado: aprovada
- Data: 2026-12-14
- Origem: usuario
Sem prazos artificiais nem horas semanais; blocos com definicao de pronto, criterios de aceite, dependencias e verificacoes objetivas; avanco depende de conclusao e validacao.

## D-020 · Design e funcionalidades em conjunto
- Estado: aprovada
- Data: 2026-12-14
- Origem: usuario
Identidade visual, telas, escopo funcional e vitrines sao decididos com o usuario; a IA prepara opcoes e recomendacoes. Validacao visual antes de aprovar implementacao.

## D-021 · Posicionamento definitivo
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Plataforma internacional de descoberta, divulgacao e comercializacao de projetos digitais independentes, impulsionada pela comunidade; experiencia principal loja + comunidade de recomendacoes; publicos: consumidores, criadores, entusiastas; IA e caracteristica identificavel, nao requisito. Ver docs/01-produto.md secao 1-2.

## D-022 · Principio construir, integrar ou contratar
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Principio permanente: antes de construir, avaliar ferramentas existentes, integracao, custos, licencas, seguranca, disponibilidade, privacidade, dependencia, portabilidade e continuidade; desenvolvimento proprio concentrado nos diferenciais; distribuicao preferencialmente por infraestrutura externa, transparente quanto a origem. Ver docs/04-arquitetura.md secao 1.1.

## D-023 · Elegibilidade ampla
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Projetos independentes com finalidade justificavel, descricao adequada e valor identificavel, respeitando requisitos legais, tecnicos e de seguranca; elegibilidade nao implica armazenamento, distribuicao ou comercializacao; foco de comunicacao, home, marketing e SEO em software e ferramentas; dados com origem e condicoes identificaveis; proibidos datasets com dados pessoais. [2026-12-15] Clausula de foco em software substituida por D-041 (catalogo unificado de formatos); destaque relativo de cada formato na home a decidir em E-F2.2.

## D-024 · Classificacao de criadores
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Classificacoes Solo Developer, Indie Team, Startup, Open Source Community, Established Company (autodeclarada em reivindicadas, com moderacao e contestacao; pendente em comunitarias). [2026-12-15] Exibir todos os produtos por padrao, priorizando independentes nas areas de descoberta; filtros para independentes, empresas estabelecidas e demais classificacoes; nas buscas direcionadas a relevancia prevalece sobre a classificacao do criador.

## D-025 · Estagios de projetos
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Ideia, Em desenvolvimento, Experimental, Lancado, Em manutencao, Arquivado; limitacoes visiveis; arquivado permanece como referencia; nada marcado abandonado so por falta de atualizacao; loja prioriza utilizaveis; ideias sem produto irao para a Incubadora (futuro).

## D-026 · Modalidades de publicacao e reivindicacao
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Oficial, comunitaria e editorial; registrar origem, autor da publicacao, criador, administrador, situacao de reivindicacao, fonte oficial e modalidade de distribuicao; reivindicacao com comprovacao, contestacao, correcao, remocao, duplicidades, unificacao, historico e convite; avaliacoes e discussoes legitimas preservadas; contato e remocao desde o inicio.

## D-027 · Importacao assistida do GitHub e curadoria
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Importacao assistida no nucleo (URL, rascunho, revisao humana); descricao original ou autorizada; licenca nao autoriza todos os materiais; cache, limites de API e indisponibilidade tratados; nenhuma consulta externa por visualizacao; sincronizacao automatica depois; agente de curadoria futuro nao publica sozinho; sem importacao em massa.

## D-028 · Distribuicao por fontes externas
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Paginas comunitarias/editoriais nao reivindicadas apontam para pagina oficial ou de releases, sem links diretos para executaveis; pagos so para loja oficial/autorizada; reivindicadas poderao ter download direto futuramente com origem, versao, tamanho, data, checksum e assinatura; reivindicacao nao garante seguranca; hospedagem e espelhamento fora do MVP.

## D-029 · Armazenamento proprio na V2
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Opcional, planejado para V2; separar pagina, armazenamento, distribuicao e obrigacoes com compradores; precificacao cobre custos e margem; politica de inatividade com notificacao, exportacao, renovacao e migracao; arquivos com obrigacao comercial preservados; pagamento amplia limites sem dispensar regras. Valores e prazos nao aprovados.

## D-030 · Comunidade e indicadores
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Comentarios no MVP publico inclusive em paginas nao reivindicadas; indicadores separados: temperatura, avaliacao, popularidade, discussao, reputacao; votos, avaliacoes, respostas com profundidade limitada, respostas oficiais, limites, restricoes para contas novas, moderacao multilingue, contestacao, protecao contra manipulacao e denuncias coordenadas; criador nao exclui avaliacoes legitimas; sem mensagens privadas, chat ou foruns.

## D-031 · Vitrines com ativacao progressiva e busca
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Vitrines competitivas planejadas e ativadas por criterios minimos de dados, diversidade, qualidade e volume (planejamento, implementacao e ativacao distintos); filtros combinaveis com atributos universais iniciais (categoria, plataforma, modelo e faixa de preco, codigo aberto, offline, uso de IA, idiomas, cadastro, ultima atualizacao, licenca, estagio, classificacao do criador) com desconhecido/nao aplicavel; comparacao lado a lado; produtos de referencia para alternativas.

## D-032 · Direcao visual prioritaria
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Imersao da Netflix com minimalismo da Apple: tema escuro padrao e claro disponivel, identidade espacial moderada, home hibrida com destaque cinematografico e vitrines parcialmente visiveis, poucos elementos, uma acao principal por area. Direcoes anteriores preservadas como alternativas. Validacao por prototipo antes de implementar. [2026-12-15] Netflix + Apple e o unico norte estetico; demais referencias so para componentes pontuais (ex.: pilula de temperatura do Pelando, filtros na URL do BoaDica), sem misturar linguagens visuais na mesma tela.

## D-033 · Publico amplo e home equilibrada
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Plataforma aberta a qualquer pessoa (problemas cotidianos, entusiastas, devs amadores e profissionais, criadores, estudantes, empreendedores, profissionais, empresas, aprendizes); loja + comunidade; home equilibra pesquisa direcionada e descoberta espontanea; experiencia cinematografica, curadoria e comunidade preservadas; linguagem acessivel ao publico geral com informacoes tecnicas disponiveis aos avancados. [2026-12-15] No beta fechado a interface prioriza os publicos-ancora de D-042.

## D-034 · Taxonomia por necessidade e atributos de uso
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Taxonomia complementar por problema resolvido (ex.: organizar financas, escrever um livro, editar fotos, automatizar tarefas, aprender programacao, criar um negocio) coexistindo com categorias tecnicas; atributos: funciona no navegador, necessita instalacao, loja oficial, offline, exige cadastro, exige conhecimento tecnico, disponivel em moveis; indicador de dificuldade so com criterios confiaveis (em avaliacao).

## D-035 · IA como canal de distribuicao (planejamento futuro)
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Planejar sem ampliar o nucleo: catalogo estruturado interpretavel por assistentes de IA, dados estruturados verificaveis, comparacoes atualizadas, assistente interno de descoberta, pesquisa em linguagem natural, API publica com controle de uso, integracao futura via MCP; considerar custos, seguranca, privacidade, licenciamento, recursos e abuso; sem presumir indexacao ou recomendacao.

## D-036 · Vitrines do beta fechado
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Lancamentos, Escolhas da equipe, Descobertas da semana, Mais na categoria, Produtos semelhantes; regras simples; evitar vitrines vazias, artificiais ou repetitivas.

## D-037 · Login no nucleo
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Google, GitHub e e-mail com link magico no nucleo; passkeys depois; Apple avaliada na evolucao.

## D-038 · Indicadores de sucesso por intencao
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Consumidores: sucesso na descoberta, tempo ate produto relevante, pesquisas sem resultado, acessos a fontes oficiais, retorno em nova necessidade. Entusiastas: retencao semanal, descobertas, favoritos, compartilhamentos, participacao. Criadores: produtos publicados, visibilidade, acessos qualificados, reivindicacoes, engajamento, conversoes verificaveis. Frequencia diaria nao e indicador unico.

## D-039 · Laboratorio visual (futuro)
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Laboratorio visual interativo para experimentar e aprovar individualmente paletas, tipografias, fundos, ambientacoes, espacamentos, cards, botoes, controles, navegacao, vitrines, carrosseis, indicadores comunitarios, animacoes, microinteracoes, estados, temas e responsividade, construindo biblioteca visual reutilizavel. Nao implementar nesta rodada.

## D-040 · Fase 2 uma entrega por vez
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Fase 2 iniciada apenas pelo E-F2.1; uma entrega por vez com participacao e aprovacao explicita do dono entre os blocos; nao avancar para E-F2.2 sem aprovacao.

## D-041 · Catalogo unificado de formatos e perfil-portfolio
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Projetos digitais independentes nao se limitam a software: o catalogo comporta, em estrutura unica, softwares/apps, planilhas e arquivos uteis, jogos independentes e livros/guias digitais. O perfil do criador funciona como portfolio multidisciplinar ("estudio de uma pessoa so"), reunindo todas as criacoes mesmo quando hospedadas ou vendidas em links externos (GitHub, Amazon, itch.io etc.).

## D-042 · Publicos-ancora do beta fechado
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Plataforma aberta a todos no longo prazo (D-033), mas o beta fechado e as decisoes de interface priorizam: (a) criadores independentes que precisam divulgar fora de ambientes estritamente tecnicos; (b) pessoas comuns e profissionais praticos buscando solucoes prontas para dores cotidianas. Home e fluxos do beta nao sao otimizados para empresas e equipes.

## D-043 · Ponte para micro-projetos sob encomenda (evolucao)
- Estado: aprovada
- Data: 2026-12-15
- Origem: usuario
Registrada para evolucao futura, fora do nucleo: a partir de itens prontos no perfil, permitir pedidos de micro-projetos ou adaptacoes sob encomenda ao criador. Sem desenho, escopo ou monetizacao definidos.

## D-044 · E-F2.2 iniciado como esboco, estrutura antes do visual
- Estado: aprovada
- Data: 2026-12-16
- Origem: usuario
E-F2.2 (arquitetura da informacao) aprovado como template inicial/esboco. Ordem de trabalho: primeiro a "planta" (quais abas/assuntos, blocos, areas e disposicao), avaliada em versoes de blocos sem imagens; so depois o visual. A configuracao A do dono (`design/referencias/E-F2.1-config-A-dono.json`) e o "Minimalismo Apple" (sem copiar) ficam como direcao visual provisoria. Desejo do dono: home compacta, com pouca rolagem, assuntos separados em abas com layouts razoavelmente diferentes.

## D-045 · Estrutura inicial: Explorar como entrada, area pessoal no perfil, recomendacoes so de itens no beta
- Estado: aprovada
- Data: 2026-12-16
- Origem: usuario
No esboco do E-F2.2: (a) a primeira aba ao abrir o site e Explorar (catalogo de itens; tipo/formato como filtro, inclusive "funciona no navegador" no lugar de "SaaS"); (b) "Para voce" nao e aba: atividade, favoritos e sugestoes pessoais ficam na area do perfil do usuario; (c) no beta, recomendacoes da comunidade sao apenas de itens ("usem isso"); recomendar pessoas para contratar fica para a evolucao junto com D-043. Em aberto: Comunidade como aba ou filtro; Criadores como secao de perfis ou acesso via itens (dono quer mais referencias antes).

## D-046 · Planta C para o esboco do E-F2.2
- Estado: aprovada
- Data: 2026-12-16
- Origem: usuario
Navegacao principal do esboco: **Explorar · Colecoes · Criadores**, com busca sempre visivel e area pessoal no perfil (D-045). Colecoes reune listas tematicas da equipe e da comunidade, com bloco de recomendacoes da comunidade "em alta" (pode evoluir para feed quando houver volume). Criadores como secao propria (diretorio por "o que a pessoa faz" com portfolio em mosaico; possivel diferencial [H]), sujeita a confirmacao do dono ao ver os blocos. Base: levantamento em `docs/pesquisa/benchmarking.md` ("Navegacao e secoes").

## D-047 · Disposicoes escolhidas no esboco em blocos (E-F2.2)
- Estado: aprovada
- Data: 2026-12-16
- Origem: usuario
Esboco `design/referencias/E-F2.2-plantas-blocos.html`: Explorar = "Catalogo direto" (filtros + grade, destaque como card largo); Colecoes = "Revista" (colecao em destaque + "em alta na comunidade" ao lado + grade), com variacoes em avaliacao; Criadores = "Destaque + grade", aba propria confirmada; Perfil = "Painel" (blocos numa pagina). Proxima rodada: pagina do item e Publicar como extensao ("puxadinho") do Perfil.

## D-048 · Colecoes: "Revista + modos de ver"
- Estado: aprovada
- Data: 2026-12-17
- Origem: usuario
Aba Colecoes: cabecalho da Revista (colecao em destaque da equipe + "em alta na comunidade" ao lado) e, abaixo, seletor de visualizacao escolhido pelo usuario: Galeria, Lista, Feed e Compacto. Fecha as quatro abas do esboco do E-F2.2 (D-047). Biblioteca lista+detalhe fica como possivel modo adicional, sem decisao.

## D-049 · Pagina do item "Loja de apps" e Publicar "Rascunho primeiro"
- Estado: aprovada
- Data: 2026-12-17
- Origem: usuario
Esboco do E-F2.2: pagina do item = "Loja de apps" (topo horizontal com capa, nome e acao com destino explicito; galeria em fileira; secoes em uma coluna: o que e, ficha de confianca, recomendado pela comunidade, detalhes do formato, do mesmo criador, semelhantes; acao fixa embaixo no celular). Publicar = "Rascunho primeiro", acessado pelo Perfil (colar o link → rascunho criado → lista do que falta → enviar para revisao).

## D-050 · Wireframes E-F2.3: perfil publico do criador, reivindicar e moderacao
- Estado: aprovada
- Data: 2026-12-17
- Origem: usuario
Perfil publico do criador = "Vitrine + abas" (obra em destaque escolhida pelo criador; abas Criacoes · Colecoes · Recomendacoes; filtro por formato). Reivindicar = "Etapas com status" (prova → verificacao → pagina transferida, com linha do tempo e contestacao). Fila de moderacao = "Caixa de entrada" (lista por prioridade/idade + caso aberto com checagens automaticas e acoes com motivo). Busca: em aberto (dono perguntou a diferenca para Explorar).

## D-051 · Busca e Explorar numa tela so
- Estado: aprovada
- Data: 2026-12-17
- Origem: usuario
Nao ha tela de Busca separada. Sem termo digitado, a tela e o Explorar (catalogo direto). Ao digitar, a mesma tela vira resultados: abas Itens · Colecoes · Pessoas, ordenacao por relevancia, filtros mantidos e, para frases em linguagem comum, bloco "Resposta guiada" no topo com 3 escolhas explicadas. A busca do cabecalho (e "Buscar" na barra do celular) leva a esse estado.

## D-052 · Colecao aberta "Playlist"
- Estado: aprovada
- Data: 2026-12-17
- Origem: usuario
Pagina de uma colecao: capa em mosaico + dados (autor ou equipe, numero de itens, seguidores, atualizacao) + Seguir / Compartilhar / Sugerir um item (este so em colecoes da comunidade); lista numerada dos itens com a nota "por que esta aqui", formato e destino; filtro por formato; "Outras colecoes de @pessoa" ao final. Fecha as telas do E-F2.3 previstas para o beta (Alternativas fica para os complementos).

## D-053 · Direcao visual: neutros + uma cor primaria por aba, acabamento Renderizado sutil
- Estado: aprovada
- Data: 2026-12-18
- Origem: usuario
Base da configuracao A (cinzas/neutros, Inter, raio 16, cards com contorno) com: (a) **uma cor por aba**, usando as cores primarias vibrantes: Explorar azul (#0A5CFF), Colecoes vermelho (#FF1E3C), Criadores verde (#00D26A), Perfil amarelo (#FFD000); abas alem dessas recebem uma variacao artistica escolhida pela IA (a validar visualmente com o dono); (b) acabamento **Renderizado** (volume, reflexo no topo, halo na cor) com **intensidade 20%**; (c) presenca da cor nas superficies: **Media no tema claro, Sutil no tema escuro**. Contraste AA preservado por ajuste automatico (texto escuro em botoes verde/amarelo; amarelo escurecido quando usado como texto no claro). Referencia: `design/referencias/E-F2.4-visual-v3.html`, `design/referencias/E-F2.4-config-dono.json`.

## D-054 · Amarelo vivo no Perfil (tema claro)
- Estado: aprovada
- Data: 2026-12-18
- Origem: usuario
O preenchimento dos botoes e selecoes usa sempre a cor exata da aba no tema claro (amarelo #FFD000 vivo no Perfil, com texto escuro), com contorno fino em `primary-strong` (#A88900) para garantir o limite visivel. Ajuste do preenchimento so no tema escuro, para cores quase invisiveis. Tokens 0.1.1.

## D-055 · Design system aprovado (E-F2.5)
- Estado: aprovada
- Data: 2026-12-18
- Origem: usuario
Dono revisou o guia e aprovou o design system: `design/tokens/tokens.json` 0.1.1, `design/componentes/catalogo.md` (COMP-01...32) e `design/referencias/E-F2.5-design-system.html`. Revisao visual feita pelo dono.

## D-056 · Caminho curto até a implementação (portao enxuto)
- Estado: aprovada
- Data: 2026-12-18
- Origem: usuario
Altera o caminho do E-F2.8. (a) A V3 (`design/referencias/E-F2.4-visual-v3.html`) e o guia do E-F2.5 valem como protótipo do E-F2.6 para as telas do beta; as versões en/es do protótipo ficam dispensadas (o i18n é verificado na F3.2, com pseudolocalização). (b) O teste com 5 pessoas (E-F2.7) passa para o beta fechado, com pessoas reais usando o produto. (c) O E-F2.8 vira **portão enxuto**: depois do E-F1.4 aprovado, uma checagem documental de que telas, dados, segurança e custos não se contradizem, seguida da autorização do dono. (d) A ordem é E-F1.4 (esquema de dados) → portão enxuto → F3.1. (e) Instalar dependências na F3.1 continua exigindo um ok explícito no momento. O dono quer usar a própria conta e um projeto já lançado como caso real de teste.

## D-057 · Um perfil publico por conta
- Estado: aprovada
- Data: 2026-12-18
- Origem: usuario
Toda conta tem um perfil publico do mesmo tipo do perfil de criador; nao se diferencia quem tem ou nao criacoes. A diferenca de acessos e acoes e entre anonimo e logado (e os niveis de conta). Sem conteudo publico, o perfil fica fora dos buscadores. Ajusta RF-ID-02.

## D-058 · Beta so com recomendacoes
- Estado: aprovada
- Data: 2026-12-18
- Origem: usuario
No beta, o sinal de comunidade e a recomendacao ("eu recomendo" + motivo curto). Avaliacao com nota 1-5 continua nos complementos (RF-COM-03).

## D-059 · Quem cria colecoes
- Estado: aprovada
- Data: 2026-12-18
- Origem: usuario
Colecoes sao criadas por administradores e por contas pagas. Como plano pago so existe a partir da V1, no beta apenas administradores/curadores criam colecoes; qualquer conta logada pode segui-las. Implementado como permissao, sem tabela de plano agora.

## D-060 · "Em alta na comunidade" com recomendacoes no beta
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Consequencia da D-059: sem colecoes da comunidade no beta, o bloco "em alta na comunidade" da Revista (D-046/D-048) mostra as recomendacoes em alta (vitrine `trending_recommendations`).

## D-061 · Reivindicacao decidida por administradores
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Quando alguem reivindica um item cujo perfil "nao reivindicado" ja existe, os administradores sao notificados e decidem caso a caso entre so transferir a administracao ou unir os perfis. Nada e unido automaticamente.

## D-062 · Exclusao de conta preserva as criacoes como paginas comunitarias
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Ao excluir a conta, as criacoes da pessoa viram paginas comunitarias sem dono e sem o nome dela; o perfil e anonimizado. Detalhe em `docs/04a-esquema-logico.md` §6.

## D-063 · Sem dados ficticios no beta
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Criadores e itens de exemplo existem so no ambiente de desenvolvimento e nos testes. O beta comeca com itens reais (como o OmniMarket do dono).

## D-064 · Pagina comunitaria so se liga a pessoa real com aceite dela
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Item publicado pela comunidade fica ligado a um perfil "nao reivindicado"; liga-se ao perfil de uma pessoa real so com o aceite dela.

Complemento da D-057 (mesma data): nas listas de Criadores e Pessoas, perfis com conteudo publico aparecem primeiro; so quando houver menos de 20 resultados com conteudo, a lista e completada com perfis sem conteudo.

## D-065 · Esquema logico aprovado (E-F1.4)
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Dono aprovou `docs/04a-esquema-logico.md` rev. 2 (revisao independente incorporada, D-057 a D-064). Autorizado o portao enxuto (D-056).

## D-066 · Beta fechado: site visivel, cadastro por convite
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
No beta fechado, qualquer pessoa pode navegar e ver o catalogo (sem indexacao: `noindex`); criar conta exige convite. Consequencia: as paginas comunitarias ficam visiveis a quem tiver o link, entao termos e privacidade minimos e o canal de correcao/remocao precisam estar no ar antes do beta (E-F4.7).

## D-067 · Portao de implementacao autorizado; F3.1 com ambiente virtual
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Dono autorizou a implementacao (E-F2.8, portao enxuto). F3.1: repositorio Git **local**, ambiente virtual `.venv` na pasta do projeto, Django 6.1 (subir para 6.2 LTS quando sair), Ruff, mypy + django-stubs, pytest + pytest-django, import-linter, pip-tools. Docker (F3.2), allauth (F3.3) e fila (F3.5) pedem aprovacao propria. Nada vai para repositorio remoto sem pedido.

## D-068 · Regra de bancos de dados esclarecida
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
A regra "nunca acessar banco de dados" vale para bancos de producao: consultar (leitura) pode; comandos que alteram ou comprometem o banco (DROP, UPDATE, DELETE, ALTER etc.) nao. Bancos locais exclusivos do VibeGalaxy podem ser criados, migrados e apagados pela IA. Texto completo na regra 1 do AGENTS.md. Bancos de outros projetos no PostgreSQL local do dono seguem como producao (so leitura), por cautela.

## D-069 · Babel para compilar traduções
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Catálogos de tradução (.po → .mo) compilados com Babel 2.19 dentro do `.venv` (`scripts/i18n.py extract|check|compile`), sem instalar GNU gettext no Windows. Alternativa descartada: gettext via winget.

## D-070 · Login do beta com allauth: e-mail + senha ou código por e-mail
- Estado: aprovada (código no lugar do link: a confirmar com o dono)
- Data: 2026-12-19
- Origem: usuario
django-allauth 65.23 aprovado e instalado (sem dependências extras). Formas de entrar no beta: senha e "link mágico" — no allauth é um **código de uso único enviado por e-mail** (10 min), com verificação de e-mail obrigatória, também por código. Google/GitHub ficam para depois. A verificação em duas etapas (obrigatória para equipe) usa `allauth.mfa`, que exige o pacote `fido2`: **pendente de aprovação**; até lá, desligada só no ambiente local e produção não inicia sem ela.

## D-071 · Super administrador acima das exceções
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Administradores podem editar e apagar tudo, com duas exceções: a auditoria é só de inserção e contas com papel não se autoexcluem. O **super administrador** (`is_superuser`; o dono e no máximo mais 1 conta) pode editar e apagar entradas da auditoria e excluir a própria conta. Toda alteração na auditoria gera uma entrada nova dizendo o que mudou (`audit.entries_deleted`, `audit.entry_changed`); o último super administrador ativo não pode se autoexcluir.

## D-072 · Verificação em duas etapas fora do beta
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
MFA (aplicativo autenticador) para contas com papel sai do beta e volta **antes da abertura pública**. Código pronto; liga quando o pacote `fido2` for aprovado. Risco aceito: no beta, conta de administrador protegida só por senha ou código por e-mail.

## D-073 · Entrar sem senha por código (confirmação da D-070)
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Dono pediu o padrão dos grandes sites, sem cara de golpe: mantido o **código de uso único por e-mail** (como Google, Microsoft, Amazon), com e-mail claro: assunto "Seu código para entrar no VibeGalaxy", validade de 10 minutos e aviso de que o VibeGalaxy nunca pede o código por telefone, chat ou outro e-mail. Recuperação de senha por e-mail ("Esqueceu sua senha?") já incluída.

## D-074 · Área de administração no site + ações rápidas no conteúdo
- Estado: aprovada (direção); telas a desenhar em conjunto
- Data: 2026-12-19
- Origem: usuario
Aba "Administração" visível só para contas com papel, construída aos poucos: começa com convites, contas e papéis; fila de moderação, coleções e reivindicações entram com cada funcionalidade. Além da aba, **ações rápidas no próprio site** para quem tem papel (ex.: remover um conteúdo com o aviso "isso viola as nossas regras de conduta"), para reduzir o trabalho na aba. O admin do Django fica como ferramenta de reserva. Antes de programar: telas em blocos para aprovação (AGENTS.md regra 6).

## D-075 · Telas da área de administração (E-F3.6)
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Dono aprovou todas as recomendações de `design/referencias/E-F3.6-administracao-blocos.html`: aba "Administração" no cabeçalho com contador (só para papéis); visão geral com menu lateral (seções futuras tracejadas); convites em lista + formulário ao lado; contas em caixa de entrada (como a moderação, D-050); tela própria de equipe e papéis; ações rápidas por botão "⋯ Administrar" na página do conteúdo e "⋯" nos cards; conteúdo removido mostra página de aviso com link para as regras de conduta (quem publicou vê como contestar); motivos de remoção: spam, golpe/link perigoso, ofensivo/ilegal, direitos autorais, outro motivo das regras.

## D-076 · Ferramentas do front-end (E-F3.4)
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Dono aceitou as recomendações: **Tailwind CSS v4 pelo programa avulso** (MIT, sem Node.js; 4.3.5 com hash por sistema), **fonte Inter guardada no próprio site** (OFL; sem Google Fonts), **ícones Lucide copiados para um sprite SVG** (ISC; 1.87.0), **verificação de acessibilidade com axe-core + Playwright** (navegador de teste ~150 MB em `.tools/browsers`, fora do Git; Playwright 1.65.3 e axe 4.14.1). Versões com pelo menos 2 semanas de publicação. Hospedagem (D-005) não interfere nessas escolhas. Ferramentas baixadas por `scripts/tools.py fetch` com conferência de hash; CSS e ícones gerados ficam versionados, e o `check.py` falha se estiverem desatualizados.

## D-077 · Tema padrão, cor da Administração e parte 2 do design system
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Dono aceitou as recomendações: (1) **tema segue o aparelho** da pessoa (claro como reserva), com o botão de alternar; resolve a diferença entre D-032 (escuro) e a configuração A (clara); (2) a área de **Administração usa o azul do Explorar** (sem cor própria); (3) seguir para a **parte 2 do E-F3.4** (componentes de domínio COMP-22 a COMP-32).

## D-078 · Serviços de base sem nada pago (E-F3.5)
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
(1) **Procrastinate 3.12.0** aprovado (MIT; fila no próprio PostgreSQL, sem Redis); dependências transitivas fixadas em versões com ≥ 2 semanas (`croniter<8`, `psycopg-pool<3.3.4`). (2) **Nada pago por enquanto**: e-mail pronto no código (caixa de saída + fila + modelos nos 3 idiomas), mas sem provedor nem conta; localmente aparece no terminal. Provedor escolhido depois, junto com a hospedagem (D-005). (3) **Arquivos em disco local** (`.media/`, fora do Git); `django-storages` entra com o provedor de nuvem. Detalhe técnico: e-mails de segurança do login (código, verificação, senha) continuam enviados na hora pelo allauth, fora da fila, para o código secreto nunca ficar gravado no banco.

## D-079 · Telas e escopo da E-F4.1 (criadores e classificação)
- Estado: aprovada
- Data: 2026-12-19
- Origem: usuario
Dono escolheu em `design/referencias/E-F4.1-criadores-blocos.html`: (1) **boas-vindas em uma página com prévia**, logo após o cadastro, com **"Fazer depois"** para quem quer navegar ou publicar logo; quem pula vê o lembrete "Complete seu perfil" em "Seu perfil" (sem bloquear); (2) **editar perfil = formulário + prévia ao lado**; (3) **classificação em cartões com o critério escrito**; (4) **perfil sem obras compacto** (só cabeçalho e "Ainda sem criações publicadas"; abas e destaque aparecem com a primeira obra; o dono vê convite para publicar); (5) endereço **`/@nome`**; (6) equipes, membros e verificação de domínio: **modelos agora, telas com a E-F4.2**; (7) classificação autodeclarada vale na hora; administração corrige (registrado) e a pessoa contesta pelo recurso da moderação; fila de moderação na E-F4.4.
**Login com Google (altera a regra do esquema "nome e foto não são copiados"):** dados do Google são **sugeridos e a pessoa confirma** (nome pré-preenchido na boas-vindas; botão "Usar minha foto do Google", foto copiada para o nosso armazenamento). O login com Google fica para **uma entrega separada**; exige cadastro gratuito no Google Cloud feito pelo dono.

## D-080 · Foto do perfil, definição de "Independente" e próximo bloco
- Estado: aprovada
- Data: 2026-12-21
- Origem: usuario
(1) **Pillow** aprovado (MIT-CMU; 13.0.0, travado com hash) para reduzir a foto do perfil e apagar a localização gravada nela. (2) **"Independente"** = criador solo, equipe indie, comunidade de código aberto e "ainda sem classificação"; startups e empresas estabelecidas ficam fora do filtro e da prioridade, mas continuam aparecendo. (3) Próximo bloco: **E-F4.2** (publicação de criações), começando pelos esboços em blocos.

## D-081 · Telas e escopo da E-F4.2 (publicar criações)
- Estado: aprovada
- Data: 2026-12-21
- Origem: usuario
Dono aprovou todas as recomendações de `design/referencias/E-F4.2-publicar-blocos.html`: (1) começar com link + uma pergunta; (2) prova com um jeito sugerido e os outros abaixo; (3) lista com situação e detalhe; (4) corrigir ou remover em página própria, sem exigir conta; (5) página da equipe em "Seu perfil"; (6) site verificado junto dos links; (7) versão simples da fila de moderação entra na E-F4.2 (ver, aprovar, recusar com motivo); (8) entrega em três partes, com aprovação entre elas: publicar, provar, aprovar e página da criação; corrigir ou remover; equipes e site verificado.
Dono pediu textos que animem quem cria por hobby a ver a chance de ganhar dinheiro. Aprovados: os textos do esboço (frase principal "Projeto de fim de semana também pode virar renda.") e a pergunta opcional "Quer ganhar dinheiro com isso?" já na primeira parte. Limite: a venda pelo VibeGalaxy segue adiada (D-006, D-011), então o texto não a promete como disponível.

## D-082 · Categorias das criações
- Estado: aprovada
- Data: 2026-12-21
- Origem: usuario
Dono aprovou todas as recomendações de `design/referencias/E-F4.2-categorias.md`: (1) **uma lista só** por enquanto, em linguagem de quem usa ("Ajuda a fazer o quê?"), até 3 por criação, a primeira é a principal; jogos respondem o gênero; a categoria técnica da D-034 fica para depois; (2) etiquetas livres só quando houver volume; (3) resposta obrigatória para enviar, com "Outro" e poucas palavras; (4) os 12 nomes e os gêneros como propostos. A equipe muda a lista na administração, nos 3 idiomas. Um item vira filtro em Explorar só com 4 criações ou mais.

## D-083 · Regras das equipes
- Estado: aprovada
- Data: 2026-12-21
- Origem: usuario
Dono escolheu: (1) começar a 3ª parte da E-F4.2 (equipes e site verificado, telas da D-081 itens 5 e 6); (2) **dono e administradores** da equipe convidam pessoas e editam o perfil; membros só aparecem na página; (3) **cada pessoa cria uma equipe só** (participar de equipes de outros não conta).
Endereço dos projetos do dono no GitHub: `https://github.com/CesarSun` (o painel sugere `CesarSun/VibeGalaxy`, sempre com confirmação).

## D-084 · Equipes confirmadas e próximo bloco
- Estado: aprovada
- Data: 2026-12-21
- Origem: usuario
Dono aceitou as recomendações: (1) só o dono da equipe escolhe administradores; (2) se a conta do dono da equipe for excluída, a equipe passa ao administrador mais antigo e, sem administrador, é encerrada, com as criações publicadas virando páginas da comunidade; (3) sem botão para passar a equipe a outra pessoa por enquanto; (4) próximo bloco: **E-F4.3 (importar do GitHub)**, começando pelo esboço em blocos.

## D-085 · Importar do GitHub (E-F4.3)
- Estado: aprovada
- Data: 2026-12-21
- Origem: usuario
Dono aceitou todas as recomendações do esboço `design/referencias/E-F4.3-importar-github-blocos.html`: (1) preencher direto o rascunho, com a marca "veio do GitHub · confira"; (2) botão "Acessar" leva ao site do projeto quando houver, com opção de trocar; (3) descrição do GitHub só como lembrete citado, com "Usar como minha frase" apenas para quem publica a própria criação; (4) quadro discreto no fim da página; (5) colar o perfil mostra a lista para escolher um projeto; (6) falhas nunca travam o rascunho e a equipe é avisada se o projeto sumir ou mudar de dono. Fora: link de documentação (o GitHub não informa) e projetos privados.
Complemento técnico (IA): sem token, só API pública; atualização de hora em hora, até 15 por vez (ativos 1×/dia, sem mudança há 90 dias 1×/semana); o mesmo projeto é reconhecido pelo número do GitHub, mesmo com outro nome; os dados saem da página se o link principal deixar de ser o projeto ou o site que ele anuncia.

## D-086 · Prova opcional, selo Verificado e pedido para a IA
- Estado: aprovada
- Data: 2026-12-21
- Origem: usuario
Dono testou publicar e achou a prova difícil ("o usuário não deve fazer quase nada além de clicar"). Aprovou: (1) a prova deixa de ser obrigatória para enviar; a pessoa da revisão confirma que a criação é de quem publica (caixa obrigatória na fila) e isso conta como prova (`manual`), sem selo; (2) quem prova por código no site, arquivo no repositório ou código na descrição ganha o selo **Verificado** na página e é revisado primeiro (prazo de 1 dia no caso de moderação; a fila ordena por urgência, prazo e chegada); (3) botão "Copiar pedido para a sua IA" com o pedido pronto, e "Prefere fazer você mesmo?" para quem programa; (4) "Salvar e continuar" passa uma vez pela tela do selo, com "Pular esta etapa". Opção "explicar para a equipe" saiu da tela. Projeto privado no GitHub: sem jeito automático por enquanto, envia sem selo.
Próximo aprovado na mesma rodada: **"Conectar com o GitHub"** como App do GitHub (só leitura de nome e dono, escolhe os projetos, funciona com privado; sem dependência nova; o dono cria o App com guia); site ganha o selo quando o repositório é da pessoa e informa o site no campo "Website", com confirmação na revisão. GitLab e Bitbucket depois.
Complemento técnico (IA, 2026-12-22, rodada de melhorias): "Conectar com o GitHub" feito como App do GitHub com autorização da pessoa (sem chave privada, sem dependência nova): o site lista uma vez os projetos em que o App foi instalado e o papel da pessoa (administrador ou mantenedor) e descarta o acesso. Link do GitHub: selo na hora (também para projeto privado). Site: a pessoa cola o link do projeto, cujo campo Website precisa apontar para o site; fica "uma pessoa confere" e a revisão confirma. Endereço de volta fixo `/github/callback/` (sem idioma). Configuração pelo dono: `docs/08-operacao.md` §10.1 (`VG_GITHUB_APP_*`); sem ela a opção não aparece.

## D-087 · Regras da moderação (E-F4.4)
- Estado: aprovada
- Data: 2026-12-21
- Origem: usuario
Dono pediu seguir o plano original sem extras ("Conectar com o GitHub", vitrines com espaços vazios, exemplos e idiomas no topo ficam para a rodada de melhorias) e aprovou as recomendações da E-F4.4: (1) limite de 200 casos na fila; acima disso, novas criações esperam fora da fila, por ordem de chegada, e entram quando abre espaço (interruptor "Limite da fila de revisão" para desligar); (2) quarentena automática só por aviso de "link perigoso" vindo de conta confiável (nível Confiável ou equipe) ou de 3 pessoas diferentes em 24 horas; a página sai do ar (404 "fora do ar por enquanto"), quem publicou é avisado por e-mail; a equipe decide: aceitar remove, recusar coloca de volta; (3) lista própria de palavras e sites bloqueados, editada na Administração, que só avisa quem revisa (nada é recusado sozinho); sem serviço externo.
Complemento técnico (IA): números da equipe na visão geral (fila, caso mais antigo, tempo até decidir, pedidos e avisos em 7 dias); "buscas sem resultado" entram com a busca (E-F4.5).

## D-088 · Explorar e vitrines do beta (E-F4.5)
- Estado: aprovada
- Data: 2026-12-21
- Origem: usuario ("faça o que achar melhor"; IA seguiu as próprias recomendações)
(1) Vitrines do beta com regras simples; fórmulas completas da D-007 só quando houver dados: Lançamentos por data de aprovação, Mais na categoria e Semelhantes por mesma categoria e tipo, Descobertas da semana escolhidas pela equipe, independentes em pelo menos 2 de cada 3 posições quando houver, vitrine com pouca coisa não aparece. (2) Destaque do Explorar: a criação marcada pela equipe (Administração > Destaque do Explorar); sem marcação, a mais recente de criador independente. (3) Frases na busca: "Resposta guiada" pelas palavras das categorias (nomes, exemplos e palavras que as pessoas usam, nos três idiomas), editáveis em Categorias; sem IA. (4) Entrega em duas partes: Parte 1 = Explorar, busca, filtros, ordem e destaque; Parte 2 = vitrines, contagem de visitas, cliques e buscas sem IP, mapa do site.
Complemento técnico (IA): extensões `unaccent` e `pg_trgm` do PostgreSQL (sem dependência nova); seletor de idioma no cabeçalho (globo), conforme `05-experiencia.md`; a página de teste da E-F3.2 saiu.
Complemento técnico da Parte 2 (IA, 2026-12-22): Descobertas da semana marcadas pela equipe na mesma tela do destaque (agora "Destaque e descobertas"), cada escolha vale 7 dias; Lançamentos (14 dias, senão Recém-chegados em 30) e as Descobertas aparecem com 4 ou mais, no máximo 2 por criador; Semelhantes (mesma categoria principal e tipo, 3 ou mais) ou Mais na categoria (4 ou mais) na página da criação, sem repetir obras do mesmo criador. Contagem própria sem cookie e sem guardar IP: pseudônimo do dia com chave aleatória apagada quando o dia acaba; visitas e buscas avisadas pela própria página (`/e/`), cliques de saída por `/go/<slug>/`; robôs e outros sites ignorados; termos de busca sem e-mails e telefones. Nova tela da equipe "Buscas sem resultado" (30 dias) e números do dia na visão geral. Mapa do site e `robots.txt` prontos e desligados no beta (ligam com `VG_SITE_INDEXABLE`). `django.contrib.sitemaps` faz parte do Django (sem dependência nova).

## D-089 · Coleções, recomendações e perfil (E-F4.8)
- Estado: aprovada
- Data: 2026-12-22
- Origem: usuario ("usa as recomendadas e começa as Coleções", sobre o esboço `design/referencias/E-F4.8-colecoes-blocos.html`)
(1) Aba Coleções no modelo Revista (D-048), com coleção em destaque e "Em alta na comunidade"; seletor de modo de ver (Galeria, Lista, Feed, Compacta) só aparece com 8 coleções ou mais. Página da coleção no modelo Playlist (D-052), com o motivo de cada criação e filtro por tipo. (2) Botão "Recomendo" ao lado de Acessar; a caixa do motivo abre na própria página (10 a 280 letras); bloco "Quem recomenda" na página da criação; conta nova ou texto com palavra bloqueada espera a equipe. (3) Coração nos cards e "Salvar" na página da criação; salvos e coleções seguidas são privados (os outros veem só o total de seguidores). (4) "Seu espaço" em blocos na página Minha conta: Salvos, Coleções que sigo, Minhas recomendações. (5) A equipe monta e edita a coleção na própria página dela (título, motivo, busca para adicionar, nota, capa com até 4, ordem, publicar, destacar, tirar do site) e tem "Adicionar a uma coleção" na página da criação, visível só para a equipe. (6) Obra em destaque do perfil escolhida em "Editar perfil"; sem escolha, a mais recente. Perfil com abas Criações e Recomendações (D-050). (7) "Em alta" = criações com mais recomendações em 14 dias, quando houver 3 ou mais; senão, as recomendações mais recentes.
Complemento técnico (IA): páginas públicas continuam guardáveis em cache; o que é de cada pessoa (salvos, seguidos, recomendação própria, botões da equipe) vem depois por `/me/`; ações por `fetch` com o token do cookie e, sem script, por páginas pequenas de confirmação. Apps `collections` e `engagement` sem dependência entre si; a ligação passa por `discovery`. Exportar e excluir conta incluem salvos, seguidos e recomendações. Exemplos locais ganharam 3 coleções e 11 recomendações.

## D-090 · Ajuste das abas: volta ao escolhido na D-047
- Estado: aprovada
- Data: 2026-12-22
- Origem: usuario ("usa as recomendadas e começa pelo Perfil e a quarta aba", sobre `design/referencias/E-F4-abas-blocos.html`)
O dono notou que Explorar, Criadores e Perfil não seguiam a D-047. Escolhas: (1) Perfil como 4ª aba também no computador, sem a bolinha com a foto; sem conta, leva para Entrar. (2) Explorar "Catálogo direto" com coluna lateral fixa (filtros sempre abertos, "Do que você precisa?" e "Mais recomendadas", 5 criações); no celular, filtros numa folha que sobe de baixo. (3) Criadores "Destaque + grade": criador em destaque escolhido pela equipe com 4 obras ao lado; cada pessoa da grade com 3 miniaturas das obras. (4) Perfil "Painel" numa página com "O que fazer agora" (até 3 cartões), Salvos, Minhas criações com o estado, Coleções que sigo, Minhas recomendações e Equipes; "Atividade recente" fica fora do beta. (5) Configurações da conta em página própria, um cartão por assunto. Ordem: Parte 1 = Perfil, 4ª aba e Configurações; Parte 2 = Explorar e Criadores.
Complemento técnico (IA): a aba Perfil usa o ponto amarelo como as outras abas (sem foto); nas páginas públicas o botão Entrar some quando a página sabe, por `/me/`, que a pessoa está conectada.
Complemento técnico da Parte 2 (IA, 2026-12-22): coluna do Explorar com Filtros (navegador, grátis, pago ou com apoio, recomendadas pela comunidade, código aberto, só independentes), Do que você precisa?, Mais recomendadas (todas as recomendações publicadas), Plataforma e Estágio; cada opção é um link (funciona sem script e com a página em cache); "Ordenar" virou menu no alto. Criadores: filtro pelo que a pessoa faz (Apps, Planilhas e arquivos, Jogos, Livros, Vários tipos) e "Só criadores independentes"; os outros tipos de criador continuam pelo endereço (`?f=`). Criador em destaque escolhido em Administração > Destaque e descobertas, com uma frase opcional da equipe (`CreatorProfile.featured_at` e `featured_note`, migração `creators 0005`).

## D-091 · Beta fechado (E-F4.7)
- Estado: aprovada
- Data: 2026-12-22
- Origem: usuario ("usa as recomendadas e começa a E-F4.7", sobre `design/referencias/E-F4.7-beta-blocos.html`)
(1) Rodapé completo em todas as páginas (Sobre, Legal, Ajuda e idioma) e faixa fina de beta no topo com "Dar opinião", que pode ser fechada e só volta quando os textos legais mudarem. (2) Termos de uso, Política de privacidade, Regras de publicação e Direitos autorais no mesmo modelo: "Em poucas palavras", texto completo com índice ao lado, data da versão e "o que mudou"; nos 3 idiomas; vale a versão em português; revisão por advogado antes de abrir ao público. (3) Caixa obrigatória no cadastro; a conta guarda a versão aceita e quando; se os termos mudarem, aviso no Perfil para aceitar de novo. (4) Quem não tem convite pode pedir um; pedidos numa fila da Administração (aceitar ou recusar); e-mail dos recusados apagado em 90 dias. (5) Botão "Opinião" fixo no canto de todas as páginas: 3 carinhas, texto opcional, a página atual vai junto; visitantes podem enviar, com e-mail opcional; caixa "Opinião" na Administração. (6) "Beta em números" na Administração: números da semana e critérios de saída com barra de progresso. (7) "Catálogo inicial": cobertura por categoria, meta de 3. (8) Identificação: "VibeGalaxy, mantido por [nome completo]" e e-mail de contato, ambos preenchidos pelo dono no `.env` (`VG_OPERATOR_NAME`, `VG_CONTACT_EMAIL`); até lá aparece "(a preencher)". (9) Critérios de saída: 50 criações reais no ar; 30 pessoas que voltaram em 2 semanas seguidas; 8 das 10 categorias principais com 3 ou mais; 0 problemas graves abertos; termos revisados por advogado (sim/não); hospedagem definida, D-005 (sim/não).
Complemento técnico (IA, Parte 1): textos em `apps/core/legal_texts/<idioma>/*.md` (formato simples, `apps/core/legal.py`), mais a página "Como funciona" do rodapé; versão em `legal.VERSION` (mudar a data pede novo aceite). Conta ganhou `terms_version` e `terms_accepted_at`; modelo `Feedback` (identity, migração 0005). A janela de opinião é enviada por `fetch` com o token do cookie (pega o cookie antes, se faltar); sem script, a página `/accounts/feedback/`. Limite de 10 opiniões por hora por pessoa (visitante: resumo do IP só no cache, por 1 hora). Opiniões saem da conta ao excluí-la e entram no "Baixar meus dados". Prazos de guarda na Privacidade seguem `docs/06-seguranca.md` (IP até 30 dias; eventos brutos 13 meses).
Complemento técnico da Parte 2 (IA, 2026-12-22): pedido de convite em `/accounts/request-invite/` e na tela de cadastro fechado (modelo `InviteRequest`, migração `identity 0006`); a resposta é a mesma para e-mail com conta, convite aberto ou pedido repetido (não revela quem tem conta); até 5 pedidos por hora por visitante. Aceitar cria o convite de 14 dias no idioma do pedido e o envia por e-mail; recusados são apagados 90 dias depois por tarefa diária. "Beta em números" em `/manage/numbers/beta/` (`apps/discovery/beta.py`): exemplos de teste (`@exemplos.invalid`) nunca contam; "voltaram em 2 semanas seguidas" é aproximado (conta com mais de 14 dias que entrou nos últimos 7) até haver atividade por pessoa; categorias = as 12 de "Do que você precisa?" + Jogos (13), meta 8; "problemas graves" = casos de segurança e de direitos abertos; advogado e hospedagem marcados à mão em Interruptores.

## D-092 — Contato com criadores (2026-12-23, dono)
Esboço: `design/referencias/contato-criadores-blocos.html`. Escolhas do dono: (1) botão "Falar com quem fez" no perfil do criador e na página da criação, só quando o criador aceita contato; (2) janela com assunto (Dúvida, Ideia ou sugestão, Parceria, Encontrei um problema), mensagem até 1.000 letras, só para quem tem conta, com limite por dia; (3) **as duas formas**: por e-mail sem mostrar endereços, com "Responder" direto ao remetente, e **conversas dentro do VibeGalaxy** — isto reabre e altera o RF-COM-08 (mensagens privadas saem de "Fora do MVP"); (4) configurações só com interruptores, um para cada forma de contato, sem contatos públicos no perfil; (5) "Isto é spam" leva o caso à fila da equipe que já existe; (6) programar depois do App do GitHub; antes, só se não for complicado. Também (complementa a D-091, item 8): Termos e Privacidade se identificam só como "VibeGalaxy" + e-mail próprio do projeto, gravados pelo botão "Nome e e-mail dos Termos" do painel.
Respostas do dono (2026-12-23): (a) o criador liga uma, a outra ou as duas formas; com as duas, quem escreve escolhe na janela, com "Aqui no VibeGalaxy" já marcado; (b) dois interruptores: "Receber conversas no VibeGalaxy" e "Receber mensagens por e-mail", ambos ligados por padrão; (c) conversas só as duas pessoas leem, a equipe vê só a mensagem denunciada, e saem com a conta; (d) Parte 1 (e-mail) primeiro, Parte 2 (conversas) em seguida, aprovada com "pode seguir".
Complemento técnico (IA): app `messaging` (`ContactMessage`, `MessagingBlock`, `Conversation`, `ConversationMessage`, `ConversationRead`); tela Perfil → Conversas em `/accounts/conversations/`; aviso por e-mail sem o texto da conversa; Política de privacidade atualizada (versão 2026-12-23).
- Complemento (2026-12-23, dono): Partes 1 e 2 aprovadas; conversas novas também aparecem como bolinha com número na aba Perfil do topo e da barra do celular.

## D-093 — Selo Verificado em destaque e caminho do GitHub em um botão (2026-12-24, dono)
Esboço: `design/referencias/selo-verificado-blocos.html`. Origem: teste real do "Conectar com o GitHub" (o link do selo no rascunho estava escondido; a primeira vez falhava com erro antes de "Instalar"; a comemoração sumia). Escolhas do dono (todas as recomendadas): (1) quadro próprio no topo do rascunho com o selo, "Ganhar o selo" e "Agora não"; (2) o convite também em Suas criações, ao lado da criação sem selo; (3) um botão só, "Conectar com o GitHub": se o App ainda não estiver instalado, o site manda direto para a instalação, sem erro; (4) comemoração "Verificado! Esta criação é sua." com "Continuar o rascunho"; (5) mini passo a passo desenhado das 3 telas do GitHub. Selo próprio, não estrela nem engrenagem: o dono trouxe 20 protótipos (Gemini) e pediu que a IA escolhesse entre 3, 5, 7 e 16; escolhida a 5 (planeta com visto atravessado por uma órbita), redesenhada em SVG com as cores do site (azul-violeta e o amarelo da aba Perfil).
Complemento técnico (IA): etiqueta `{% seal size label %}` em `core/templatetags/ui.py` (tamanhos sm 18, md 24, lg 56, xl 104 px; ids únicos por uso); quadro `catalog/_badge_offer.html` (`views._offer`; "Agora não" guarda na sessão `vg_badge_later` e vale só no rascunho); `github_callback` reenvia uma única vez para a instalação quando o projeto não aparece (`installing` na sessão) e, ganho o selo, volta para a página do selo; o método do arquivo fica recolhido em "Não uso o GitHub" quando o GitHub está disponível; selo nos cards (`card()["verified"]`), no card largo, nas linhas de coleção e na página da criação. Testes não dependem das chaves reais do `.env` (`conftest._no_github_app`).

## D-094 — Destaque rotativo no lugar de "sem carrossel automático" (2026-12-28, dono)
Origem: revisão 1 (Produto, `docs/revisoes/01-produto.md`); o dono sente o site "parado" e trouxe a Kabum como exemplo de site vivo. Decisão: **visual limpo continua prioridade** (D-032/D-055, Netflix + Apple); a regra "sem carrossel automático" passa a ser **destaque rotativo no topo, com setas, bolinhas e pausa**, no espírito de Netflix e Steam ("vivo, mas sem bagunça"); sem banners piscando nem pop-ups. Nome do coração continua "Salvos" até o "Avise-me" (alertas). Observações do dono sobre referências: Product Hunt é simples como o VibeGalaxy, boa fonte de elementos; itch.io é bagunçado, mas inspira na quantidade de filtros e na organização; recomendações são muito visadas e "Coleções" é uma boa sacada. Próximo: plano único do pacote de melhorias, sem implementar antes da aprovação.

## D-095 — Pacotão de retoque final, topo do Explorar editável e catálogo de lançamento (2026-12-29, dono)
Origem: `docs/revisoes/plano-melhorias.md` e esboço `design/referencias/retoque-final-blocos.html`. Decisões: (1) **retoque final sem mudanças bruscas**; o dono mandou seguir com as recomendações: topo na disposição **A** (destaque rotativo ~60% + 2 espaços da casa empilhados), topo nunca vazio (sem itens, mostra o destaque automático de D-088 e recados fixos), itens 1 a 9 um bloco por vez; (2) **edição no próprio site**: lápis "Editar" que só aparece para quem tem a capacidade `curate` (Curador e Administrador), com **histórico para desfazer**; tabela nova `Spot` + `SpotVersion` aprovada; (3) colega do dono recebe **Moderador + Curador**; (4) espaços da casa viram patrocinados depois, sempre com a etiqueta "Patrocinado"; nada de anúncio no meio da lista; (5) catálogo: começar com **100** em lotes de 50 (planilha + botão de importar no painel) e **lançar com 1000**; custo e hospedagem a fechar (dono tem PythonAnywhere Developer, que não tem PostgreSQL); plano de marketing antes do lançamento.
