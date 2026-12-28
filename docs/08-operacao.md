# 08 · Engenharia, operação e continuidade

> Estado: **proposta** (F1, 2026-12-14). Fonte única para: práticas de engenharia, ambientes, CI/CD, implantação e rollback, observabilidade, backups, recuperação de desastre, preservação de arquivos, continuidade de fornecedores, controle de gastos e salvaguardas do desenvolvimento assistido por IA.
> Fatos e preços de provedores: `docs/pesquisa/infraestrutura-e-custos.md`. Segurança: `docs/06-seguranca.md`.

## 1. Estágios do produto e mínimo necessário

| Prática | S0 · Local / protótipo | S1 · Beta fechado | S2 · Produção inicial | S3 · Crescimento |
|---|---|---|---|---|
| Versionamento | Git local, commits pequenos | Repositório remoto privado (após aprovação), branch protegida | + revisão obrigatória por agente/checklist antes do merge | + revisão humana externa ocasional |
| Qualidade estática | Formatação, lint, tipagem estrita | + varredura de segredos | + análise de dependências | + análise estática de segurança |
| Testes | Unidade das regras de domínio | + integração com Postgres em contêiner; E2E dos fluxos críticos | + acessibilidade automatizada; regressão | + desempenho/carga em ambiente autorizado |
| Ambientes | Local | Local + preview | Local + preview + produção | + staging persistente |
| Implantação | — | Manual a partir do CI | Automática após CI verde, com aprovação para produção | + canário/feature flags graduais |
| Observabilidade | Logs no console | Erros (Sentry ou equivalente) | + uptime externo, alertas, métricas básicas | + painéis, SLOs, tracing |
| Backups | — | Diário automático | Diário + PITR + cópia independente semanal + teste de restauração mensal | + cópias frequentes, região secundária |
| Documentação | `.ia/` + docs | + runbooks mínimos | + runbooks completos (§6) | + pós-incidentes |

## 2. Repositório e convenções
- **Estrutura:** um repositório (monólito modular). Pastas definidas em `docs/04-arquitetura.md` §3.3 (módulos) após a escolha da stack.
- **Branches:** trunk-based — `main` sempre implantável; branches curtas por bloco de entrega; *squash merge*.
- **Commits:** Conventional Commits (`feat:`, `fix:`, `chore:`…), em inglês (a confirmar).
- **Versões:** tags por release de produção (`vYYYY.MM.DD-n` ou SemVer — decidir na fundação); CHANGELOG gerado.
- **Migrações de banco:** sempre versionadas e revisadas; padrão **expand → migrate → contract** (adicionar antes de remover) para manter compatibilidade com a versão anterior do código e permitir rollback da aplicação sem rollback do banco; migração destrutiva só com backup verificado imediatamente antes.
- **Decisões arquiteturais:** registradas em `.ia/decisoes.md` (curtas, com link para a seção do doc que justifica). Sem pasta de ADRs separada enquanto o volume for pequeno.
- **Configuração:** variáveis de ambiente validadas por esquema na inicialização (falha rápida se faltar); *feature flags* simples em tabela/configuração para desligar funcionalidades em incidente.
- **Dependências:** cada nova dependência exige justificativa (o que resolve, alternativa nativa, licença, manutenção, tamanho) registrada no PR; atualizações semanais agrupadas por bot com atraso mínimo de versões novas; scripts de instalação desabilitados por padrão.

## 3. Testes por tipo
| Tipo | Escopo | Estágio |
|---|---|---|
| Unidade | Regras de domínio puras: permissões, estados do produto, rankings, níveis de conta, cálculo de comissão | S0+ |
| Integração | Serviços + Postgres real em contêiner efêmero (nunca banco de produção) | S1+ |
| Interface (E2E) | Fluxos: descobrir/acessar, publicar, moderar, avaliar; em **3 idiomas** para detectar quebras de layout | S1+ |
| Acessibilidade | axe automatizado + roteiro manual por teclado/leitor de tela | S1+ |
| Desempenho | Lighthouse/Web Vitals nas páginas públicas antes de releases; orçamento de JS por página | S2+ |
| Carga | Só em ambiente próprio autorizado, antes de marcos de crescimento (S3) | S3 |
| Restauração | Restaurar backup em ambiente isolado e validar contagens/checksums | S2+ (mensal) |

## 4. Implantação e rollback
- CI: formatação → lint → tipos → unidade → integração → build → E2E → (S2) deploy.
- Produção recebe apenas builds que passaram no CI; deploy de produção exige aprovação manual até S3.
- **Rollback de aplicação:** reimplantar o build anterior (imutável) em minutos; possível porque migrações seguem expand/contract.
- **Rollback de dados:** PITR/backup (§5); ações administrativas destrutivas usam *soft delete* com janela de recuperação de 30 dias.
- **Feature flags** para desligar rapidamente funcionalidades com problema (publicação, avaliações, pagamentos).

