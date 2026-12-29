---
atualizado: 2026-12-29
---
# Continuidade

Só o estado vigente. O histórico fica no Git, em `.ia/decisoes.md` e em `docs/revisoes/`.

## Objetivo atual
Fechar o beta para o lançamento (F4): **pacotão do retoque final** (D-095, `docs/revisoes/plano-melhorias.md`, esboço `design/referencias/retoque-final-blocos.html`) → **catálogo de lançamento** (100 primeiro, lançar com 1000) → limpeza → especialistas 2 a 9 → hospedagem (D-005 / E-F4.6) → plano de marketing.

## Estado (2026-12-29)
- Site completo localmente: E-F4.1 a E-F4.5, E-F4.7, E-F4.8, contato com criadores (D-092), selo Verificado (D-093), rodada de testes do roteiro (`docs/testes/roteiro.html`, Partes 1 a 7) com correções. Revisão 1 (Produto) em `docs/revisoes/01-produto.md`.
- Pacotão D-095, tudo pronto localmente e verificado (519 testes, todos os portões):
  - Bloco 1: destaque rotativo + 2 espaços da casa no topo do Explorar; lápis "Editar" (capacidade `curate`) abre `/<idioma>/manage/top/`; tabelas `Spot`/`SpotVersion` (migração `catalog 0010`, aplicada no `vibegalaxy_dev`); desfazer; arquivos `apps/catalog/spots.py`, `spot_views.py`, `_top.html`, `spots.html`, `spot_edit.html`.
  - Bloco 2: destaque com ~218 px; linha "Atualizado … · N novidades esta semana" (`explore.pulse()`); faixa de boas-vindas só para visitantes (`data-vg-guest`, fechada fica fechada).
  - Bloco 3: ordem "Mais recomendadas" (gancho `catalog.register_recommendations` com 3ª função `engagement.recommendation_count`); botão Compartilhar (`{% share_button %}`, `ui/components/share.html`) na criação, no perfil e na coleção; prévia de link Open Graph (`{% share_meta %}` em `seo.py`, bloco `share_meta` no `ui/base.html`); capa em JPEG para prévias em `/<idioma>/products/<slug>/share.jpg`; imagem padrão `core/share.png`.
  - Bloco 4: ícone da aba (`core/favicon.svg`, `favicon-48.png`, `apple-touch-icon.png`, `/favicon.ico` redireciona); páginas de erro `templates/404.html` e `500.html`.
- Fonte das cores `design/tokens/tokens.json` com #4080FF no tema escuro (antes só o arquivo gerado tinha).
- Imagens de share e ícones geradas com o Playwright a partir do selo (script na pasta temporária da sessão; refazer se a arte mudar).

## Próximos passos
1. Dono avalia os blocos 3 e 4 (fechar e abrir o site pelo Painel).
2. **Catálogo de lançamento** (em andamento): importador pronto — `apps/catalog/importer.py`, comando `vg_import_catalog` (`--check` só confere), botão do Painel "Importar lote do catálogo" (grupo Outros: escolhe o .csv, confere, pede confirmação, publica pela conta `curadoria@vibegalaxy.invalid`, aprova com o 1º administrador, classifica o criador). Lotes 1 e 2 (`docs/catalogo/lote-01.csv` e `lote-02.csv`, 100 no total; o 2 com foco brasileiro e em português, jogos conferidos na Steam) publicados no banco local em 2026-12-29. Páginas da equipe mostram "Equipe VibeGalaxy" (`services.by_team`). Capas: a gerada pelo site; o criador troca ao reivindicar. E-mails para endereços `.invalid` nunca saem (notifications). Próximo: lote 3 (rumo a 1000); importar no site no ar fica para o bloco de hospedagem (D-005).
3. Limpeza ("Tirar exemplos", apagar Conta de Teste e Planilha de Teste).
4. Especialistas 2 a 9: Experiência → Textos → Visual → Celular → Acessibilidade → Desempenho → SEO → Segurança.
5. Hospedagem: dono tem PythonAnywhere Developer (US$ 10, 1 web app já usado, sem PostgreSQL); precisa do preço do plano Custom (2 web apps, Postgres, 1 always-on task) para comparar com `docs/pesquisa/infraestrutura-e-custos.md`.
6. Plano de marketing antes do lançamento.

## Pendências do dono
- "Salvar e enviar" no Painel (muita coisa desde o último envio).
- "Nome e e-mail dos Termos" no Painel.
- Dar Moderador + Curador ao colega quando ele criar a conta (Administração → Equipe e papéis → Dar papel).

## Cuidados
- Testes de acessibilidade: rodar o arquivo inteiro (`tests/test_a11y.py`), nunca um teste só.
- Servidor de teste da IA na porta 8011 (o do dono é 8000); para ver páginas de erro, `DJANGO_DEBUG=0` com `--insecure`.
- O banco local pode estar desligado quando o dono fecha o site: `scripts/db/localpg.py start`.
- A classe `vg-side` é o menu da administração; não reutilizar.
- `[?]` pendentes das pesquisas: preços de modelos de IA, registro MCP, SES para PF, versão Postgres do Lightsail.
