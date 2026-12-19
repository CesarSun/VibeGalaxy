# VibeGalaxy — Infraestrutura e custos (comparativo e propostas)

> Pesquisa de FinOps/infraestrutura. Todas as fontes foram **consultadas em 2026-12-14**, salvo indicação. Substitui as seções 2 e 3 da pesquisa anterior `pagamentos-e-infraestrutura.md` (removida em 2026-12-14 para manter fonte única). Arquitetura e decisões ficam em `docs/04-arquitetura.md` e `.ia/decisoes.md`; este arquivo é **insumo**, não decisão.

**Legenda:** [F] verificado em fonte oficial (URL citada) · [H] hipótese/estimativa/conhecimento geral não reverificado · [?] não verificado (falha de acesso ou página omissa — **não significa inexistência**) · ⚖ exige leitura jurídica dos termos.

**Câmbio (PTAX/BCB, boletim de fechamento de 2026-12-14):** **USD 1 = R$ 5,7686** (venda; compra 5,7680) · **EUR 1 = R$ 6,1961** (venda; paridade EUR/USD 1,0741). Fonte: [API PTAX Olinda/BCB](https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/). [F] Valores em BRL não incluem IOF de cartão internacional nem impostos (Vercel e outros somam tributos conforme endereço de cobrança [F]).

---

## 0. Resumo

- **Vercel Hobby é proibido para uso comercial** — Termos, seção 4: *"You shall only use the Services under a Hobby plan for your personal or non-commercial use."* [F] Ao exceder limites, o time Hobby é pausado, espera 30 dias e **não retoma sozinho** [F].
- **Pro da Vercel** inclui US$ 20 de crédito e o "Flat Rate CDN" (1M requisições CDN + 1 TB/mês); faixas de US$ 20/100/300 acima disso; **não cobre distribuição de arquivos/downloads** → downloads sempre pelo R2. [F]
- **Neon Free**: scale-to-zero após 5 min (não desligável), compute suspenso ao esgotar 100 CU-h, restauração só de 6 h. Neon tem região **São Paulo (aws-sa-east-1)** [F]. SLA só no plano Scale [F]. Sem teto global de gasto no pago [F].
- **Hetzner** teve reajustes em 2026 (o último em 15/06/2026, para novos pedidos) e **disponibilidade limitada de instâncias** em 2026; na captura de hoje as páginas de planos exibiam *"This product is currently unavailable"*. [F página/press] → deixa de ser base recomendada para B.
- **AWS App Runner fechado a novos clientes desde 30/04/2026** [F]. Plano gratuito AWS de contas novas **encerra a conta** após 6 meses ou ao fim dos créditos [F].
- **Variante contêiner (Django/Rails, web + worker):** ver §8. Recomendação B: **Fly.io iad + Neon Launch + Cloudflare com cache de HTML anônimo**, fixo ≈ US$ 41 (R$ 237).
- **Comparação consolidada (2026-12-15, §9):** a proposta B multi-fornecedor (5–7 contas) foi rejeitada temporariamente. Sete cenários foram comparados com os mesmos critérios. **1ª opção: AWS Lightsail + Cloudflare** (2 contas, PITR 7 d, SES nativo; fixo ≈ US$ 52 / R$ 300). **2ª opção: Render + Cloudflare + e-mail** (3 contas, PITR 3 d; fixo ≈ US$ 52 / R$ 300).
- Mais baratos, com mais operação: Railway (~US$ 21, sem PITR) e VPS + Coolify/Kamal (~US$ 32). A §9.1 atualiza as hipóteses do MVP: sem arquivos de terceiros, worker de 1 GB.
- **Recomendação (variante Next.js/Vercel):** A ≈ US$ 1–4/mês; B (Vercel Pro + Neon Launch + R2 com réplica em B2 + Resend Pro + worker Fly) ≈ **US$ 53 fixos + US$ 7–45 variáveis** até 10k MAU; C ≈ **US$ 153 fixos + variáveis** (US$ 40 a 2,5 mil conforme escala).

---

## 1. Comparativos

### 1.1 Aplicação (hospedagem Next.js/Node)

| Provedor | Gratuito: uso comercial? | Limites grátis / pausa | Primeiro degrau pago | Região BR | Hard cap / controle | SLA |
|---|---|---|---|---|---|---|
| **Vercel** | **Não** (Hobby = pessoal/não comercial) [F] | 100 GB transf., 1M req CDN, 1M invocações, 4 h CPU ativa, 360 GB-h; excedeu → pausa ≥30 dias [F] | Pro US$ 20 + US$ 20 crédito; invocações US$ 0,60/M; CPU US$ 0,128–0,221/h; memória US$ 0,0106–0,0183/GB-h; seat extra US$ 20 [F] | **gru1** (São Paulo) [F] | Spend Management: orçamento, alertas 50/75/100%, **pausa de produção** (atraso de minutos) [F] | Só Enterprise [?] |
| **Cloudflare Workers (+OpenNext)** | Termos não exigem uso não comercial [H; termos não lidos ?] | 100k req/dia, **10 ms CPU/req** [F]; KV/Hyperdrive dão erro ao exceder [F] | US$ 5/mês: 10M req + 30M ms CPU; US$ 0,30/M req; US$ 0,02/M ms; sem cobrança de egress; assets estáticos grátis [F] | PoPs no BR [H]; execução na borda | **Spending limit opcional** que bloqueia invocações [F] | Business+ [?] |
| **Cloudflare Containers** | Não disponível no Free [F] | — | No Workers Paid: 25 GiB-h mem, 375 vCPU-min, 200 GB-h disco inclusos; egress NA/EU US$ 0,025/GB (1 TB incl.), demais US$ 0,04 (500 GB) [F] | [?] | via Workers spending limit [?] | [?]; status GA [?] |
| **Netlify** | [?] | Free 300 créditos/mês; banda = 20 créditos/GB (≈15 GB); deploy produção = 15 créditos [F]; comportamento ao esgotar [?] | Personal US$ 9 (1.000 créd.); Pro US$ 20 (3.000) [F] | [?] | Hard cap não citado [?] | [?] |
| **Railway** | "testar e apps pequenos" [?] | Free US$ 5/mês; serviços **dormem após 5–10 min** sem tráfego de saída [F] | Hobby US$ 5 (inclui US$ 5); Pro US$ 20; ~US$ 20/vCPU·mês, ~US$ 10/GB RAM·mês; egress US$ 0,05/GB [F] | Regiões não listadas [?] | Cap não listado [F]; limites de uso no painel [?] | Só Enterprise [F] |
| **Render** | **"Do not use them for production"** [F] | Web free dorme após **15 min**; 750 h/mês [F] | Serviço US$ 7 (512 MB), US$ 25 (1 CPU/2 GB); workspace Pro US$ 25; banda 5–25 GB, excedente **US$ 0,15/GB** [F] | [?] | [?] | [?] |
| **Fly.io** | Free = org pessoal, até 3 máquinas [F] | US$ 1 sem cartão; US$ 5/mês com cartão; **acima de US$ 5 vira pay-as-you-go automaticamente** [F] | shared-1x 256 MB US$ 2,19; 512 MB 3,69; 1 GB 6,70 (iad/ewr); egress NA/EU US$ 0,02, AS/AmS US$ 0,04/GB; volume US$ 0,15/GB [F] | **gru** (não é gateway; aceita Managed Postgres) [F] | Não citado [F] | Não citado [F] |
| **DigitalOcean** | App Platform: 3 sites estáticos grátis [F] | 1 GiB transf./site estático [F] | App container US$ 5 (512 MiB, 50 GiB); Droplet 1 GiB US$ 6, 2 GiB US$ 12, 4 GiB US$ 24; backup 20% (semanal) / 30% (diário) [F] | **Nenhuma na América do Sul** [F] | Alertas de billing [H] | [?] |
| **Hetzner Cloud (+Coolify)** | Sem grátis | — | UE: CPX12 (1/2 GB) €9,99 HEL / €11,99 NBG; CPX22 (2/4 GB) €16,99/€19,99; 20 TB tráfego; EUA: CPX11 (2/2 GB) **€17,99**, só 1 TB [F] | Sem BR; UE/EUA/Singapura [F] | **Teto mensal por servidor** (cobrança horária limitada) [F]; tráfego extra €1/TB [F] | [?] |
| **AWS Lightsail** | Plano Free de conta nova: créditos até US$ 200, **conta encerra em 6 meses** [F] | — | US$ 5 (0,5 GB), 7 (1 GB), 12 (2 GB), 24 (4 GB) com 1–4 TB transf.; **São Paulo recebe metade da franquia** [F] | sa-east-1 [F] | AWS Budgets (alerta) [H] | [?] |
| **AWS App Runner / ECS** | — | — | App Runner **fechado a novos clientes desde 30/04/2026**; AWS sugere ECS Express Mode [F] | — | — | — |
| **Google Cloud Run** | Free tier mensal por conta de faturamento [F] | 180k vCPU-s, 360k GiB-s, 2M req (request-based) [F] | US$ 0,000024/vCPU-s, US$ 0,0000025/GiB-s, US$ 0,40/M req (Tier 1); **southamerica-east1 é Tier 2** (mais caro) [F] | São Paulo [F] | Budgets só alertam [H] | [?] |
| **Azure Container Apps** | Grant mensal por assinatura [F] | 180k vCPU-s, 360k GiB-s, 2M req [F] | Preços não renderizaram [?] | Brazil South [H] | [?] | [?] |

