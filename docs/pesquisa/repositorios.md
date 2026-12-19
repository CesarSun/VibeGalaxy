# Avaliação de repositórios e bases open source

> Data: 2026-12-14 · Legenda: [F] verificado (arquivo local ou fonte citada) · [H] inferência · [?] não verificado.
> Registro da investigação: `.ia/investigacoes/2026-12-14-avaliacao-dos-repositorios-open-launch-e-mercur.md`.
> Cópias locais em `Triagem/` (sem `.git`, fora do versionamento, somente leitura). Nenhum código foi executado.

## 1. Open Launch (`Triagem/Open-Launch-main`, github.com/openlaunch-org/Open-Launch)

| Aspecto | Avaliação |
|---|---|
| Objetivo | Alternativa open source ao Product Hunt: lançamentos diários, upvotes, comentários, categorias, "winners", lançamento pago (Premium/Premium Plus) [F] |
| Arquitetura | Monólito Next.js 15 (App Router, server actions, API routes), Postgres via Drizzle, Redis para rate limit, crons HTTP protegidos por chave [F] |
| Tecnologias | React 19, Tailwind 4, shadcn/ui, Better Auth (e-mail, Google, GitHub), Stripe Payment Links, UploadThing, Resend, Turnstile, Plausible, Fuma Comment, MDX blog [F] |
| Organização | `app/` (rotas + actions), `components/` por domínio, `lib/`, `drizzle/` (schema único de ~280 linhas) [F]. Domínio acoplado às rotas [H] |
| Funcionalidades | Submissão e agendamento de lançamento, ciclo diário via cron (SCHEDULED → ONGOING → LAUNCHED), votos, comentários, trending, pódio diário, badges embutíveis, dashboard, admin, blog, SEO articles [F] |
| Qualidade/manutenção | Sem CI (`.github` só tem FUNDING.yml), sem testes, CHANGELOG parado em 0.1.0, docs em francês [F]. Projeto de um mantenedor, financiado por patrocínios [F] |
| Complexidade de adaptação | Baixa tecnicamente; **bloqueada pela licença** |
| Dependências externas | Postgres, Redis, Stripe, UploadThing, Resend, Google/GitHub OAuth, Turnstile, Plausible, Discord webhooks [F] |
| Custo operacional | Baixo (Vercel/Coolify + Postgres + Redis) [H] |
| **Licença** | **"Open-Launch License" — não é OSI nem SPDX** [F]: texto MIT + obrigação de exibir em **todas as páginas** o selo oficial "Powered by Open-Launch" (≥150×44 px) com link **dofollow** para open-launch.com; vale para obras derivadas; descumprimento **encerra a licença automaticamente** [F]. O CHANGELOG cita "LICENSE (MIT)" — inconsistente; prevalece o arquivo LICENSE [F] |
| Reutilizável | **Nada como código.** Ideias: ciclo de lançamento agendado, selos embutíveis para o criador, rate limit por ação, pódio de lançamentos |
| Só referência | UX de submissão, página de produto, ranking diário, modelo de "launch pago" |
| Limitações e riscos | Ranking = contagem bruta de upvotes (`count(upvote)`) → manipulável [F]; sem moderação estruturada; sem venda de produtos |
| Compatibilidade | **Alta em conceito** (descoberta/lançamento), **nula como base** por causa da licença |

## 2. Mercur (`Triagem/mercur-main`, github.com/mercurjs/mercur)

| Aspecto | Avaliação |
|---|---|
| Objetivo | Plataforma headless de marketplace multi-vendor ("alternativa ao Mirakl") sobre Medusa v2 [F] |
| Arquitetura | Plugin Medusa (`@mercurjs/core`) + API Medusa + painéis admin e vendor (React/Vite) + storefront; módulos isolados que se comunicam por *links* e *workflows* com compensação [F] |
| Tecnologias | TypeScript, Medusa 2.23.2 (versões fixadas), Postgres, Redis, Bun, Turborepo, Vite, Stripe Connect [F] |
| Organização | Monorepo com ~6,4 mil arquivos TS; `packages/` (core, cli, client, admin, vendor, plugins), `apps/`, `templates/`, testes de integração e e2e, CI completo [F] |
| Funcionalidades | Sellers e membros, comissões com regras, offers (vários vendedores por produto), payouts (Stripe Connect), divisão de pedido, reviews (produto/vendedor com moderação), promoções, frete, estoque, wishlist [F] |
| Qualidade/manutenção | Alta: CI (lint, integração, release), docs de arquitetura e produto, empresa por trás (Rigby) [F] |
| Complexidade de adaptação | **Alta**: modelo orientado a comércio físico (estoque, frete, fulfilment, ofertas competindo); Medusa + Redis + 3 aplicações; curva de aprendizado de workflows/links [H] |
| Dependências externas | Postgres, Redis, Stripe Connect, opcionalmente Algolia/Meilisearch, Resend [F] |
| Custo operacional | Médio–alto para uma pessoa (vários serviços, atualizações acopladas ao Medusa) [H] |
| **Licença** | **MIT** (Rigby, 2025) [F]. Uso comercial livre com aviso de copyright. Recursos "Enterprise" (split payouts automatizado, KYC de vendedor, buy box) são **pagos e fora do repositório** [F] |
| Atenção | **Telemetria ligada por padrão** para `telemetry.mercurjs.com`; desliga com `MERCUR_DISABLE_TELEMETRY` [F] |
| Reutilizável | Possível, por ser MIT, mas pouco útil fora do ecossistema Medusa [H] |
| Só referência | Modelo de domínio de comissão (regras, cálculo), payout e onboarding de vendedor, estados de review, pipeline de alteração de produto com aprovação, padrão de workflows com compensação |
| Limitações e riscos | Superdimensionado para produtos digitais; sem descoberta/rankings; KYC e split avançado pagos |
| Compatibilidade | **Baixa como base; média como referência** para a fase de comércio |

