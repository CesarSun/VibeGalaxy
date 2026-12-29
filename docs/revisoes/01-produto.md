# Revisão 1 · Produto e negócio (2026-12-28)

> Primeira das 9 revisões por especialista (ordem: produto → experiência de uso → textos → visual → celular → acessibilidade → desempenho → SEO → segurança).
> Base: `docs/01-produto.md` (posicionamento D-021, públicos-âncora D-042, MVP D-003) comparado com o site local (visitante e criador, computador e celular).
> Achados são propostas; só o dono decide.

## O que está bom
- O caminho principal funciona de ponta a ponta: descobrir → página com "Antes de clicar" → sair para o site de quem fez.
- "Como funciona" explica a proposta em linguagem simples (D-034).
- Transparência (princípio 3): página oficial × comunitária, quem publicou, selo só com prova.
- Busca por necessidade ("Do que você precisa?") já atende quem sabe o que procura (D-033).

## Achados
| # | Achado | Por que importa | Prioridade |
|---|---|---|---|
| P1 | A página inicial é a lista do Explorar: quem chega pela primeira vez não lê o que é o VibeGalaxy nem vê um convite para **divulgar a própria criação**. | Criadores independentes são um dos dois públicos-âncora do beta (D-042). Hoje só descobre que pode publicar quem clica em Entrar. | Alta |
| P2 | Os exemplos contradizem a proposta: o subtítulo diz "feitos por criadores independentes", mas há VS Code (Microsoft). Todos os exemplos aparecem com selo Verificado e "vínculo comprovado", sem prova real. | Um convidado ou um print compartilhado leva a mensagem errada. O catálogo inicial (E-F4.7, meta de 3 por categoria) ainda não existe de verdade. | Alta, antes de convidar |
| P3 | Dados de teste à vista: "Planilha de Teste", "Conta de Teste", "Pessoa Nova", "Leitora Exemplo"; a descrição do Omni-Market usa "vc". | Passa sensação de site inacabado. | Média, antes de convidar |
| P4 | O criador não vê nenhum número: nem visitas à página nem cliques no botão de acesso. As contagens já existem (E-F4.5), mas só a equipe vê. | "Visibilidade obtida" e "acessos qualificados" são os indicadores de sucesso do criador (D-038). Sem eles, o criador não tem motivo para voltar. As métricas completas estão previstas para a F5 (E-F5.5). | Média; decisão de escopo |
| P5 | Não há "Alternativas a X". | Previsto para a F5 (E-F5.4). Não bloqueia o beta. | Baixa (já planejado) |

## Recomendações
1. **P1:** faixa curta de boas-vindas no topo da página inicial, só para quem não tem conta: uma frase do que é e dois botões, "Procurar algo" e "Divulgar minha criação" (pede convite). Desaparece depois de entrar. Exige esboço aprovado antes.
2. **P2 e P3:** antes de convidar alguém, trocar os exemplos por um **catálogo inicial real**, com cerca de 30 criações independentes como páginas da comunidade, sem selo. Depois, "Tirar exemplos" e apagar a conta e a planilha de teste. A IA pode preparar uma lista de candidatas por categoria para o dono escolher.
3. **P4:** trazer para o beta uma versão mínima em Suas criações: "N visitas · N cliques em Acessar" nos últimos 30 dias, por criação, sem gráficos.

## Decisões do dono (2026-12-28)
Todas as recomendações aprovadas. Feito: "vc" corrigido no Omni-Market; números de 30 dias em Suas criações (`catalog.numbers`, instalado pelo `discovery` a partir de `events.totals`); esboço `design/referencias/boas-vindas-blocos.html` (aguarda escolha). A fazer: lista de candidatas para o catálogo inicial.

## O que todo site costuma ter (pedido do dono)
| Item | Situação |
|---|---|
| Esqueci a senha, trocar senha e e-mail, baixar dados, excluir conta | Tem |
| Termos, privacidade, contato, "como funciona", opinião, denúncia | Tem |
| Idioma, tema escuro, busca com páginas de resultado, estados vazios | Tem |
| Pular para o conteúdo (teclado), mapa do site, robots | Tem |
| Páginas próprias de erro ("página não encontrada", "algo deu errado") | **Falta**: aparece a página padrão do Django |
| Ícone do site na aba do navegador (favicon) e na tela inicial do celular | **Falta** |
| Prévia ao compartilhar link (WhatsApp, redes): título, descrição e imagem | **Falta** |
| Botão de compartilhar na página da criação | **Falta** (a tela publicada diz "compartilhe a página", mas não há botão) |
| Escolher quais e-mails receber | Parcial: só o contato tem liga/desliga; os demais e-mails são de serviço |
| Aviso de cookies | Não precisa hoje: só cookies essenciais (sessão e segurança); a Privacidade já explica |
| Entrar com Google ou GitHub | Planejado (D-070) |
| Verificação em duas etapas | Adiada para antes da abertura pública (D-072) |
| Instalar como aplicativo no celular | Evolução futura |