## 5. Backups, recuperação e preservação

### 5.1 Objetivos (propostos)
| Dado | RPO | RTO | Observação |
|---|---|---|---|
| Banco (MVP, S2) | ≤ 24 h (PITR do provedor, quando disponível, reduz para minutos) | ≤ 8 h | Catálogo e contas |
| Mídia (imagens) | ≤ 24 h | ≤ 24 h | Reconstruível em parte pelos criadores |
| Banco com transações (V1/V2) | ≤ 15 min (PITR obrigatório) | ≤ 4 h | Pedidos e repasses também existem no provedor de pagamento (fonte de reconciliação) |
| **Arquivos de produtos de terceiros (V2)** | **0 para arquivos confirmados** (só disponibilizados após replicação) | ≤ 24 h | **Requisito crítico antes de ativar hospedagem** |

### 5.2 Estratégia
- **Backups automáticos do provedor** + **cópia lógica independente** (`pg_dump` cifrado) em outro provedor/conta, diária em S2 e retida por 30 dias (+ mensais por 12 meses) [H: ajustar com custos].
- **Teste de restauração** mensal documentado (tempo medido = RTO real).
- **Exportação**: dump completo legível + export de mídia por script; permite migrar de provedor ou recuperar de encerramento de conta.
- **Exclusões acidentais**: soft delete; versionamento no armazenamento de objetos; PITR.
- **Preservação de arquivos de terceiros (pré-requisito da V2):** armazenamento com versionamento e bloqueio contra exclusão (*object lock*/retenção) quando disponível; **segunda cópia em provedor diferente**; checksum SHA-256 registrado no banco e verificado periodicamente (*scrubbing*); arquivo só fica disponível para venda após confirmação das duas cópias; política explícita de retenção após o criador remover o produto (compradores mantêm acesso por prazo definido ⚖).

### 5.3 Indisponibilidade e encerramento de fornecedores
| Cenário | Resposta |
|---|---|
| Provedor da aplicação fora do ar | Página estática de manutenção via DNS/CDN; aguardar ou reimplantar em provedor alternativo a partir do contêiner/build portátil |
| Provedor do banco fora / conta suspensa | Restaurar a cópia independente mais recente em outro provedor (runbook R3) |
| Provedor de e-mail bloqueia envio | Segundo provedor configurável por variável; login por OAuth continua funcionando |
| Encerramento de serviço terceirizado | Manter adaptadores finos (e-mail, armazenamento, pagamentos) para trocar sem reescrever o domínio; acompanhar avisos de descontinuação |
| Perda do domínio | Registro com renovação automática, bloqueio de transferência e 2FA na conta do registrador |

### 5.4 Continuidade dos produtos publicados
- MVP: produtos são links externos; a plataforma preserva a **ficha** e o histórico; link quebrado → aviso ao criador → arquivamento.
- V2: compradores precisam continuar baixando o que compraram mesmo se o criador sair ou a plataforma migrar → preservação (§5.2) e exportação de "biblioteca do comprador".

## 6. Runbooks de emergência (escrever antes do lançamento)
R0 **Acesso de emergência**: cofre de senhas com kit de recuperação (códigos 2FA de domínio, CDN, banco, pagamentos, e-mail) e contato de confiança com instruções seladas — o operador único é ponto único de falha · R1 Site fora do ar · R2 Vazamento de segredo (rotacionar, revogar, auditar) · R3 Restaurar banco em outro provedor · R4 Conta comprometida de admin · R5 Produto malicioso publicado (quarentena, comunicado) · R6 Pico de custo inesperado (§7) · R7 Incidente de dados pessoais (`06-seguranca.md` §7).

## 7. Controle de gastos
- Nenhum serviço pago contratado sem aprovação (D-015).
- Em cada provedor pago: **orçamento mensal com alertas em 50/80/100%**; **limite rígido** (*hard cap*/spend limit) onde existir; preferir provedores com teto configurável.
- Rate limits e cache protegem contra picos de custo por abuso (bots, raspagem).
- Revisão mensal de custos por usuário ativo (indicador em `docs/04-arquitetura.md` §Escalabilidade).
- Detalhes por provedor: `docs/pesquisa/infraestrutura-e-custos.md`.