## 3. Outras bases open source (pesquisa web, 2026-12-14)

| Projeto | Licença | Stack | Papel para o VibeGalaxy |
|---|---|---|---|
| Gumroad (antiwork/gumroad) | MIT [F] | Rails, MySQL, Redis, Sidekiq, Elasticsearch | **Referência** de domínio (produtos digitais, perfis, entrega, licenças). Monólito enorme, sem guia de self-host, não aceita PRs [F] |
| Polar (polarsource/polar) | Apache-2.0 (código) [F] | Python/FastAPI, Next.js | Referência (licenças/benefícios). **Serviço MoR não paga vendedores no Brasil** [F] |
| Spree 5 | BSD-3-Clause (core) [F] | Rails + Next.js | Única base permissiva com marketplace e produto digital no core [F]; impõe Rails e não resolve descoberta. Reavaliar só se o comércio virar o núcleo |
| Medusa v2 | MIT (exceto materiais Enterprise) [F] | Node/TS | Mesmo problema do Mercur |
| Saleor | BSD-3-Clause [F] | Django/GraphQL | Sem multi-vendor nativo → referência |
| Vendure | GPL-3.0-or-later + comercial [F] | NestJS | Copyleft → evitar como base |
| Bagisto | MIT core; multi-vendor pago (Webkul) [F] | Laravel | Evitar |
| Sharetribe Web Template / Go | Apache-2.0 (front, depende de SaaS pago) / Go descontinuado [F] | React/Node | Descartar |
| Payload CMS | MIT [F] | Next.js nativo, TS | **Candidato a framework de admin/coleções/uploads** dentro do app próprio |
| Keygen CE | Fair Core License (vira Apache-2.0 após 2 anos) [F] | Rails | **Módulo candidato** para chaves de licença (V2), como serviço separado |
| Lago | AGPL-3.0 [F] | Rails/Go | Billing — desnecessário |
| Hyperswitch | Apache-2.0 [F] | Rust | Orquestração de pagamentos — excessivo |
| Directus | MSCL-1.0 (não permissiva, proíbe uso concorrente) [F] | — | Evitar |
| F-Droid / Flathub | Copyleft | — | Referência de metadados e revisão de apps |

Fontes: github.com/antiwork/gumroad · github.com/polarsource/polar · polar.sh/docs/merchant-of-record/supported-countries · github.com/spree/spree · raw.githubusercontent.com/medusajs/medusa/develop/LICENSE · github.com/vendure-ecommerce/vendure · store.webkul.com/laravel-multi-vendor-marketplace.html · github.com/sharetribe/web-template · github.com/keygen-sh/keygen-api · api.github.com/repos/{saleor/saleor, getlago/lago, juspay/hyperswitch, payloadcms/payload} · raw.githubusercontent.com/directus/directus/main/license (acesso 2026-12-14).

Limitações: datas de release aproximadas pelo último push; licença do módulo pago do Bagisto e fronteira core/Enterprise do Spree não confirmadas.

## 4. Comparação de estratégias

| Critério | A. Partir de um repo | B. Módulos selecionados | **C. Arquitetura própria + referências** | D. Outra base OSS (Spree/Gumroad) |
|---|---|---|---|---|
| Simplicidade | Open Launch: alta, mas proibido; Mercur: baixa | Baixa (colar peças de ecossistemas diferentes) | **Alta** (só o necessário) | Baixa–média |
| Manutenção por 1 pessoa | Mercur: difícil (acoplado ao Medusa) | Difícil (código alheio sem dono) | **Boa** (código próprio, entendido, testado) | Média–difícil (Rails + domínio gigante) |
| Liberdade comercial | Open Launch: **não** (selo obrigatório); Mercur: sim | Depende de cada licença | **Total** | Sim (MIT/BSD) |
| Segurança | Herda dívidas (OL sem testes) | Riscos de integração | Controle total; escopo menor | Herda superfície grande |
| Custo operacional | Mercur: médio–alto (Redis + 3 apps) | Médio | **Baixo** | Médio |
| Velocidade inicial | Alta (OL) / média (Mercur) | Baixa | Média (IA acelera CRUD) | Média |
| Aderência à proposta | OL: descoberta sim, comércio não; Mercur: inverso | Parcial | **Total** | Comércio sim, descoberta não |

**Recomendação: estratégia C** (proposta D-002). Construir um monólito modular próprio em TypeScript, usando:
- Open Launch como **referência de UX** de lançamentos, votos e selos — **sem copiar código**;
- Mercur e Gumroad como **referência de domínio** de comissões, repasses, produtos digitais e licenças;
- bibliotecas permissivas bem estabelecidas (ex.: Better Auth, Drizzle, shadcn/ui — MIT) como dependências normais, não como "base".
Juntar os dois repositórios **não** é recomendado: são stacks, domínios e licenças incompatíveis.
