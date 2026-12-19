---
tipo: investigacao
titulo: Consolidacao F1: infraestrutura consolidada, nomes e integracoes
data: 2026-12-15
modalidade: consulta
status: concluida
tags: [infraestrutura, nomes, integracoes, github]
referencias: [docs/pesquisa/infraestrutura-e-custos.md, docs/pesquisa/nomes.md, docs/pesquisa/integracoes-e-termos.md, docs/08-operacao.md]
---
# Consolidacao F1: infraestrutura consolidada, nomes e integracoes

## Objetivo
Pesquisas pedidas na consolidacao de 2026-12-15: reduzir fornecedores de infraestrutura, investigar nomes, verificar termos de integracoes.

## Escopo
Fontes publicas oficiais (consultas 2026-12-15); nada contratado, registrado ou comprado.

## Resultados
- Infra (secao 9 da pesquisa): 1a Lightsail + Cloudflare (2 fornecedores, ~US$ 52/mes fixo, PITR 7 d, SES); 2a Render + Cloudflare + SES (3, ~US$ 52). Railway sem PITR; Heroku/Hetzner/Cloud Run descartados.
- Nomes: VibeGalaxy so como codinome (conflito Samsung Galaxy Store; .com registrado; "vibe" datado). Shortlist: Orbitshelf, Lodestella, Trovara, Trovesky. Bases de marca nao consultadas (JS/CAPTCHA).
- Integracoes: copiar so metadados curtos via API; README, imagens, capturas, badges e binarios so por link; sem scraping de HTML; cache com ETag; dados pessoais minimos; YouTube com fachada; badges de loja so em paginas reivindicadas; nome de marca em texto com aviso nao oficial.

## Limitacoes
Ver secoes [?] das tres pesquisas (SES sandbox para PF, versao Postgres Lightsail, regioes Render, termos GitLab/itch.io, bases de marca).

## Pendencias
D-005 e nome comercial dependem do dono.