## 8. Salvaguardas para desenvolvimento assistido por IA
Riscos: duplicação de código, inconsistência arquitetural, dependências desnecessárias, mudanças fora de escopo, testes que "passam" sem testar.
1. **Contexto fixo:** `AGENTS.md` com regras e mapa de fontes únicas; cada bloco começa lendo `.ia/continuidade.md` e o bloco do roadmap.
2. **Escopo por bloco:** a IA só altera arquivos do bloco atual; mudanças fora dele viram proposta.
3. **Fronteiras verificadas por ferramenta:** regra de lint de importações entre módulos (módulo só importa a API pública de outro); verificação no CI.
4. **Um padrão de referência:** o primeiro módulo implementado vira exemplo canônico (estrutura, testes, nomes); novos módulos copiam o padrão.
5. **Sem dependência nova sem justificativa** (§2) e sem "utilitários" duplicados — procurar antes de criar.
6. **Testes primeiro nas regras** de domínio; revisão de que os testes falham sem o código.
7. **Diffs pequenos** e revisão independente (outro agente, sem o raciocínio do autor) antes do merge em áreas sensíveis.
8. **Detecção automatizada** de duplicação e código morto no CI (S2).
9. **Registro de desvios:** qualquer exceção a regra vira decisão ou problema em `.ia/`.

## 9. Infraestrutura por estágio e custos (D-005 em investigação; detalhe em `docs/pesquisa/infraestrutura-e-custos.md` §8–§9)

> Estimativas de planilha, **não** medições. Câmbio: PTAX BCB 14/12/2026, **US$ 1 = R$ 5,7686**. Nada contratado sem aprovação (D-015). Stack aprovada: Django em contêiner (web + worker), Postgres gerenciado, objetos S3-compatíveis, CDN na frente. MVP sem arquivos de terceiros (sem antivírus no worker).

> **Objetivo de economia (D-005):** infraestrutura inicial confiável na faixa de **R$ 50–100/mês** — meta, não teto; não sacrificar segurança, integridade, continuidade ou confiabilidade. As opções da §9.2 (~R$ 300/mês) ficam acima da meta; reinvestigar antes da implementação (ex.: instâncias menores, banco gerenciado mais barato com PITR, avaliar se o beta fechado comporta um degrau menor). Desenvolvimento e prototipagem permanecem **locais**.

### 9.1 Estágio A — desenvolvimento e validação
Docker Compose local; staging opcional com parada automática; serviços gratuitos **somente** sem dados reais de terceiros e sem uso comercial. Fixo ~US$ 1/mês (domínio); variável US$ 0–5.

### 9.2 Estágio B — produção inicial: comparação consolidada (2026-12-15)
| Posição | Cenário | Contas | Total/mês (100 / 1 mil / 10 mil / 100 mil MAU, USD) | Pontos-chave |
|---|---|---|---|---|
| **1ª** | **AWS Lightsail (contêineres + Postgres gerenciado + SES) + Cloudflare Free (DNS/CDN/WAF; R2 para backup independente)** | **2** | 52 / 52 / 57 / 140 | Menos fornecedores; PITR 7 dias; preço por plano previsível; e-mail na mesma conta |
| 2ª | Render (web + worker + Postgres) + Cloudflare + SES | 3 | 52 / 53 / 57 / 146 | Operação mais simples; PITR 3 dias; banda de origem cara acima de ~100 GB |
| 3ª | DigitalOcean App Platform + Managed PG + Cloudflare | 3 | 45 / 45 / 48 / 112 | Sem região na América do Sul; alta disponibilidade só em plano superior |
| 4ª | Linha de base anterior (Fly + Neon + Cloudflare + R2/B2 + Resend + Sentry + uptime) | 5–7 | 41 / 48 / 57 / 110 | Barata, porém contas demais (motivo da rejeição) |
| 5ª | Fly.io + Fly Managed Postgres | 3 | 53 / 54 / 57 / 138 | PITR não publicado |
| 6ª | Railway Pro | 3 | 21 / 21 / 27 / 88 | Teto de gasto real, mas Postgres **sem PITR** |
| 7ª | VPS + Coolify/Kamal | 3 | 32 / 33 / 36 / 99 | Mais barato; patches, banco e recuperação com uma pessoa só |
Descartados: Heroku (sem recursos novos), Koyeb, Northflank, Cloud Run + Cloud SQL, Azure, Hetzner (planos indisponíveis no acesso), VPS gerenciada (fornecedor extra).

