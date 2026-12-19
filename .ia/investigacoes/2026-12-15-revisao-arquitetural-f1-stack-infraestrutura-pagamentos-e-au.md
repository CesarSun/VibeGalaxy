---
tipo: investigacao
titulo: Revisao arquitetural F1: stack, infraestrutura, pagamentos e auditoria
data: 2026-12-15
modalidade: auditoria
status: concluida
tags: [stack, infraestrutura, pagamentos, fiscal, auditoria, i18n]
referencias: [docs/04-arquitetura.md, docs/08-operacao.md, docs/06-seguranca.md, docs/01-produto.md, docs/pesquisa/benchmarking.md, docs/pesquisa/pagamentos-e-fiscal.md, docs/pesquisa/infraestrutura-e-custos.md]
---
# Revisao arquitetural F1: stack, infraestrutura, pagamentos e auditoria

## Objetivo
Revisão profunda pedida pelo dono antes da implementação: stack, escalabilidade, infraestrutura/custos, resiliência, segurança, i18n, pagamentos/fiscal, correção do benchmarking e auditoria independente.

## Escopo
Pesquisa web em fontes oficiais (consultas em 2026-12-14); avaliação de stack por dois avaliadores independentes; auditoria adversarial dos documentos. Nada executado, contratado ou publicado.

## Procedimentos
Quatro agentes paralelos (benchmarking, pagamentos/fiscal, infraestrutura/custos, stack sem acesso aos docs) + variante de infraestrutura em contêiner + auditor independente sobre os documentos revisados.

## Evidências
Fontes, URLs e datas nos arquivos de `docs/pesquisa/`. Câmbio PTAX 14/12/2026: US$ 1 = R$ 5,7686.

## Resultados
- VibeCoder Market e CodeBazaar existem; sem operação comercial comprovada; CodeBazaar é brasileiro, 30% de taxa, catálogo vazio.
- Nenhum MoR verificado aceita marketplace de terceiros; Stripe BR não paga vendedores estrangeiros; split exige CNPJ e só cobre vendedores BR; preço fixo (destaques) fica fora da definição de plataforma digital da LC 214; STF 2025 presume responsabilidade em conteúdo pago.
- Stack: framework completo (Django/Rails) > Next.js para dev solo (CVEs RSC 2025–2026, ausência de baterias); desempate = fluência do dono.
- Infra B contêiner ~US$ 41/mês fixo; planos gratuitos não comerciais ou com pausa descartados para produção; Fly/Neon sem teto de gasto.
- Auditoria: 17 achados aplicados (ver conclusões).

## Conclusões
Correções aplicadas: vitrines em duas opções (Competitiva/Enxuta), selo "Conta vinculada", tese de receita internacional explícita, serviços antes de destaques, Django 6.x→6.2 LTS + Procrastinate, eventos reduzidos sem partição, regra de cache sem sessão/CSRF, indexação sem sinais conflitantes, região app=banco, mídia sem replicação no MVP, kit de acesso de emergência, custos não-infra listados, moderação com quarentena automática e metas de melhor esforço.

## Limitações
Ver seções [?] das pesquisas: aceitação de PF brasileira por Paddle/Creem/Gumroad, viabilidade de afiliados, SLAs, regras de inatividade, cronograma da LC 214, texto integral da tese do STF.

## Pendências
Decisões do dono (D-003, D-004, D-005, D-006, D-007, D-011, D-012) e consulta jurídico-contábil (E-F1.3).