Fontes: [Vercel termos](https://vercel.com/legal/terms) · [Vercel Hobby](https://vercel.com/docs/plans/hobby) · [Vercel Pro](https://vercel.com/docs/plans/pro-plan) · [Flat Rate CDN](https://vercel.com/docs/pricing/flat-rate-cdn) · [Vercel fair use](https://vercel.com/docs/limits/fair-use-guidelines) · [Vercel regiões](https://vercel.com/docs/regions) · [Vercel preço regional](https://vercel.com/docs/pricing/regional-pricing) · [Vercel spend](https://vercel.com/docs/spend-management) · [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/) · [Workers limits](https://developers.cloudflare.com/workers/platform/limits/) · [Containers pricing](https://developers.cloudflare.com/containers/pricing/) · [Netlify](https://www.netlify.com/pricing/) · [Railway](https://railway.com/pricing) · [Render](https://render.com/pricing) · [Render free](https://render.com/docs/free) · [Fly pricing](https://docs.fly.io/about/pricing) · [Fly regiões](https://docs.fly.io/reference/regions) · [DO App Platform](https://www.digitalocean.com/pricing/app-platform) · [DO Droplets](https://www.digitalocean.com/pricing/droplets) · [Hetzner Regular Performance](https://www.hetzner.com/cloud/regular-performance/) · [Hetzner reajuste](https://www.hetzner.com/pressroom/standardization-and-price-adjustment-of-our-server-products/) · [AWS Free](https://aws.amazon.com/free/) · [Lightsail](https://aws.amazon.com/lightsail/pricing/) · [App Runner availability change](https://docs.aws.amazon.com/apprunner/latest/dg/apprunner-availability-change.html) · [Cloud Run](https://cloud.google.com/run/pricing) · [Azure Container Apps](https://azure.microsoft.com/en-us/pricing/details/container-apps/).

**Notas:** Cloudflare Workers Free tem 10 ms de CPU/req — SSR de Next.js provavelmente excede [H]; o Paid permite até 5 min [F]. Worker até 64 MiB descompactado e 128 MB de memória [F]. Vercel não recomenda proxy reverso (ex.: Cloudflare laranja) na frente do projeto [F, `docs/regions`→reverse-proxy].

### 1.2 Postgres

| Serviço | Grátis: uso comercial / pausa | Backup / PITR grátis→pago | Preço pago | Região SP | Hard cap | SLA |
|---|---|---|---|---|---|---|
| **Neon** | Termos não restringem [F: ausência no texto]; "protótipos, side projects" [F]; **scale-to-zero 5 min**; compute suspenso ao esgotar 100 CU-h [F]; regra de exclusão por inatividade não encontrada [?] | Free: histórico 6 h (1 GB), 1 snapshot [F]. Pago: instant restore US$ 0,20/GB-mês; snapshots agendados US$ 0,09/GB-mês [F]; janela máx. Launch 7 d / Scale 30 d [?] | Launch US$ 0,106/CU-h; Scale 0,222; armazenamento US$ 0,35/GB-mês; egress 500 GB/projeto e depois US$ 0,09/GB; sem mínimo [F] | **aws-sa-east-1** [F] | Não há teto global; alertas 80/100%; limite de autoscaling; limites de consumo via API suspendem projeto [F] | **Só Scale** [F] |
| **Supabase** | **Pausa após 1 semana inativo**; 2 projetos [F]; restauração após pausa [?] | Pro: backup diário 7 d; **PITR US$ 100/mês por 7 dias** [F] | Pro US$ 25 (8 GB disco, 250 GB egress, US$ 10 compute = Micro 1 GB); Small US$ 15, Medium US$ 60 [F] | sa-east-1 [H] | **Spend cap ligado por padrão no Pro** [F] | Só Enterprise [F] |
| **Prisma Postgres** | "Free forever for production apps within its limits" [F]; bloqueia queries ao fim de 200k ops (24 h de carência) [F] | Free: sem backup, PITR 12 h; Starter: diário 7 d, PITR 24 h; Pro: PITR 7 d; Business: 30 d [F] | Starter US$ 10 (1M ops, 10 GB); Pro US$ 49; Business US$ 129 [F] | [?] | **Spend limit bloqueia queries a 100%** [F] | [?] |
| **Railway PG** | ver app | [?] | Uso: RAM/CPU + volume US$ 0,15/GB [F] | [?] | [?] | Enterprise [F] |
| **Render PG** | **Free expira em 30 dias; apagado após +14 dias** [F] | PITR 3 d (Hobby) / 7 d (Pro) [F] | US$ 6 (256 MB), 19 (1 GB), 40 (2 GB); disco US$ 0,30/GB [F] | [?] | [?] | [?] |
| **DO Managed PG** | — | Retenção/PITR não exibidos [?] | US$ 15,15 (1 GiB/1 vCPU); disco US$ 0,215/GiB; preço de standby [?] [F] | Não (sem região AmS) [F] | Alertas [H] | [?] |
| **Fly Managed Postgres** | Free só plano Developer US$ 4 [F] | [?] | Developer US$ 4; Basic US$ 38 + US$ 0,28/GB [F] | gru [F] | Não citado [F] | [?] |
| **AWS RDS / Aurora Serverless v2** | Créditos de conta nova [F] | Backups automáticos/PITR até 35 d [H] | [?] (tabela não consultada) | sa-east-1 [H] | Budgets (alerta) [H] | 99,95% Multi-AZ [H] |
| **Lightsail DB** | — | [?] | US$ 15 padrão / **US$ 30 HA** (1 GB) [F]; motor PG [H] | [?] | — | [?] |
| **Google Cloud SQL** | — | [?] | Tabela truncada no acesso [?] | São Paulo [H] | Alertas [H] | [?] |
| **Crunchy Bridge** | Trial com hobby-0 "abaixo do mínimo de US$ 5" [F] | PITR [H] | Preços não exibidos sem configurar [?] | AWS/Azure/GCP [F]; SP [?] | [?] | [?] |
| **Self-host no VPS** | — | Você opera (pgBackRest/WAL-G) [H] | Custo do VPS | Depende | — | Nenhum |

Fontes: [Neon pricing](https://neon.com/pricing) · [Neon plans](https://neon.com/docs/introduction/plans) · [Neon regiões](https://neon.com/docs/introduction/regions) · [Neon termos](https://neon.com/terms-of-service) · [Supabase pricing](https://supabase.com/pricing) · [Supabase billing FAQ](https://supabase.com/docs/guides/platform/billing-faq) · [Prisma](https://www.prisma.io/pricing) · [DO DB](https://www.digitalocean.com/pricing/managed-databases) · [Crunchy calculator](https://www.crunchydata.com/pricing/calculator) · [Cloud SQL](https://cloud.google.com/sql/pricing).

### 1.3 Armazenamento de objetos (imagens agora; arquivos de terceiros depois)

| Serviço | Armazenamento | Egress | Grátis | Versionamento / Object Lock |
|---|---|---|---|---|
| **Cloudflare R2** | US$ 0,015 → **US$ 0,0185/GB-mês** (novas assinaturas a partir de 01/01/2027; antigas migram em 15/03/2027); IA US$ 0,01 (mín. 30 d) [F] | **Grátis** [F] | 10 GB, 1M classe A, 10M classe B/mês [F] | **Bucket locks** (retenção por prefixo, por prazo ou indefinida) [F]; versionamento [?] |
| **Backblaze B2** | US$ 6,95/TB-mês, sem duração mínima [F] | Grátis até 3× o armazenado; depois US$ 0,01/GB; grátis via CDNs parceiras [F] | 10 GB [F] | Object Lock [H — não aparece na página de preços] |
| **AWS S3** | ~US$ 0,023/GB [H — tabela não renderizou] | 100 GB/mês grátis agregados [F]; depois ~US$ 0,09/GB [H] | créditos de conta nova [F] | Versionamento + Object Lock [H] |
| **Hetzner Object Storage** | **€6,49/mês** inclui 1 TB + 1 TB egress; excedente ≈ €6,5/TB armazenado e €1/TB egress [F] | ver ao lado | — | **Versionamento e Object Lock** [F]; só UE (FSN1/HEL1/NBG1) [F] |
| **DO Spaces** | US$ 5 inclui 250 GiB + 1 TiB; extra US$ 0,02/GiB e US$ 0,01/GiB [F] | ver ao lado | — | Não citado [?] |
| **Supabase Storage** | 100 GB no Pro; US$ 0,0213/GB [F] | 250 GB no Pro; US$ 0,09/GB (cache US$ 0,03) [F] | 1 GB [F] | [?] |
| **Lightsail Object Storage** | US$ 1 (5 GB/25 GB), 3 (100/250), 5 (250/500) [F] | SP: excedente US$ 0,15/GB [F] | — | [?] |

Fontes: [R2 pricing](https://developers.cloudflare.com/r2/pricing/) · [R2 bucket locks](https://developers.cloudflare.com/r2/buckets/bucket-locks/) · [B2](https://www.backblaze.com/cloud-storage/pricing) · [S3](https://aws.amazon.com/s3/pricing/) · [Hetzner Object Storage](https://www.hetzner.com/storage/object-storage/) · [DO Spaces](https://www.digitalocean.com/pricing/spaces-object-storage) · [Supabase](https://supabase.com/pricing) · [Lightsail](https://aws.amazon.com/lightsail/pricing/).

**Preservação de arquivos de terceiros [H]:** primário no R2 (egress zero) com bucket lock por prefixo `products/`; **cópia em outro provedor** (B2 ou Hetzner Object Storage, ambos com Object Lock) para proteger contra exclusão acidental, conta comprometida ou suspensão do provedor; hash SHA-256 registrado no Postgres e verificação periódica.

### 1.4 E-mail transacional

| Serviço | Grátis | Uso comercial no grátis | Pago | Retenção de logs |
|---|---|---|---|---|
| **Resend** | 3.000/mês, **100/dia**, 3 domínios [F] | Página omissa [?] | Pro US$ 20 (50k) / US$ 35 (100k), sem limite diário; excedente US$ 0,90/1k; Scale US$ 90+ (100k–2,5M); IP dedicado US$ 30 (Scale) [F] | 30 d no Free [F] |
| **Postmark** | 100/mês, sem excedente [F] | [?] | Basic US$ 15 (10k; US$ 1,80/1k); Pro US$ 16,50 (US$ 1,30/1k); Platform US$ 18 (US$ 1,20/1k) [F] | 45 d (até 365 d) [F] |
| **Amazon SES** | Só créditos de conta nova [F] | Sim (pago) | **US$ 0,10/1.000** + US$ 0,12/GB de anexo; IP dedicado US$ 24,95 [F] | [?] |
| **Brevo** | Limites diário/mensal e marca Brevo [F]; números exatos [?] | Resumo indica permitido [?] | [?] | [?] |
| **Mailgun** | 3.000/mês, **100/dia**, 1 domínio, logs de 1 dia [F] | [?] | Basic US$ 15 (10k; US$ 1,80/1k); Foundation US$ 35 (50k; US$ 1,30/1k) [F] | 1–5 d [F] |

Fontes: [Resend](https://resend.com/pricing) · [Postmark](https://postmarkapp.com/pricing) · [SES](https://aws.amazon.com/ses/pricing/) · [Brevo](https://www.brevo.com/pricing/) · [Mailgun](https://www.mailgun.com/pricing/).

### 1.5 Monitoramento e erros

| Serviço | Grátis | Uso comercial no grátis | Pago | Controle de gasto |
|---|---|---|---|---|
| **Sentry** | Developer: 1 usuário, 5k erros, 5M spans, 5 GB logs, 30 d [F] | Omisso [?] | Team US$ 29 (US$ 26 anual), 50k erros, 90 d [F] | Teto de gasto e notificações só Team+ [F] |
| **Better Stack** | 10 monitores, 1 status page, 3 GB logs (3 d) [F] | **"Free for personal use"** → não usar comercialmente [F] | Telemetria Nano a partir de US$ 25–45; +50 monitores US$ 21–25 [F] | [?] |
| **Grafana Cloud** | 10k séries, 50 GB logs/traces, 14 d, 3 usuários, 100k testes sintéticos [F] | [?]; regra de inatividade [?] | Pro US$ 19 + uso [F] | [?] |
| **Axiom** | Personal: 500 GB ingest, 25 GB armazenamento, 30 d [F] | Omisso [?] | Cloud US$ 25 + uso (1 TB incluso) [F] | [?] |
| **UptimeRobot** | 50 monitores, intervalo 5 min [F] | **Permitido**: "available for any use, including commercial" [F] | Solo US$ 9; Team US$ 35 (anual) [F] | — |

Fontes: [Sentry](https://sentry.io/pricing/) · [Better Stack](https://betterstack.com/pricing) · [Grafana](https://grafana.com/pricing/) · [Axiom](https://axiom.co/pricing) · [UptimeRobot pricing](https://uptimerobot.com/pricing/) · [UptimeRobot termos](https://uptimerobot.com/terms/).

### 1.6 Domínios, DNS e proteção

| Item | Preço .com (registro/renovação) | Observações |
|---|---|---|
| **Cloudflare Registrar** | US$ 11,17 / 11,17 (a custo) [F secundária: agregador cfdomainpricing.com; não é página oficial] | Exige DNS na Cloudflare [H]; .app US$ 8,20→14,20; .dev 8,20→12,20 |
| **Porkbun** | US$ 11,81 / 11,81, privacidade WHOIS grátis [F] | .app 8,75→14,93; .io 28,12→51,80 |
| **Namecheap** | [? HTTP 403 no acesso] | — |
| **Vercel Pro** | 1 domínio grátis no 1º ano em 16 TLDs (.app, .dev, .co…; **não .com**) [F] | Renova a preço padrão |
| **Cloudflare (plano Free)** | DNS, CDN, **DDoS sem limite de volume**, WAF com "Free Managed Ruleset", 70 regras [F] | Pro US$ 20 (anual) / US$ 25 (mensal) [F] |
| **Vercel firewall** | DDoS mitigation em todos os planos; Attack Mode; WAF custom rules: 3 (Hobby) / 40 (Pro) [F] | WAF rate limiting US$ 0,50–0,80/M req [F] |

Fontes: [Porkbun](https://porkbun.com/products/domains) · [cfdomainpricing](https://cfdomainpricing.com/) · [Cloudflare plans (network/CDN)](https://www.cloudflare.com/plans/network-cdn.md) · [Vercel Hobby](https://vercel.com/docs/plans/hobby).

### 1.7 Latência e regiões [H]

Público internacional (inglês principal, depois pt-BR/es) → **centro de gravidade em US-East (Virgínia)**: RTT típico ~10–40 ms na América do Norte, ~80–100 ms para a Europa Ocidental e ~110–140 ms para o Brasil [H, valores de referência, não medidos]. Hospedar em São Paulo favorece BR e penaliza Europa (~190–230 ms) [H]. Regra: **app e banco na mesma região** (Vercel recomenda isso [F]); conteúdo estático/imagens via CDN global.

---

## 2. Armadilhas

**Planos gratuitos não comerciais ou impróprios para produção**
1. **Vercel Hobby**: só uso pessoal/não comercial [F]. Termos não definem "comercial" ⚖ — um staging de produto comercial já é arriscado.
2. **Better Stack Free**: "Free for personal use" [F].
3. **Render Free**: "Do not use them for production" [F]; Postgres free **apagado** após 30 + 14 dias [F].
4. Não confirmados (tratar como [?] até ler termos): Resend, Sentry, Grafana, Axiom, Netlify, Supabase, Brevo, Mailgun.

**Pausas por inatividade ou por limite**
5. Supabase Free pausa após 1 semana [F]; Railway Free dorme em 5–10 min [F]; Render Free em 15 min [F]; Neon Free escala a zero em 5 min (cold start) e suspende compute ao esgotar 100 CU-h [F].
6. Vercel Hobby pausado ao exceder: 30 dias e reativação manual [F]. Prisma Free bloqueia queries ao fim de 200k ops [F].
7. Limites diários de e-mail (Resend/Mailgun 100/dia) bloqueiam redefinição de senha num pico [F].
8. **Hetzner**: capacidade limitada em 2026 e páginas de planos "currently unavailable" na captura [F página]; incidente específico não aparece no status hoje [F] → disponibilidade incerta para escalar/recriar servidor em incidente [H].
9. **AWS Free plan**: conta **encerra** após 6 meses ou ao fim dos créditos [F] → nunca hospedar dados reais nele.

**Cobranças surpresa**
10. Vercel: Flat Rate CDN sobe de faixa no ciclo seguinte (US$ 20/100/300) [F]; downloads em massa estão **fora** do Flat Rate [F]; Image Optimization (US$ 0,05/1k transformações) [F]; seats de Developer adicionados automaticamente por commits ("Auto Approval", US$ 20 cada) [F]; armazenamento continua cobrando com o projeto pausado [F].
11. Egress: Render US$ 0,15/GB, Railway 0,05, Neon 0,09 após 500 GB, Supabase 0,09, S3 ~0,09 [F/H]. Arquivos devem sair do R2.
12. R2: operações classe A (US$ 4,50/M) com muitas escritas pequenas; reajuste para US$ 0,0185 em 2027 [F].
13. Supabase PITR = US$ 100/mês por 7 dias [F]. Neon: instant restore cobrado por GB de histórico; branches arquivados cobrados igual [F].
14. Cloud Run em São Paulo = Tier 2 (mais caro) [F]; Lightsail SP com metade da franquia [F].
15. Logs: Workers Logs entram no preço de Observability a partir de 01/12/2026 [F]; Vercel Drains só no Pro [F].
16. Hetzner: tráfego excedente €1/TB na UE/EUA, **€7,40/TB em Singapura** [F]; nos EUA só 1–5 TB inclusos [F].

**Sem hard cap**
17. Neon pago, Fly.io (free vira PAYG sozinho), Railway, AWS, GCP: só alertas [F/H]. Vercel e Workers têm pausa/bloqueio configurável, mas com atraso (Vercel: "vários minutos") [F].
18. AWS App Runner fechado a novos clientes [F]; DO App Platform dev DB sem backup e apagado com o app [F].

---

## 3. Propostas

Premissa comum: **downloads e imagens sempre pelo R2** (subdomínio próprio na Cloudflare, URL assinada para arquivos privados); arquivos de produtos com bucket lock + cópia diária em B2; `pg_dump` diário cifrado fora do provedor do banco; DNS na Cloudflare (registro "DNS only" para o app na Vercel [H]); Turnstile nos formulários.

### Proposta A — desenvolvimento e validação (pré-lançamento, sem receita)

| Componente | Escolha | Uso do grátis justificado | Custo |
|---|---|---|---|
| Dev local | Docker Postgres + app local | — | 0 |
| Staging/preview | **Fly.io** (1 máquina 512 MB auto-stop, iad) **ou** Cloudflare Workers Free | Fly Free sem cláusula não comercial encontrada [?]; **Vercel Hobby descartado** (termos) | 0–3 (Fly acima de US$ 5 vira PAYG) |
| Banco | Neon Free (branch dev/staging) | Termos não restringem [F]; sem dados reais | 0 |
| Objetos | R2 (10 GB grátis) | Cloudflare comercial [H] | 0 |
| E-mail | Resend Free (100/dia) | dev apenas | 0 |
| Erros/uptime | Sentry Developer; UptimeRobot Free (comercial permitido [F]) | — | 0 |
| Domínio | .com na Cloudflare/Porkbun | — | ~0,93/mês (11,17/ano) |
| **Total** | | | **Fixo ≈ US$ 0,93 (R$ 5,37); variável US$ 0–3 (R$ 0–17)** |

- **Hipóteses:** só equipe e testadores convidados; nenhum arquivo de terceiro real hospedado; nenhuma cobrança.
- **RPO/RTO:** banco 6 h (histórico Neon Free) / horas; aceitável porque não há dados reais.
- **Riscos:** cold start; limites de free; mudança de termos. **Esforço:** baixo.
- **Migração para B:** mesma stack (Next.js + Postgres + R2), troca apenas de planos: Neon Free→Launch (mesmo projeto), Vercel Pro criado no lançamento, Resend Free→Pro.

### Proposta B — produção comercial inicial (recomendada)

| Componente | Escolha | Fixo (USD) | Variável |
|---|---|---|---|
| App | **Vercel Pro**, região **iad1** (US-East) | 20 (inclui US$ 20 de crédito + 1M req/1 TB CDN) | Uso acima do crédito; faixa CDN |
| Banco | **Neon Launch**, aws-us-east-1, autoscaling 0,25–2 CU, instant restore 7 d | 0 (sem mínimo) | US$ 0,106/CU-h + 0,35/GB + 0,20/GB de histórico |
| Objetos | R2 (primário, bucket lock) + **B2** (cópia diária) | 0 | US$ 0,0185/GB + 6,95/TB |
| Jobs/ClamAV/backups | Fly.io, 1 máquina 2 GB em iad (pg-boss/cron, `pg_dump`, réplica R2→B2) | ~12 [H; 1 GB = 6,70 F] | — |
| E-mail | **Resend Pro** (sem limite diário) | 20 | US$ 0,90/1k acima de 50k |
| Erros/uptime | Sentry Developer → Team; UptimeRobot Free | 0 | Team US$ 29 quando >5k erros |
| DNS/WAF | Cloudflare Free + Turnstile | 0 | — |
| Domínio | .com | 0,93 | — |
| **Total fixo** | | **≈ US$ 53 (R$ 305)** | ver §5 |

- **RPO/RTO viáveis [H]:** banco RPO de minutos (instant restore Neon) e 24 h em desastre do provedor (dump externo); objetos RPO 24 h para a cópia externa, zero para exclusão acidental de itens com bucket lock; **RTO 2–8 h** (redeploy + restauração de branch/dump).
- **Riscos:** Vercel sem SLA neste plano [?]; Neon sem SLA no Launch [F]; um único operador; latência ~120 ms para o Brasil [H].
- **Esforço operacional:** baixo/médio (testar restauração mensalmente; revisar alertas).
- **Alternativa B′ (mais barata em escala, mais operação):** Cloudflare Workers Paid (US$ 5) + OpenNext + Hyperdrive→Neon; tem *spending limit* real [F], mas compatibilidade do Next.js via OpenNext deve ser validada [H]. VPS (Hetzner/DO) não recomendado agora: disponibilidade da Hetzner instável em 2026 [F], DO sem região AmS [F] e backup/segurança passam a ser responsabilidade do dono.
- **Migração para C:** troca de plano Neon (Launch→Scale, mesmo endpoint), réplica de leitura, Cloudflare Pro, logs externos; app permanece.

### Proposta C — produção em crescimento

| Componente | Escolha | Fixo (USD) |
|---|---|---|
| App | Vercel Pro (+ faixa Flat Rate CDN conforme uso); avaliar migração para Workers ou containers (Fly/Cloud Run) acima de ~500k MAU | 20 |
| Banco | **Neon Scale** (SLA [F]), compute sem scale-to-zero, réplica de leitura, histórico 14–30 d [?] | variável |
| Objetos | R2 + B2 com **Object Lock** (replicação horária/por evento) | variável |
| E-mail | **Amazon SES** (US$ 0,10/1k) acima de ~50k/mês; Resend Pro até lá | 20 (Resend) |
| Borda | **Cloudflare Pro** (WAF, regras) | 25 |
| Observabilidade | Sentry Team; Axiom Cloud (logs via Vercel Drains); UptimeRobot Solo (1 min, status page) | 29 + 25 + 9 |
| Workers | 2 máquinas Fly 2 GB (redundância de jobs) | ~24 [H] |
| Domínio | .com | 0,93 |
| **Total fixo** | | **≈ US$ 153 (R$ 882)** |

- **RPO/RTO [H]:** banco RPO minutos (PITR) e ≤6 h em desastre do provedor (dump a cada 6 h); objetos RPO ≤1 h; **RTO 1–2 h** com runbook testado.
- **Riscos:** custo de compute do Neon cresce linearmente; CDN da Vercel em faixas; dependência de dois fornecedores principais.
- **Esforço:** médio (runbooks, testes de DR trimestrais, revisão mensal de custos).
- **Caminho seguinte:** Postgres dedicado com HA (RDS Multi-AZ, Crunchy Bridge [?]) ou reservas; app em containers multi-região; busca dedicada (Meilisearch/Typesense).

---

## 4. Controle de gastos por provedor

| Provedor | Mecanismo | Hard cap? | Recomendação |
|---|---|---|---|
| Vercel Pro | Spend Management: orçamentos por time/projeto/produto; alertas 50/75/100% (e-mail/web/SMS); webhook; **pausa de produção**; padrão de US$ 200 [F] | Sim, com atraso de minutos; não cobre seats/add-ons/armazenamento [F] | Orçamento de time em US$ 60 (B) com pausa **desligada** no início e webhook → alerta; desligar Auto Approval de seats; desabilitar Image Optimization da Vercel (imagens já otimizadas no R2) |
| Cloudflare Workers | Spending limit opcional bloqueia invocações (exclui assinatura) [F] | Sim (Workers) | Ativar se adotar B′ |
| Cloudflare R2 | [?] alertas de uso | Não verificado [?] | Monitorar ops classe A; lifecycle para temporários |
| Neon | Alertas 80/100%; limite de autoscaling por compute; limites de consumo via API suspendem projeto [F] | Parcial | Máx. 2 CU no B; alerta em US$ 40 |
| Supabase | Spend cap ligado por padrão no Pro [F] | Sim | — |
| Prisma Postgres | Spend limit bloqueia queries a 100% [F] | Sim (derruba o app) | — |
| Fly.io | Não citado; Free vira PAYG [F] | Não [F] | Limitar máquinas por app; revisar fatura semanal |
| Railway / Render | Não citado na página [F/?] | [?] | — |
| AWS (SES, S3) | AWS Budgets + alertas; Free plan não ultrapassa créditos [F] | Não no plano pago [H] | Budget de US$ 10 com alerta; limite de envio no app |
| GCP / Azure | Budgets/alertas [H] | Não [H] | — |
| Hetzner | Teto mensal por servidor [F] | Por servidor | — |
| Sentry | Teto de gasto (Team+) [F]; Free descarta acima da cota [H] | Sim (Team) | Definir teto = US$ 0 de excedente |
| Resend / Postmark | Cotas de plano; Postmark free sem excedente [F] | Parcial | Rate limit no app para e-mail |

**Regra geral [H]:** um orçamento consolidado (planilha mensal) com limite de alerta em 120% do previsto; kill switch de upload (feature flag) para conter abuso; Turnstile + rate limiting no upload e no download assinado.

---

## 5. Estimativas por escala (B e C) — **modelo de planilha, não resultado de teste** [H]

**Hipóteses por MAU:** 8 páginas vistas/mês; 2 invocações de função por página (resto servido por cache/ISR); 20 ms de CPU ativa e 150 ms × 1 GB por invocação; 8 requisições CDN Vercel por página; 250 KB/página pela Vercel; imagens 600 KB/página pelo R2/Cloudflare (egress zero; 10% das leituras chegam ao R2); 3 e-mails/MAU; anúncios = 50 / 300 / 3k / 30k / 200k; 17 MB por anúncio (2 MB de imagens + 30% com arquivo de 50 MB); banco 0,3 / 1 / 5 / 30 / 150 GB; dumps diários (30% do banco) retidos 30 dias.

| Métrica derivada | 100 | 1k | 10k | 100k | 1M |
|---|---|---|---|---|---|
| Páginas vistas | 800 | 8k | 80k | 800k | 8M |
| Invocações | 1,6k | 16k | 160k | 1,6M | 16M |
| Req. CDN Vercel | 6,4k | 64k | 640k | 6,4M (faixa US$ 20) | 64M (faixa US$ 300) |
| Transferência Vercel | 0,2 GB | 2 GB | 20 GB | 200 GB | 2 TB |
| Objetos (R2 + dumps) | ~1 GB | ~5 GB | ~96 GB | ~840 GB | ~4,75 TB |
| E-mails | 300 | 3k | 30k | 300k | 3M |

**B (USD/mês):**

| Item | 100 | 1k | 10k | 100k | 1M |
|---|---|---|---|---|---|
| Fixos (Vercel 20, Resend 20, worker 12, domínio 0,93) | 53 | 53 | 53 | 45* | 45* |
| Vercel faixa CDN + excedente | 0 | 0 | 0 | 20 | 308 |
| Neon Launch (compute + storage + histórico) | 6,5 | 13,5 | 41 | 169 | 532 |
| R2 + B2 | 0 | 0 | 2,3 | 21 | 121 |
| E-mail extra (SES a partir de 100k) | 0 | 0 | 0 | 30 | 300 |
| Sentry Team / Uptime / worker extra | 0 | 0 | 0 | 29 + 12 | 80 + 9 + 38 |
| **Total USD** | **≈ 60** | **≈ 67** | **≈ 96** | **≈ 326** | **≈ 1.433** |
| **Total BRL** | **≈ 344** | **≈ 384** | **≈ 556** | **≈ 1.881** | **≈ 8.266** |

\* Em 100k+ o Resend Pro (US$ 20) é substituído por SES; o worker passa a 2 máquinas (+US$ 12 na linha de baixo). A 1M MAU a proposta B já está fora do desenho — migrar para C.

**C (USD/mês):**

| Item | 100 | 1k | 10k | 100k | 1M |
|---|---|---|---|---|---|
| Fixos (§3 C) | 153 | 153 | 153 | 133** | 133** |
| Neon Scale (sem scale-to-zero, réplica a partir de 10k) | 40 | 41 | 124 | 503 | 1.704 |
| Vercel faixa CDN + excedente | 0 | 0 | 0 | 20 | 308 |
| R2 + B2 | 0 | 0 | 2,3 | 21 | 121 |
| SES | 0 | 0 | 0 | 30 | 300 |
| Excedentes Sentry / workers | 0 | 0 | 0 | 0 | 100 |
| **Total USD** | **≈ 193** | **≈ 194** | **≈ 279** | **≈ 707** | **≈ 2.666** |
| **Total BRL** | **≈ 1.114** | **≈ 1.119** | **≈ 1.611** | **≈ 4.078** | **≈ 15.379** |

\*\* Sem Resend (só SES).

**Sensibilidade [H]:** (1) requisições CDN/página: com 4 em vez de 8, a 1M MAU a faixa cai de US$ 300 para US$ 100. (2) Neon domina o custo: dimensionamento real de CU só com teste de carga. (3) App em Workers (B′) a 1M MAU ≈ US$ 5 + 1,8 (req) + 5,8 (CPU) ≈ US$ 13 vs. ~US$ 328 na Vercel — economia relevante, com custo de engenharia. (4) Downloads de arquivos não alteram o custo de egress (R2), mas aumentam operações classe B e o risco de abuso.

---

## 6. Correções à pesquisa anterior (`pagamentos-e-infraestrutura.md` §2–3)

| Afirmação anterior | Situação agora |
|---|---|
| Vercel Hobby não comercial "[? não confirmado]" | **Confirmado** [F] — Termos §4 |
| Pro "CDN flat rate" | Inclui só 1M req + 1 TB; faixas US$ 20/100/300; downloads fora do escopo [F] |
| Neon suspende após 5 min | Correto; acrescentar restauração de 6 h, 5 GB egress/projeto, suspensão ao fim de 100 CU-h; sem hard cap no pago [F] |
| Regiões SP de Vercel/Neon/Fly [?] | **Todas existem**: gru1, aws-sa-east-1, gru (Fly sem gateway) [F] |
| Hetzner CPX12 "€9,99–11,99" | Diferença é por local (HEL vs NBG), não faixa; reajuste de 15/06/2026; disponibilidade limitada em 2026 [F] |
| Fly "US$ 5 de uso no Free" | Correto com cartão; sem cartão US$ 1; excedente vira PAYG automático [F] |
| Render PG free | Expira em 30 dias e é apagado após +14 [F] |
| Stack S2 (Hetzner+Coolify) como opção equivalente | Rebaixada a alternativa por disponibilidade, ausência de região AmS e carga operacional [H] |

---

## 7. Limitações e itens [?]

- **Termos de uso comercial do plano gratuito** não verificados: Resend, Sentry, Grafana, Axiom, Netlify, Supabase, Brevo, Mailgun, Fly, Railway, Cloudflare (provável permissão [H]).
- **Retenção/exclusão de contas inativas**: Neon (nenhuma cláusula encontrada na página acessada; o *Master Cloud Services Agreement* da Databricks não foi lido), Supabase (prazo para restaurar projeto pausado), Grafana (stacks inativos).
- **Preços não renderizados**: S3 (armazenamento/PUT/egress), Cloud SQL, RDS/Aurora, Azure Container Apps, Crunchy Bridge, Brevo; Namecheap (HTTP 403).
- **SLAs**: Vercel Pro, Fly, Cloudflare, DO, Hetzner não verificados.
- Versionamento no R2; Object Lock no B2 (conhecido [H], ausente da página de preços); versionamento no DO Spaces.
- Janela máxima de histórico/PITR do Neon Launch (7 d) e Scale (30 d) [?]; preço da máquina Fly de 2 GB [?] (estimado em ~US$ 12).
- Status atual da capacidade da Hetzner (o status oficial de hoje não mostra incidente aberto; páginas de planos exibiam "unavailable").
- Status GA do Cloudflare Containers; compatibilidade do Next.js da versão escolhida com OpenNext em Workers.
- Latências são referências gerais [H]; medir com testes sintéticos (Grafana/UptimeRobot) antes de decidir a região.
- Custos excluem: impostos/IOF, horas de trabalho, gateways de pagamento, varredura de malware comercial, busca dedicada.

---

## 8. Variante contêiner (Django/Rails)

Arquitetura avaliada: **uma imagem**, dois processos — `web` (gunicorn/puma) e `worker` (jobs em Postgres, ex.: django-q2/Procrastinate/Solid Queue; sem Redis) — com Postgres gerenciado (Neon), objetos S3-compatíveis (R2 + cópia B2) e **Cloudflare na frente com cache de HTML anônimo** (Cache Rules ignorando cache quando houver cookie de sessão [H; regra por cookie no plano Free não verificada ?]). Diferente da Vercel, proxy Cloudflare na frente do contêiner é o arranjo normal [H]. Fontes consultadas em 2026-12-14; mesma PTAX (USD 5,7686; EUR 6,1961).

### 8.1 Plataformas para web + worker

| Plataforma | Uso comercial | Pausa por inatividade | Teto/alerta de gasto | SLA | Região | Web + worker (porte S) |
|---|---|---|---|---|---|---|
| **Fly.io** | Sim nos planos pagos [H]; Free = org pessoal, 3 máquinas [F] | Não, se `auto_stop` desligado (é configurável) [H]; parada cobra US$ 0,15/GB de rootfs [F] | **Sem hard cap**; Free vira PAYG sozinho [F] | Não citado [F]; suporte Standard US$ 29, Premium US$ 199 [F] | iad (mais barato) e **gru** (preço regional não exibido ?) [F] | shared-1x 1 GB **US$ 6,70** + shared-2x 2 GB **US$ 13,39** = **US$ 20,09** (iad) [F] |
| **Render** (instâncias pagas) | Sim no pago [H]; Free: "Do not use them for production" e workers **não** têm Free [F] | Pagas não dormem [H]; Free dorme em 15 min [F] | Não citado [?] | [?] | Oregon/Ohio/Virgínia/Frankfurt/Singapura [H]; sem BR [H] | Web 512 MB **US$ 7** + worker 2 GB/1 CPU **US$ 25** = **US$ 32**; workspace Hobby US$ 0 (5 GB banda) ou Pro US$ 25 (25 GB); banda extra **US$ 0,15/GB** [F] |
| **DigitalOcean App Platform** | Sim [H] | Não (serviços cobrados continuamente) [F] | Alertas de billing [H]; sem hard cap [H] | [?] | NYC, ATL, RIC, SFO, TOR, AMS, LON, FRA, SGP, BLR, SYD, MKC; **nenhuma na América do Sul** [F] | 1 vCPU/1 GiB **US$ 12** + 1 vCPU/2 GiB **US$ 25** = **US$ 37**; banda inclusa em pool (150+200 GiB), excedente US$ 0,02/GiB; autoscaling só em CPU dedicada (desde US$ 29) [F] |
| **Railway** (Pro, sem pausa) | Pro "para produção" [F]; Free/Hobby descritos como teste/side projects [F] | Só o Free dorme (5–10 min) [F] | Cap não listado na página [F]; limites de uso no painel [?] | Só Enterprise [F] | Não listadas na página [?] | Cobrança por **uso real**: ~US$ 20/vCPU·mês, ~US$ 10/GB RAM·mês; Pro **US$ 20** inclui US$ 20 de uso — porte S estimado ~US$ 19 → **US$ 20** [F preço; H consumo]; egress US$ 0,05/GB [F] |
| **Google Cloud Run** | Sim [H] | Escala a zero se `min-instances=0` (cold start) [F] | Budgets só alertam [H] | ~99,95% [H/?] | us-east1 (Tier 1); **southamerica-east1 = Tier 2**, mais caro [F] | Web 1 vCPU/1 GiB com 1 instância mínima ≈ US$ 13 ocioso (US$ 0,0000025/vCPU-s e /GiB-s) [F preço; H cálculo] + worker sempre ligado (instance-based, 1 vCPU/2 GiB) ≈ US$ 52 [H; tarifa instance-based não lida ?] = **≈ US$ 65** |
| **Hetzner + Kamal/Coolify** | Sim [H] | Não (VPS) | **Teto mensal por servidor** [F]; tráfego extra €1/TB [F] | [?] | UE (FSN/NBG/HEL), EUA (ASH/HIL), SIN; sem BR [F] | 1 VPS para web+worker: **HEL CPX22 (2 vCPU/4 GB) €16,99** + backup ~20% → €20,39 ≈ **US$ 21,90**; **ASH CPX21 (3/4 GB) €32,49** + backup → €38,99 ≈ **US$ 41,90** [F preço; H backup 20%]. ⚠ **Disponibilidade:** páginas de planos exibiam "This product is currently unavailable" no acesso de hoje e houve capacidade limitada em 2026 [F página/press] |

Fontes adicionais: [Fly pricing](https://docs.fly.io/about/pricing) · [Fly regiões](https://docs.fly.io/reference/regions) · [Render pricing](https://render.com/pricing) · [Render free](https://render.com/docs/free) · [DO App Platform pricing](https://docs.digitalocean.com/products/app-platform/details/pricing/) · [DO App Platform regiões](https://docs.digitalocean.com/products/app-platform/details/availability/) · [Railway](https://railway.com/pricing) · [Cloud Run](https://cloud.google.com/run/pricing) · [Hetzner Regular Performance](https://www.hetzner.com/cloud/regular-performance/).

**Observações:** (1) ClamAV residente pede ~1–1,5 GB de RAM [H] → worker de 2 GB. (2) Hetzner UE exige Neon em Frankfurt (aws-eu-central-1) para manter app e banco próximos; a latência para as Américas sobe [H]. (3) Kamal (deploy via SSH) e Coolify (painel) são gratuitos self-host [H/F]; SO, firewall, patches e monitoramento ficam com o dono.

### 8.2 Hipóteses de dimensionamento (mesmas da §5, adaptadas) [H]

- 8 páginas/MAU; com HTML anônimo em cache na Cloudflare, **~5 requisições dinâmicas/MAU chegam à origem** (8 × 1,5 req × 40% de miss/logado); ~50 ms de CPU por requisição.
- Egress da origem: ~30 KB por página vista (HTML não cacheado + API); estáticos via Cloudflare; imagens e arquivos pelo R2.
- Porte: **S** (100–10k MAU) = 1 web ~1 GB + 1 worker 2 GB · **M** (100k; ~0,5M req/mês) = 2 web (HA) + 1 worker · **L** (1M; ~5M req/mês, pico ~20 req/s) = 3 web 2 GB + 2 workers 2 GB.
- Componentes comuns de B (iguais à §5): Neon Launch, R2 + B2, Resend Pro (US$ 20) até 10k → SES em 100k+, Sentry, UptimeRobot, domínio. Custo comum: **100: 27,43 · 1k: 34,43 · 10k: 64,23 · 100k: 249,93 · 1M: 1.042,93 USD**. O Neon foi mantido igual à §5 (conservador: o cache de HTML deve reduzir a carga [H]).

### 8.3 Custo total B por plataforma (USD / BRL por mês) [H]

| Plataforma (app) | Fixo app porte S | 100 | 1k | 10k | 100k | 1M |
|---|---|---|---|---|---|---|
| **Fly.io iad** | 20,09 / 115,9 | 47,5 / 274 | 54,5 / 314 | 84,3 / 486 | 277,2 / 1.599 | 1.114,7 / 6.430 |
| **Railway Pro** | 20,00 / 115,4 | 47,4 / 273 | 54,4 / 314 | 84,2 / 486 | 279,1 / 1.610 | 1.150,9 / 6.639 |
| **Hetzner HEL + Kamal** ⚠ | 21,90 / 126,3 | 49,3 / 284 | 56,3 / 325 | 86,1 / 497 | 299,9 / 1.730 | 1.166,9 / 6.731 |
| **DO App Platform** | 37,00 / 213,4 | 64,4 / 371 | 71,4 / 412 | 101,2 / 584 | 298,9 / 1.724 | 1.167,9 / 6.737 |
| **Render (Hobby workspace)** | 32,00 / 184,6 | 59,4 / 343 | 66,4 / 383 | 96,2 / 555 | 291,8 / 1.683 | 1.202,9 / 6.939 |
| **Cloud Run us-east1** | ~65 / ~375 | 92,4 / 533 | 99,4 / 573 | 129,2 / 745 | 331,9 / 1.915 | 1.251,9 / 7.222 |
| **Hetzner ASH + Kamal** ⚠ | 41,90 / 241,6 | 69,3 / 400 | 76,3 / 440 | 106,1 / 612 | 338,9 / 1.955 | 1.292,9 / 7.458 |

Variáveis do app incluídos: Fly M +6,70 e egress US$ 0,5; L = 5 máquinas 2 GB (66,95) + egress 4,8 · Railway M ≈ 28 de uso + egress 1,2; L ≈ 96 + egress 12 · Render M = 2×7 + 25 + banda 2,9; L = 5×25 + banda 35 · DO M = 2×12 + 25; L = 5×25 (banda em pool) · Cloud Run M ≈ 82; L ≈ 180 + egress ~29 [H] · Hetzner UE M = 2×CPX22 + LB ≈ US$ 50; L = 3×CPX32 + LB ≈ US$ 124; EUA M ≈ US$ 89; L ≈ US$ 250 [H; preço do Load Balancer ?].

**Leitura:** até 10k MAU as opções gerenciadas mais baratas (Fly, Railway) ficam no mesmo patamar da Hetzner, sem a carga operacional de VPS. Em todos os portes, **o custo dominante é o banco (Neon) e o e-mail, não o app**. A variante contêiner com cache de HTML custa ~US$ 12–20/mês menos que a Vercel no porte S e ~US$ 220–320 menos a 1M MAU (§5) [H].

### 8.4 Propostas A, B e C (variante contêiner)

**A — desenvolvimento/validação (pré-lançamento, sem dados reais de terceiros)**
- `docker compose` local (web + worker + Postgres); staging no **Fly.io** (web 512 MB com auto-stop US$ 3,69 + worker ligado só durante testes) dentro da franquia de US$ 5 com cartão [F], ou Railway Free (dorme; uso comercial [?]); Neon Free; R2 grátis; Resend Free; Sentry Developer; UptimeRobot Free.
- **Fixo ≈ US$ 0,93 (R$ 5,37)** — domínio · **variável US$ 0–5 (R$ 0–29)**. RPO 6 h (Neon Free) / RTO em horas; aceitável sem dados reais.
- Migração para B: mesma imagem e o mesmo `fly.toml`; trocar Neon Free→Launch e desligar auto-stop.

**B — produção comercial inicial (recomendada nesta variante)**
- **Fly.io iad**: 1 máquina web shared-1x 1 GB (2 a partir de ~50k MAU para HA) + 1 worker shared-2x 2 GB; `auto_stop` desligado; deploy azul/verde nativo [H].
- **Neon Launch aws-us-east-1** (pooler; autoscaling 0,25–2 CU; instant restore 7 d); **Cloudflare Free** (DNS, DDoS, WAF, cache de HTML anônimo, Turnstile); R2 + B2; Resend Pro → SES; Sentry Developer → Team; UptimeRobot Free.
- **Fixo ≈ US$ 41,02 (R$ 236,6)** = Fly 20,09 + Resend 20 + domínio 0,93. **Variável** = Neon + R2/B2 + e-mail extra + escala (tabela 8.3): **US$ 6,5 (100) · 13,5 (1k) · 43,3 (10k) · ~236 (100k) · ~1.074 (1M)**.
- RPO minutos (banco) / 24 h (cópias externas); **RTO 1–4 h** (redeploy da imagem em outra região/provedor é simples) [H].
- Riscos: Fly sem SLA publicado e sem hard cap [F]; um operador. Mitigar com alerta de fatura, limite de máquinas e runbook de migração para Render/Railway (mesma imagem).
- Esforço: baixo/médio (Dockerfile, migrações, health checks).

**C — crescimento**
- Fly.io com 2+ web 2 GB e 2 workers (ou DO App Platform com CPU dedicada e autoscaling, ou Render Pro), suporte Fly Standard (US$ 29); **Neon Scale** (SLA) com réplica de leitura; Cloudflare Pro; Sentry Team; Axiom; UptimeRobot Solo; SES.
- **Fixo ≈ US$ 191,5 (R$ 1.105)** = Fly 4×13,39 + suporte 29 + Cloudflare Pro 25 + Sentry 29 + Axiom 25 + UptimeRobot 9 + Resend 20 + domínio 0,93.
- Totais: **100: 231,5 / R$ 1.335 · 1k: 232,5 / R$ 1.341 · 10k: 317,8 / R$ 1.833 · 100k: 725,5 / R$ 4.185 · 1M: 2.364,7 / R$ 13.641** (Neon Scale como na §5; em 100k+ Resend → SES; 1M inclui +1 web e excedentes do Sentry).
- RPO ≤1 h / RTO 1–2 h com teste de DR trimestral. Próximo passo: Postgres com HA dedicada e web multirregião (iad + gru/ams com réplica de leitura).

### 8.5 Recomendação para B (variante contêiner)

**Fly.io (iad) + Neon Launch (us-east-1) + Cloudflare Free com cache de HTML + R2/B2 + Resend Pro**: menor custo gerenciado sem pausa (fixo ≈ US$ 41 / R$ 237; ≈ US$ 48–84 / R$ 274–486 até 10k MAU), região gru disponível se o público brasileiro predominar, egress barato (US$ 0,02/GB NA/EU) e portabilidade total (mesma imagem roda em Render/Railway/DO/VPS). **Plano B do B:** Render (mais simples, ~US$ 12/mês a mais, atenção à banda de US$ 0,15/GB) ou Railway Pro (preço por uso; validar limites de gasto). **Não recomendado agora:** Hetzner (disponibilidade observada e operação de VPS), Cloud Run (worker sempre ligado é caro; SP é Tier 2), DO (sem região na América do Sul; mais caro no porte S).

**Itens [?] desta seção:** preços regionais do Fly em gru; SLAs de Fly/Render/DO/Railway/Cloud Run; tarifas instance-based e egress do Cloud Run; regiões do Railway e do Render; controles de gasto do Render e do Railway; preço do Load Balancer da Hetzner; regra de cache por cookie no Cloudflare Free; termos de uso comercial dos planos Hobby/Free de Railway e Fly.

---

## 9. Comparação consolidada (2026-12-15)

Motivo: a proposta B de contêiner (§8.5) foi rejeitada temporariamente pelo dono por excesso de fornecedores (6–9 contas). Esta seção compara 7 cenários com os mesmos critérios. Fontes **consultadas em 2026-12-15**; câmbio igual ao do topo (PTAX 14/12/2026, **US$ 1 = R$ 5,7686**); valores sem IOF/impostos. Nada foi contratado.

### 9.1 O que mudou nas hipóteses (só isto; o resto segue §8.2)

- **MVP sem arquivos de terceiros** (catálogo com links externos): sai o ClamAV → **worker de 1 GB** (era 2 GB) e objetos = só imagens (~2 MB/anúncio: 0,1 / 0,6 / 6 / 60 GB em 100 / 1k / 10k / 100k MAU) [H]. Backup = dumps (30% do banco × 30 dias) + cópia das imagens: ~0 / ~1 / ~50 / ~330 GB [H].
- **Carga do banco recalculada pela carga de origem da §8.2** (~5 req dinâmicas/MAU; a 100k MAU ≈ 0,5M req/mês ≈ 0,2 req/s médio): o Neon da §5/§8 (derivado de invocações da Vercel) era conservador. Neon Launch recalculado [H]: 6,5 / 13,5 / ~22 (0,25 CU sempre ativo) / ~55 (0,5 CU + 30 GB + histórico). Instâncias fixas: 1 GB até 10k; **2 GB em 100k** [H].
- **E-mail:** Amazon SES US$ 0,10/1k [F §1.4] → 0,03 / 0,3 / 3 / 30 (3 e-mails/MAU). Na linha de base mantém-se Resend Pro US$ 20 até 10k.
- **Observabilidade fora dos totais** (igual para todos): Sentry Developer e UptimeRobot Free (uso comercial permitido [F §1.5]) são opcionais; Sentry Team +US$ 29 a partir de 100k se adotado.
- **Padrão "híbrido mínimo" (cenário 5 do pedido)** aplicado a C2–C7: provedor principal + **Cloudflare Free** (DNS, registrar, CDN com cache de HTML anônimo, WAF, Turnstile, R2) + e-mail. **Backup cruzado:** dumps do banco e WAL vão para o R2 (fora do provedor principal); as imagens do R2 são copiadas para o armazenamento do provedor principal (ou S3 na conta do SES). Assim cada dado existe em dois fornecedores sem uma conta extra só para backup [H].

### 9.2 Cenários

| ID | Cenário | Contas (núcleo) |
|---|---|---|
| **C1** | Linha de base B (§8.5, recalculada): Fly iad (web 1 GB + worker 1 GB) + Neon Launch + Cloudflare/R2 + B2 + Resend Pro (+Sentry, UptimeRobot) | 5 (7 com observabilidade) |
| **C2** | **Render** (web 2 GB US$ 25 + worker 512 MB US$ 7 + Postgres 1 GB US$ 19, workspace Hobby) + Cloudflare + SES | 3 |
| **C3** | **Railway Pro** (web + worker + Postgres em volume + bucket Railway) + Cloudflare + SES | 3 |
| **C4** | **DigitalOcean** App Platform (2 × 1 GiB US$ 12) + Managed PostgreSQL 1 GiB (US$ 15,15) + Spaces (US$ 5) + Cloudflare + SES | 3 |
| **C5** | **Fly.io** (web + worker) + **Fly Managed Postgres Basic** (US$ 38 + US$ 0,28/GB) + Cloudflare/R2 + SES | 3 |
| **C6** | **AWS Lightsail** (container service 2 × Micro 1 GB US$ 10 + banco gerenciado 2 GB US$ 30 + bucket US$ 1–3 + **SES na mesma conta**) + Cloudflare (CDN/DNS + R2 como backup externo) | **2** |
| **C7** | **VPS + Coolify ou Kamal**: Droplet DO 4 GiB/2 vCPU US$ 24 + backup diário 30% (US$ 7,20), Postgres no VPS com WAL-G/pgBackRest → R2 + Cloudflare + SES (variante: instância Lightsail 4 GB US$ 24 com SES = 2 contas) | 3 (ou 2) |

Descartados como cenário principal (ver 9.4): Heroku, Koyeb, Northflank, Google Cloud Run + Cloud SQL, Azure, Hetzner, VPS gerenciada (Elestio/Akamai).

### 9.3 Tabela de critérios

| Critério | C1 Base | C2 Render | C3 Railway | C4 DO | C5 Fly+MPG | C6 Lightsail | C7 VPS |
|---|---|---|---|---|---|---|---|
| **Fixo USD / BRL** | 34,33 / 198 (§8.5 com worker 2 GB: 41 / 237) | 51,93 / 300 | 20,93 / 121 (mín. do Pro) | 45,08 / 260 | 52,33 / 302 | 51,93 / 300 | 32,13 / 185 |
| **Total 100 MAU** | 41 / R$ 237 | 52 / R$ 300 | 21 / R$ 121 | 45 / R$ 260 | 53 / R$ 306 | 52 / R$ 300 | 32 / R$ 185 |
| **Total 1k** | 48 / R$ 277 | 53 / R$ 306 | 21 / R$ 121 | 45 / R$ 260 | 54 / R$ 312 | 52 / R$ 300 | 33 / R$ 190 |
| **Total 10k** | 57 / R$ 329 | 57 / R$ 329 | 27 / R$ 156 | 48 / R$ 277 | 57 / R$ 329 | 57 / R$ 329 | 36 / R$ 208 |
| **Total 100k** | 110 / R$ 635 | 146 / R$ 842 | 88 / R$ 508 | 112 / R$ 646 | 138 / R$ 796 | 140 / R$ 808 | 99 / R$ 571 |
| **Limites de uso** | Neon autoscaling ≤2 CU; Resend 50k/mês | Banda 5 GB incl., depois **US$ 0,15/GB** [F] | Volume ≤1 TB (Pro) [F]; egress US$ 0,05/GB [F] | Banda em pool; PG 1 GiB | MPG storage ≤1 TB [F] | Container 500 GB/mês de transf. [F]; banco 100 GB transf. [F] | Disco/RAM do VPS; 4 TB transf. [F] |
| **Responsabilidade operacional** | Baixa (tudo gerenciado), 5 painéis | Baixa | Média: Postgres é contêiner de template, upgrades e tuning seus [H] | Baixa | Baixa | Baixa/média (deploy de imagem via CLI; Lightsail tem menos automação) [H] | **Alta**: SO, Postgres, firewall, painel, backups |
| **Segurança (patches, isolamento)** | Provedores aplicam patches; VMs Firecracker [H] | Provedor [H] | Provedor (plataforma); PG versão escolhida por você [H] | Provedor [H] | Provedor [H] | Provedor; **banco 1 GB sem criptografia em repouso** → plano 2 GB [F] | **Dono** (unattended-upgrades, SSH, Coolify exposto) [H] |
| **Backups e PITR** | Neon instant restore 7 d [F §1.2] + dump externo | **PITR 3 d** (Hobby; 7 d no Pro +US$ 25); dumps lógicos 7 d [F] | **Sem PITR**; snapshots diário 6 d / semanal 27 d / mensal 89 d; restauração só no mesmo projeto [F] | **PITR 7 d**, backup diário [F] | "Backups automáticos" e HA inclusos; PITR e retenção **não publicados** [F/?] | **PITR 7 d em incrementos de 5 min** [F]; backups apagados junto com o banco [F] | Você monta (WAL-G → R2 dá PITR) + snapshot diário DO [F preço; H operação] |
| **RPO / RTO viáveis [H]** | min / 1–4 h | min (≤3 d de janela) / 1–4 h | 24 h (ou min com WAL próprio) / 2–6 h | min / 1–4 h | [?] / 1–4 h | 5 min / 1–4 h | min se WAL bem feito / 4–12 h (recriar servidor) |
| **Escalabilidade** | Alta (máquinas + Neon autoscaling) | Média/alta (instâncias e planos PG) | Alta (por uso, réplicas) | Média; **standby/réplica indisponível no Standard desde 30/11/2026** [F] | Alta | Média (nós fixos; DB HA US$ 60+) [F] | Baixa (vertical; HA exige refazer) |
| **Desempenho internacional** | iad; gru disponível [F §8] | EUA/Frankfurt/Singapura [H]; sem BR [H] | Regiões não listadas [?] | Sem América do Sul [F] | iad/gru [F] | **us-east-1 ou São Paulo** (SP com metade da franquia) [F] | NYC/ATL (DO) ou SP (Lightsail) |
| **Portabilidade** | Alta (imagem + PG padrão) | Alta | Alta (imagem); dados via dump | Alta | Alta | Alta (imagem, PG, S3 API) | Alta |
| **Previsibilidade / teto** | Sem hard cap (Fly, Neon) [F] | Preço por plano fixo; spend limit não citado [F] | **Hard limit real** (≥US$ 10; derruba tudo ao atingir) [F] | Planos fixos; alertas [H] | Sem hard cap [F] | **Bundles fixos**; AWS só alerta [H]; SES por uso | Preço fixo do VPS |
| **Risco de suspensão / pausa** | Baixo (pagos não pausam) | Baixo (pago) | Baixo no Pro; hard limit é pausa autoimposta | Baixo | Baixo | Médio: conta AWS nova em plano Free **encerra** em 6 meses → escolher plano pago [F §0]; revisão do SES [H] | Baixo |
| **Fornecedores/contas** | 5–7 | 3 | 3 | 3 | 3 | **2** | 3 (2 na variante Lightsail) |
| **Esforço individual (h/mês) [H]** | 2–3 (5 faturas) | 1–2 | 2–3 | 1–2 | 1–2 | 2–3 | **4–8** |

Cálculo (USD/mês) [H]: C2 = 32 + PG 19 + disco US$ 0,30/GB + SES + R2; em 100k: 2ª web (+25), PG 2 GB US$ 40 + 30 GB, banda 2,85. C3 = consumo estimado ~US$ 18–22 (≈ US$ 20/vCPU e US$ 10/GB RAM [F]) coberto pelo crédito de US$ 20 até 1k; em 100k ~US$ 51 (2 web + PG 2 GB + volume 30 GB). C4 em 100k: 3 × US$ 12 + PG 2 GiB ~US$ 30 [?] + disco. C5 em 100k: MPG Starter US$ 72 (2 GB) + 30 GB. C6 em 100k: 2 web Small US$ 15 + worker Micro + DB 4 GB US$ 60. C7 em 100k: droplet 8 GiB ~US$ 48 [H] + backup 30%. Todos incluem R2/backup 0,1–6 e domínio 0,93.

Fontes (2026-12-15): [Render backups](https://render.com/docs/postgresql-backups) · [Render pricing](https://render.com/pricing) · [Railway pricing](https://railway.com/pricing) · [Railway backups](https://docs.railway.com/reference/backups) · [Railway usage limits](https://docs.railway.com/reference/usage-limits) · [DO Managed PG pricing](https://docs.digitalocean.com/products/databases/postgresql/details/pricing/) · [DO PG features](https://docs.digitalocean.com/products/databases/postgresql/details/features/) · [DO Droplets](https://www.digitalocean.com/pricing/droplets) · [Fly MPG](https://docs.fly.io/mpg) · [Fly pricing](https://docs.fly.io/about/pricing) · [Lightsail pricing](https://aws.amazon.com/lightsail/pricing/) · [Lightsail PITR](https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-creating-a-database-from-point-in-time-backup.html) · [Lightsail FAQ bancos](https://docs.aws.amazon.com/lightsail/latest/userguide/amazon-lightsail-faq-databases.html) · [Lightsail regiões](https://docs.aws.amazon.com/lightsail/latest/userguide/understanding-regions-and-availability-zones-in-amazon-lightsail.html) · [Heroku pricing](https://www.heroku.com/pricing) · [Heroku "An update on Heroku"](https://heroku.com/blog/an-update-on-heroku) · [Koyeb](https://www.koyeb.com/pricing) · [Northflank](https://northflank.com/pricing) · [Cloud SQL](https://cloud.google.com/sql/pricing) · [Elestio](https://elest.io/pricing) · [Akamai Cloud](https://www.akamai.com/cloud/pricing) · [Hetzner](https://www.hetzner.com/cloud/regular-performance/) · [Cloudflare Cache Rules](https://developers.cloudflare.com/cache/how-to/cache-rules/settings/).

### 9.4 Notas sobre os descartados

- **Heroku:** web Basic US$ 7 (0,5 GB) / Standard-1X US$ 25; Postgres Essential US$ 5–20 (rollback não informado) e Standard-0 US$ 50 com **rollback de 4 dias** [F]. Desde 06/02/2026 em **"sustaining engineering"** (sem novos recursos; contratos Enterprise fechados a novos clientes; autosserviço com cartão mantido) [F blog Heroku; leitura secundária]. Custo de produção ≥ US$ 80–125 e futuro incerto → descartado.
- **Koyeb:** Pro US$ 29 + compute (US$ 10 incluso); Postgres Small 0,25 vCPU/1 GB ≈ US$ 29,76, **scale-to-zero**, regiões só Washington/Frankfurt/Singapura; backups/PITR não citados [F/?]. Mais caro que Render e menos claro em backup.
- **Northflank:** pay-as-you-go, nf-compute-50 (0,5 vCPU/1 GB) US$ 12; Postgres ~US$ 13 (estimador, 10 GB); "backups & restores" inclusos, PITR não citado; egress US$ 0,06/GB; regiões não exibidas [F/?]. Candidato a reavaliar; documentação de PITR e uso comercial do Sandbox [?].
- **Google Cloud Run + Cloud SQL:** Cloud SQL db-g1-small US$ 0,035/h ≈ US$ 25,55/mês (shared-core **sem SLA**), HA 2× [F; cálculo H]; com Cloud Run ~US$ 65 (§8.3) → ≥ US$ 90 fixos. **Azure:** não pertinente (preços não renderizaram em 2026-12-14; sem vantagem para um operador) [H].
- **Hetzner:** em 2026-12-15 CPX22/CPX32 continuam *"This product is currently unavailable"* [F]; CPX22/32 sem preço nos EUA [F].
- **VPS gerenciada:** **Elestio** a partir de US$ 11/mês por serviço, inclui patches de SO, atualizações de segurança, backups remotos de **7 dias** (14 d por +US$ 50; 30 d por +US$ 200) e monitoramento [F]; preço por provedor/VM e Postgres gerenciado não exibidos [?]. Reduz o esforço do C7, mas soma um 4º fornecedor e o app Django customizado provavelmente não entra no catálogo gerenciado [H]. **Akamai (Linode)**: gerenciamento US$ 100/instância/mês [F] → inviável. Vultr: página de preços HTTP 403 [?]. Cloudron: não verificado [?].
- **Fly MPG** custa US$ 38 contra US$ 13,40 do app — o banco gerenciado domina o custo em C5 [F].

### 9.5 Armadilhas novas

1. **DigitalOcean:** desde 15/10/2026 (contas novas) e 30/11/2026 (todas), clusters Standard Edition **não aceitam standby nem réplica de leitura** — HA passa pela Advanced Edition [F; preço da Advanced ?].
2. **Railway:** backups sem PITR, restauração só no mesmo projeto/ambiente, **apagar o volume apaga os backups**, backups manuais limitados a 50% do volume [F]. O *hard limit* coloca **todos os serviços offline** ao ser atingido [F] — usar valor folgado + aviso em 75/90%.
3. **Lightsail:** apagar o banco apaga os backups automáticos (snapshot manual para retenção longa) [F]; plano de banco de 1 GB **sem criptografia** [F]; distribuições CDN e DNS são recursos globais em us-east-1 [F]; versões de PostgreSQL listadas no FAQ parecem antigas (9–12) → confirmar versão atual no console [?]; Container Micro tem só 0,25 vCPU [F] → teste de carga antes de lançar.
4. **Render:** Postgres Free sem PITR nem backup lógico [F]; upgrade de Hobby → Pro **não retroage** a janela de PITR [F]; banda acima da franquia US$ 0,15/GB [F] (o cache da Cloudflare é o que mantém isso baixo).
5. **Fly MPG:** página não publica retenção nem PITR [?] → não assumir RPO de minutos sem confirmação.
6. **Cloudflare:** chave de cache por cookie é **Enterprise**; no Free o caminho é uma Cache Rule "Bypass" com expressão em `http.cookie` (campo sem restrição de plano na doc, mas não confirmado para Free) [F/?]. Testar antes de depender do cache de HTML.
7. **Backup "independente" mal feito:** guardar o dump no mesmo provedor (ex.: snapshots Railway/Lightsail) não atende à diretriz; o job de dump precisa gravar em outra conta com credencial só de escrita e retenção/bucket lock [H].

### 9.6 Ranking (MVP até ~10k MAU) [H]

Pesos implícitos do dono: poucas contas, sem pausa, backup/PITR, previsibilidade, baixa operação; custo é secundário na faixa de US$ 20–60.

1. **C6 Lightsail + Cloudflare** — 2 contas, PITR 7 d/5 min, SES nativo, bundles fixos, São Paulo disponível.
2. **C2 Render + Cloudflare + SES** — operação mais simples, PITR 3 d (7 d com Pro), 3 contas.
3. **C4 DO + Cloudflare + SES** — PITR 7 d e preço fixo, mas sem região na América do Sul e sem HA no Standard.
4. **C1 linha de base** — tecnicamente sólida e barata, mas 5–7 contas (motivo da rejeição).
5. **C5 Fly + MPG** — 3 contas, mas PITR/retenção não publicados e banco caro.
6. **C3 Railway** — o mais barato gerenciado e com hard limit, mas Postgres sem PITR nem gestão de verdade.
7. **C7 VPS + Coolify/Kamal** — o mais barato no total, porém patches, banco e DR recaem sobre uma pessoa.

### 9.7 Recomendação

**1ª opção — C6: AWS Lightsail (us-east-1) + Cloudflare Free.** Conta AWS em **plano pago** (nunca o Free plan de 6 meses): container service com web e worker (Micro 1 GB cada; Small se o teste de carga pedir), banco gerenciado PostgreSQL 2 GB (criptografado, PITR 7 d), bucket Lightsail para imagens, **SES** para link mágico; Cloudflare para DNS/registrar, CDN com cache de HTML anônimo, WAF, Turnstile e **R2 como destino independente** dos dumps diários (`pg_dump` cifrado, bucket lock) e da cópia das imagens. **Fixo US$ 51,93 (R$ 300)**; variável até 10k ≈ US$ 0,1–5 (total ≈ US$ 52–57 / R$ 300–329); 100k ≈ US$ 140 (R$ 808). **2 fornecedores** (AWS, Cloudflare). Controles: AWS Budgets com alerta em US$ 70, limite de envio no app, MFA e conta raiz guardada.
- **Deixa de ser adequada se:** o teste de carga exigir nós Medium (US$ 40) ou mais de 2–3 nós; precisar de autoscaling, réplica de leitura ou HA de banco além do plano HA (US$ 60+); a versão de PostgreSQL disponível não atender ao Django escolhido [?]; o SES não sair do sandbox; ou passar de ~100k MAU (migrar para ECS/RDS ou PaaS, mesma imagem).

**2ª opção — C2: Render (Virgínia/Ohio) + Cloudflare Free + e-mail.** Web + worker + Postgres 1 GB no workspace Hobby (PITR 3 d; Pro +US$ 25 para 7 d); imagens no R2; dumps e cópia de imagens fora da Render (R2 para dumps; imagens copiadas para S3 da conta do SES ou outro bucket). **Fixo US$ 51,93 (R$ 300)**; até 10k ≈ US$ 52–57 (R$ 300–329); 100k ≈ US$ 146 (R$ 842). **3 fornecedores** (Render, Cloudflare, AWS-SES; ou Postmark Basic US$ 15 no lugar do SES, ficando 3 contas e +US$ 15).
- **Deixa de ser adequada se:** a banda de origem passar de ~100 GB/mês (US$ 0,15/GB pesa); o público brasileiro dominar e a latência importar (sem região na América do Sul [H]); a exigência de PITR passar de 3 d sem aceitar o workspace Pro; ou for necessário teto de gasto rígido (não publicado [F]).

**Quando revisar tudo:** se o dono aceitar 3 contas e operação maior em troca do menor custo, C3 (Railway, ~US$ 21) com WAL próprio para o R2 ou C7 (VPS, ~US$ 32) são as alternativas mais baratas — ambas exigem que o backup independente e o PITR sejam montados e testados pelo dono.

### 9.8 Itens não verificados nesta seção

PITR/retenção do Fly MPG; versão atual do PostgreSQL no Lightsail e disponibilidade de containers/bancos Lightsail em São Paulo; desempenho real do Container Micro (0,25 vCPU); preço da Advanced Edition e do PG 2 GiB da DO; regiões exatas de Render e Railway; preço de instâncias 1 GB da Render; termos de uso comercial dos planos gratuitos de Northflank/Koyeb; bypass de cache por cookie no Cloudflare Free; Cloudflare Email Service (envio transacional) como substituto do SES — status e preço [?]; preços Vultr (HTTP 403) e Cloudron; revisão de saída do sandbox do SES para pessoa física sem CNPJ [?]; SLAs de Lightsail, Render, DO.