**Recomendação desta revisão (para decisão do dono):** 1ª opção **Lightsail + Cloudflare** — fixo ~US$ 51,93 (~R$ 300), variável ~US$ 0,1–5 até 10 mil MAU, ~US$ 140 (~R$ 808) com 100 mil MAU; 2 fornecedores; **backup lógico independente diário no R2 (Cloudflare)**, fora da AWS. Alternativa: **Render + Cloudflare + SES** (fixo ~US$ 51,93; 3 fornecedores) se a simplicidade operacional pesar mais que o número de contas.
Deixa de servir (1ª): necessidade de escalar além de 3 nós de contêiner ou de réplica/HA no banco; versão antiga de Postgres no Lightsail [?]; SES sem saída do sandbox [?]; > ~100 mil MAU (→ estágio C).

### 9.3 Riscos e mitigação
- Conta AWS precisa estar em plano **pago** (o plano gratuito de contas novas encerra a conta após 6 meses) [F].
- No Lightsail, **excluir o banco exclui seus backups** e o plano de 1 GB não cifra em repouso [F] → plano com criptografia, proteção contra exclusão, e o **backup independente diário** como garantia real.
- AWS e Render **não têm teto rígido de gasto** → planos de preço fixo, alertas de orçamento, limites de taxa e cache na Cloudflare.
- Regras de cache de HTML por cookie no plano gratuito da Cloudflare [?] → validar no protótipo técnico (E-F3.2).
- **Observabilidade com 2 fornecedores:** logs e métricas do próprio provedor + alertas por e-mail + verificação de disponibilidade externa simples; serviço dedicado de erros (ex.: Sentry) só como 3º fornecedor opcional e em plano compatível com uso comercial [?].
- Latência para América do Sul com região us-east-1 (~120 ms) aceitável para páginas cacheadas; reavaliar se o público brasileiro dominar.

### 9.4 Estágio C — crescimento
Acima de ~100 mil MAU ou com exigência de SLA: banco com réplica/HA, 2+ instâncias web, observabilidade paga e, se necessário, migração para ECS/RDS (mesma AWS) ou outro provedor via contêiner + dump. Custos de referência na pesquisa (§3, §8.4).

### 9.5 Custos fora da infraestrutura (estimar antes do lançamento — tendem a superar a infra)
Advogado e contador (consulta inicial; políticas em 3 idiomas); representante UE/UK se o GDPR art. 27 se aplicar ⚖; marca (INPI e, se desejado, internacional) e domínios; API de reputação de URL com uso comercial; serviço de tradução automática interna para a moderação (custo por volume + DPA); contador mensal após o CNPJ; **IOF (~3,5%) + spread** sobre faturas em dólar pagas com cartão brasileiro.

## 10. Serviços externos que o dono configura

### 10.1 "Conectar com o GitHub" (D-086)
App do GitHub do próprio VibeGalaxy, gratuito, sem dependência nova. O site não usa chave privada, mas o GitHub exige que o App tenha uma para poder ser instalado (passo 8). Sem as três configurações abaixo, a opção não aparece no site.

1. No GitHub: foto → **Settings** → **Developer settings** → **GitHub Apps** → **New GitHub App**.
2. **GitHub App name:** VibeGalaxy (se o nome estiver ocupado, "VibeGalaxy Beta"). **Homepage URL:** o endereço do site (local: `http://127.0.0.1:8000`).
3. **Redirect URI** (antigo "Callback URL"): `http://127.0.0.1:8000/github/callback/`. Quando o site for ao ar, acrescentar `https://<endereço do site>/github/callback/` (botão "Add redirect URI").
4. Marcar **Expire user authorization tokens** e **Request user authorization (OAuth) during installation**.
5. **Webhook:** desmarcar **Active**.
6. **Permissions → Repository permissions → Metadata:** escolher **Read-only** e nada mais. O GitHub não marca mais sozinho; sem ela a instalação mostra "No repositories" e o site não vê o projeto. Se o App já foi criado sem ela: App settings → Permissions & events → Metadata: Read-only → Save changes, e reinstalar.
7. **Where can this GitHub App be installed?** → **Any account**. Criar.
8. Na página do App: clicar em **Generate a private key** (exigência do GitHub para instalar; baixa um arquivo `.pem` que o site não usa: guardar numa pasta pessoal fora do projeto, nunca no Git; se perder, gerar outra). Copiar o **Client ID**; clicar em **Generate a new client secret** e copiar; o nome curto está no endereço público do App (`github.com/apps/<nome>`).
9. No painel, botão **Guardar chaves do GitHub** (grava no `.env`: `VG_GITHUB_APP_SLUG`, `VG_GITHUB_APP_CLIENT_ID`, `VG_GITHUB_APP_CLIENT_SECRET`). Fechar e abrir o site. O segredo nunca vai para o Git.

O site usa o acesso devolvido pelo GitHub uma única vez (lista os projetos em que o App foi instalado e o papel da pessoa em cada um) e não o guarda.
