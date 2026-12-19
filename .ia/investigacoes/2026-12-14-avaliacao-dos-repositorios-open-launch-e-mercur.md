---
tipo: investigacao
titulo: Avaliacao dos repositorios Open Launch e Mercur
data: 2026-12-14
modalidade: diagnostico
status: concluida
tags: [repositorios, licencas, arquitetura]
referencias: [Triagem/Open-Launch-main/LICENSE, Triagem/Open-Launch-main/README.md, Triagem/Open-Launch-main/package.json, Triagem/Open-Launch-main/drizzle/db/schema.ts, Triagem/mercur-main/LICENSE, Triagem/mercur-main/README.md, Triagem/mercur-main/docs/ARCHITECTURE.md, Triagem/mercur-main/packages/core/src/utils/telemetry/config.ts, docs/pesquisa/repositorios.md]
---
# Avaliacao dos repositorios Open Launch e Mercur

## Objetivo
Decidir se Open Launch e/ou Mercur servem de base, fonte de módulos ou apenas referência para o VibeGalaxy.

## Escopo
Cópias locais em `Triagem/` (sem `.git`, baixadas em 2026-12-14). Leitura de licença, README, manifestos, esquema de dados, docs de arquitetura e pontos de ranking/telemetria. Nenhum código executado.

## Procedimentos
Listagem de estrutura; leitura de LICENSE, README, package.json, .env.example, CHANGELOG; schema Drizzle (Open Launch); ARCHITECTURE.md, PRODUCT.md (cabeçalhos), módulos core e telemetria (Mercur).

## Evidências
- Open Launch `LICENSE`: licença própria "Open-Launch License" — MIT + exigência de selo "Powered by Open-Launch" (≥150×44 px) com link **dofollow em todas as páginas**; descumprimento encerra a licença. `CHANGELOG.md` diz "LICENSE (MIT)" — inconsistente; vale o arquivo LICENSE.
- Open Launch: Next.js 15, React 19, Drizzle, Postgres, Redis, Better Auth, Stripe (Payment Links), UploadThing, Resend, Turnstile, Plausible; `.github` só tem FUNDING.yml (sem CI); sem testes; ranking = `count(upvote)`; ciclo diário de lançamentos via cron.
- Mercur `LICENSE`: MIT (Rigby, 2025). Monorepo Turbo/Bun, ~6.4k arquivos TS, sobre Medusa 2.23.2 (Postgres + Redis), admin e vendor em Vite. Módulos: seller, commission, offer, payout (Stripe Connect), review, promotion, shipping, inventory etc.
- Mercur: telemetria ativa por padrão para `telemetry.mercurjs.com`, desligável por `MERCUR_DISABLE_TELEMETRY`. Recursos "Enterprise" pagos: split payouts automatizado, KYC de vendedor, buy box.

## Resultados
Detalhados em `docs/pesquisa/repositorios.md` (fonte única).

## Conclusões
- Open Launch: **somente referência** de UX/funcionalidade (launch diário, upvotes, badges). Não copiar código: a obrigação de selo em todas as páginas é incompatível com a marca própria.
- Mercur: licença livre, mas modelo de comércio físico (estoque, frete, ofertas multi-vendedor) e operação pesada (Medusa + Redis + 3 apps). **Referência** para domínio de comissão, repasse, onboarding de vendedor e workflows com compensação.
- Estratégia recomendada: C (arquitetura própria usando ambos como referência).

## Limitações
Não foram verificados atividade recente no GitHub, issues abertas nem qualidade interna do código além de amostras.

## Pendências
Nenhuma para a decisão de estratégia.
