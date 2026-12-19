# VibeGalaxy: pagamentos, estrutura comercial e fiscal

> Pesquisa de apoio à decisão. Data de referência e de consulta de todas as fontes: **2026-12-14**, salvo indicação.
> **Não é parecer jurídico, contábil ou fiscal.** Itens com ⚖ exigem validação de advogado ou contador antes de qualquer decisão.
> Substitui as seções 0, 1 e 4 da pesquisa anterior `pagamentos-e-infraestrutura.md` (removida em 2026-12-14 para manter fonte única).

**Legenda:** **[F]** fato verificado em fonte primária ou oficial (URL na linha ou na seção de fontes) · **[F2]** fato de fonte secundária ou de trecho de busca não aberto integralmente · **[H]** hipótese ou inferência nossa · **[?]** não verificado, conflito entre fontes ou página inacessível (falha de acesso **não** significa inexistência) · **⚖** exige validação jurídica ou contábil.

---

## 0. Resumo executivo

1. **Separe a receita do dono da receita da plataforma.** Produtos próprios, publicidade e destaques são **vendas próprias** (o dono é o fornecedor). Intermediar vendas de terceiros torna o VibeGalaxy uma **plataforma digital** no sentido da LC 214/2025. Esse é o salto jurídico e fiscal mais caro do roteiro. [F: LC 214 art. 22 §§1º-2º] ⚖
2. **Produtos próprios para o exterior: use um Merchant of Record (MoR).** O MoR é o vendedor legal: recolhe VAT/GST/sales tax e trata chargebacks. Para quem está no Brasil, as opções verificadas são **Paddle** (Brasil fora da lista de sanções; aceitação de pessoa física [?]) e **Creem** (Brasil listado como país de comerciante). **Stripe Managed Payments não atende empresa sediada no Brasil**, **Polar não paga no Brasil** e **Lemon Squeezy encerra em 31/03/2027**. [F]
3. **Nenhum MoR verificado aceita marketplace de terceiros.** Paddle, Polar, Lemon Squeezy e Creem proíbem expressamente. Stripe Managed Payments não suporta Connect nem plataformas e exige venda direta. [F]
4. **Destaques e publicidade não passam por MoR.** Paddle proíbe "ad-based listing services" e Polar proíbe publicidade. O caminho é **Stripe Brasil**, que aceita **pessoa física com CPF**, mas o tipo de entidade **não pode ser alterado depois de verificado** [F], ou um gateway BR. Na prática, o **CNPJ é recomendado antes** desse marco. [H ⚖]
5. **Destaque ou anúncio com preço fixo, sem comissão sobre vendas, fica fora da definição de "plataforma digital" para IBS/CBS** (art. 22 §2º da LC 214: publicidade e busca/comparação que não cobram com base nas vendas). [F] ⚖ Ao mesmo tempo, o **STF (Temas 987/533)** criou **presunção de responsabilidade para anúncios e impulsionamentos pagos** sem necessidade de notificação. Destaque pago exige moderação prévia. [F2] ⚖
6. **MEI não serve.** A lista oficial de ocupações MEI não tem desenvolvimento, licenciamento de software, agenciamento de publicidade nem intermediação de negócios. [F parcial, ver 4.3] Caminho de formalização: **ME no Simples Nacional**, com atividades sujeitas ao **Fator R** (Anexo III se a folha for ≥ 28% da receita, senão Anexo V). [F: LC 123 art. 18 §§5º-D, 5º-I, 5º-J, 5º-M] ⚖
7. **Intermediação real com split** (marco 4) exige CNPJ, contrato com PSP autorizado, KYC de vendedores e responsabilidade solidária de IBS/CBS. Ela só cobre vendedores brasileiros: uma plataforma brasileira **não faz cross-border payout self-serve** na Stripe. [F] Antes disso, a alternativa de menor risco é o **modelo de afiliados**: cada vendedor usa o próprio MoR e o VibeGalaxy recebe comissão de afiliado. [H ⚖]

---

## 1. Os seis modelos, diferenciados

| # | Modelo | Quem é o vendedor legal ao consumidor | Dinheiro do comprador passa pelo VibeGalaxy? | Impostos sobre consumo no exterior (VAT/GST) | Impostos no Brasil (conceitual) ⚖ | CDC / responsabilidade | Viável como PF? |
|---|---|---|---|---|---|---|---|
| 1 | **Produtos próprios** (ex.: app de escrita) | O dono, ou o MoR se usado | Sim (é receita própria) | Sem MoR: o dono precisa se registrar (UE non-Union OSS sem limite mínimo; UK sem limite para não residentes) [F]. Com MoR: o MoR resolve. | PF: carnê-leão mensal. PJ: Simples Anexo III/V com segregação da receita de exportação [F LC 123 art. 18 §4º-A IV] | Fornecedor direto. Vendas a brasileiros: art. 49 do CDC e Decreto 7.962/2013 [F] | **Sim, tecnicamente**, via MoR que aceite PF [?]. Formalização recomendada com volume [H] |
| 2 | **Publicidade** (banners, newsletter, espaço patrocinado) | VibeGalaxy, prestador do serviço de publicidade | Sim (pago pelo anunciante) | Venda B2B a anunciante estrangeiro: em geral, *reverse charge* no país do tomador [H ⚖] | Serviço de publicidade: Simples Anexo V/III com Fator R [F LC 123 §5º-I]; ISS; exportação depende de o "resultado" ocorrer fora do Brasil ⚖ | STF: presunção de culpa em anúncios pagos [F2] | Stripe BR aceita CPF [F], mas é atividade empresarial habitual: **CNPJ recomendado** [H ⚖] |
| 3 | **Destaques pagos** (posição em ranking, selo, vitrine) | VibeGalaxy, prestador de serviço ao desenvolvedor | Sim (pago pelo desenvolvedor) | Igual ao 2. Desenvolvedor PF estrangeiro = B2C digital, com VAT possível no país dele [H ⚖] | Igual ao 2, conforme a classificação: publicidade ou serviço de informação ⚖. Fora do art. 22 da LC 214 se o preço não depender de vendas [F] | Igual ao 2. Transparência de que é conteúdo patrocinado [H] | Igual ao 2 |
| 4 | **Intermediação com split** (gateway divide o pagamento) | O vendedor terceiro (é o comerciante no PSP) | Sim, pelo PSP; a plataforma retém a comissão | O vendedor responde pelo próprio VAT. Pelas regras do UK, **a plataforma pode ser tratada como fornecedora** se fixa termos, autoriza a cobrança ou a entrega [F gov.uk]. Regra análoga na UE [?] | **Plataforma digital** (art. 22 LC 214): responsabilidade solidária pelo IBS/CBS, substituição quando o fornecedor é estrangeiro, dever de informar e split payment [F]. NFS-e sobre a comissão ⚖ | STF: marketplace responde pelo CDC [F2] | **Não.** PSPs de split e o enquadramento como plataforma pressupõem CNPJ [H ⚖] |
| 5 | **Merchant of Record** (para quem vende) | O MoR (Paddle, Creem etc.) | Não; vai ao MoR, que repassa ao dono | MoR calcula, recolhe e declara (Creem: 50+ países; Stripe MP: 80+ países) [F] | O dono recebe do MoR estrangeiro uma receita de exportação/licença. Natureza da receita (serviço x royalty) ⚖ | MoR atende o consumidor; reembolsos pela política do MoR [F] | Sim, se o MoR aceitar pessoa física residente no Brasil [? por MoR] |
| 6a | **Marketplace multi-vendedor com MoR** | Um MoR por transação de terceiro | Depende | MoR resolveria | — | — | **Inviável hoje**: nenhum MoR verificado aceita (ver 2.2) [F]. Alternativa: afiliados (6c) |
| 6b | **Marketplace com a plataforma como comerciante** (revenda) | VibeGalaxy compra a licença e revende | Sim, valor bruto | **VibeGalaxy** se registra em cada jurisdição (UE OSS, UK, etc.) | IBS/CBS e IR sobre o valor bruto; remessas a desenvolvedores estrangeiros (IRRF, CIDE, IOF) ⚖ | Fornecedor pleno | Não. Modelo mais pesado [H] |
| 6c | **Afiliado / link externo** (cada vendedor tem seu checkout ou MoR) | O vendedor ou o MoR dele | Não | Resolvido pelo vendedor ou MoR | Comissão de afiliado recebida do exterior: serviço de promoção, possível exportação ⚖ | Menor exposição. STF/Marco Civil sobre conteúdo listado | Sim tecnicamente; CNPJ recomendado com volume [H] |

**Ponto central [H]:** os modelos 1, 2, 3 e 6c mantêm o VibeGalaxy como vendedor dos **próprios** serviços. O 4 e o 6b o tornam responsável pela venda de **terceiros**. O 6a não tem fornecedor disponível hoje.

---

## 2. Provedores

### 2.1 Gateways, contas de pagamento e plataformas (o vendedor é o comerciante)

| Provedor | PF brasileira (CPF)? | CNPJ exigido? | Marketplace / split | Países (plataforma e vendedores) | Taxas oficiais | Restrições / observações | Fonte |
|---|---|---|---|---|---|---|---|
| **Stripe Brasil** (Payments, Billing) | **Sim**: "Pessoa Física", CPF obrigatório, representante residente no Brasil, CNPJ opcional para PF [F]. Entidade **não pode ser alterada** depois de verificada [F]. Conta bancária em BRL no mesmo CPF/CNPJ [F] | Não para PF | — | Conta BR liquida em BRL [F] | Cartão nacional 3,99% + R$ 0,39 · Pix 1,19% · boleto R$ 3,45 · Billing 0,7% · Invoicing 0,4% [F]. Cartão internacional, conversão e disputa **não constam** da página [?] | Pix: ativação "Immediate, subject to review" (**não é mais "invite only"**). Pix Automático para recorrência. Reembolso em até 90 dias. Contestações Pix (MED) não podem ser contestadas [F]. Lista de negócios restritos [F link] | [pricing](https://stripe.com/br/pricing) · [BR account info](https://support.stripe.com/questions/brazil-specific-information-to-open-a-stripe-account) · [Pix](https://docs.stripe.com/payments/pix) |
| **Stripe Connect** (plataforma BR) | Vendedores BR PF: provável, conforme os requisitos de verificação [?] | Plataforma: [?] | Sim (direct, destination, separate charges) [F] | **Cross-border payouts só para plataformas em EUA, UK, EEE, CA e CH** [F]. **Global Payouts só para empresas nos EUA e GB** (prévia privada em alguns países da UE) [F]. Para vendedores no exterior, a Stripe sugere contas conectadas como MoR (direct charges / `on_behalf_of`) [F] | Connect BR: R$ 6/conta ativa/mês + 0,25% do volume de repasse + R$ 0,67 por repasse (quando a plataforma define o preço) [F] | Pix em Connect depende do país de quem é MoR da cobrança [F2]. Brasil tem fluxos limitados em cross-border a partir dos EUA [F2] | [cross-border](https://docs.stripe.com/connect/cross-border-payouts) · [Global Payouts](https://docs.stripe.com/global-payouts) |
| **PayPal Brasil** | Sim: residente, 18+ anos, CPF [F2 trecho dos termos oficiais] | Conta Empresa: [?] | PayPal Commerce Platform / Multiparty existe; Brasil aparece na tabela de onboarding de vendedores, mas as colunas não foram lidas [?] | 200+ mercados [F2] | Conversão no recebimento: 3,5% acima do câmbio base [F2]. Tarifa comercial ≈ 4,79% + fixa [F2] | Páginas oficiais devolveram 403 nesta rodada [?]. Gumroad exclui o Brasil do PayPal Connect [F2] | [tarifas](https://www.paypal.com/br/webapps/mpp/merchant-fees) (403) · [PCP](https://developer.paypal.com/docs/multiparty/seller-onboarding/) |
| **Mercado Pago** | Contas PF existem; o Pix recebido em conta PF não comercial é sem taxa [F2] | Split: o vendedor precisa de conta MP com **KYC nível 6** [F] (PF/PJ não especificado [?]) | Split 1:1 via OAuth, Checkout Pro/Transparente [F] | AR, BR, CL, CO, MX, PE, UY [F] | Online: Pix 0,99%; crédito 3,98% a 4,98% conforme o prazo [F2 páginas MP]. Taxa específica do split não publicada [?] | Só LATAM. Chargeback no split não documentado [?] | [split](https://www.mercadopago.com.br/developers/pt/docs/split-payments/landing) · [pré-requisitos](https://www.mercadopago.com.br/developers/pt/docs/split-payments/prerequisites) |
| **Asaas** | Sim, aceita cadastro PF (há tarifas "para pessoa física") [F] | Não para PF [F parcial] | Split entre contas Asaas (`walletId`), sem limite de recebedores. Percentual calculado sobre o **valor líquido**. Estorno reverte os repasses [F] | Brasil | Pix e boleto R$ 1,99 (promocional R$ 0,99) por cobrança · débito 1,89% + R$ 0,35 [F]. Crédito e subconta não visíveis [?]. **Nenhuma tarifa de split separada é publicada** [F, ausência na FAQ] | Chargeback no split não documentado na FAQ [?] | [preços](https://www.asaas.com/precos-e-taxas) · [FAQ split](https://docs.asaas.com/docs/faq-do-split) |
| **Pagar.me (Stone)** | **Não**: conta Stone exige "CNPJ ou MEI ativo" [F] | Sim | Recebedores com regras de split [F2] | Brasil | Não publicadas na página de preços [?] | Recebedor PF no split: [?] | [pagar.me/precos](https://pagar.me/precos/) |
| **iugu** | [?] | Integração VTEX usa CNPJ dos vendedores [F2] | MultiSplit com subcontas [F2] | Brasil | Pix 0,99% · boleto R$ 2,19 · cartão 3,34% + R$ 0,40 · subconta R$ 1/mês + R$ 2,50/saque [F2 comparativo, sem fonte oficial] | Mensalidade "consulte" [F2] | [iugu](https://www.iugu.com/iugu-saas) |
| **EBANX** | Não é conta de vendedor | Contrato empresarial | Pay-in LATAM e payouts em massa para o Brasil (Pix) financiados em USD, sem entidade local [F, rodada anterior] | Para empresas **estrangeiras** que cobram ou pagam no Brasil | Sob consulta [?] | É o parceiro Pix da Stripe para contas fora do Brasil [F] | [Stripe Pix](https://docs.stripe.com/payments/pix) |
| **dLocal** (for Platforms) | Não | Contrato enterprise | Pay-in/payout para plataformas; Brasil incluído [F2] | 15 países emergentes [F2] | Negociada; mínimos por volume [F2] | Não é opção para começar [H] | [dLocal for Platforms](https://dlocal.com/our-solution/dlocal-for-platforms/) |
| **Adyen for Platforms** | Não verificado | Contrato enterprise | Sim | Lista oficial de países não lida integralmente. Indícios de que o Brasil **não** é região de onboarding de plataforma [?] | Sob consulta | Não é opção para começar [H] | [docs](https://docs.adyen.com/platforms) |
| **Payoneer** (recebimento) | Sim, conta "individual" (CPF); permite segunda conta como empresário (CNPJ) [F2 Payoneer] | Não | Recebe de marketplaces | — | Saque com conversão ≈ 1% a 4% [F2 terceiro]. Documentação extra acima de US$ 3.000 (parceiro Usend) [F2 Payoneer] | Útil para receber do MoR, se ele pagar via Payoneer [H] | [preços](https://www.payoneer.com/pt/about/pricing/) |
| **Wise** (recebimento) | Sim (PF) | Não | — | — | [?] | **Conflito**: há relato de que residentes no Brasil não ativam dados de conta em USD [F2 terceiro] contra a página da Wise que anuncia 22 moedas [F2] → [?] | [wise.com/br/receive-money](https://wise.com/br/receive-money/) |

### 2.2 Merchants of Record (o MoR é o vendedor legal)

| MoR | Vendedor no Brasil? | PF aceita? | Marketplace / terceiros? | Taxa publicada | Repasse | Outras restrições relevantes | Fonte |
|---|---|---|---|---|---|---|---|
| **Paddle** | Atende software "em qualquer lugar", exceto países sancionados (o Brasil não aparece) [F2]. Paddle aceita Pix e Pix Automático de compradores BR [F2] | **[?]** (a AUP não trata disso) | **Proibido**: "Any product or service that enables non-Paddle Sellers to sell products and services to customers", com marketplaces digitais como exemplo [F] | 5% + US$ 0,50 por transação; abaixo de US$ 10 o preço é sob consulta [F] | [?] | Proíbe também **"ad-based listing services"**, doações, patrocínio e marketing em massa [F] | [AUP](https://paddle.com/support/aup/) · [pricing](https://www.paddle.com/pricing) |
| **Creem** | **Sim**, o Brasil está entre os 143 países de comerciante, sem restrição de asterisco [F] | Não explicitado (KYC/KYB) [?] | **Proibido**: marketplaces que vendem produtos de outros [F2 FAQ oficial] | 3,9% + US$ 0,40, sem mensalidade [F] | Dias 1 e 15. Banco ou USDC. Taxa de repasse bancário: o maior entre 7 EUR/USD e 1% [F] | Split automático para cofundadores e afiliados [F]. VAT/GST em 50+ países [F] | [pricing](https://www.creem.io/pricing) · [países](https://docs.creem.io/merchant-of-record/supported-countries) · [proibidos](https://docs.creem.io/faq/prohibited-products) |
| **Stripe Managed Payments** | **Não**: o Brasil não está entre os locais de empresa suportados (CA, US, 31 países europeus, AU, HK, JP, SG) [F] | — | **Não suporta Connect, Express nem contas controladas por plataforma**. Exige venda direta, "not through a platform or marketplace" [F] | +3,5% (rodada anterior, não reverificado) [?] | — | Compradores em 195+ países. Só produtos digitais automatizados [F] | [eligibility](https://docs.stripe.com/payments/managed-payments/eligibility) |
| **Polar** | **Não paga no Brasil** (ausente da lista de payout via Stripe Connect Express) [F] | Se a Stripe Express aceitar PF no país [F] | **Proibido** revender produtos de terceiros e habilitar vendedores não Polar [F] | Starter 5% + US$ 0,50; Pro US$ 20/mês 3,8% + US$ 0,40; +1,5% cartão não EUA; disputa US$ 15; repasse US$ 2/mês + 0,25% + US$ 0,25 [F] | — | Proíbe publicidade e patrocínio [F] | [países](https://polar.sh/docs/merchant-of-record/supported-countries) · [AUP](https://polar.sh/docs/merchant-of-record/acceptable-use) · [pricing](https://polar.sh/resources/pricing) |
| **Lemon Squeezy** | — | — | Proibido (marketplaces) [F2 docs] | — | — | **Encerra em 31/03/2027**, sem novos cadastros [F banner]. Migração para Stripe MP [F] | [update](https://www.lemonsqueezy.com/blog/2026-update) |
| **Gumroad** | Repasse ao Brasil por banco [?]. **PayPal Connect exclui o Brasil** [F2 help 275] | [?] | É o próprio marketplace (Discover); não serve de infraestrutura para outro [H] | 10% + US$ 0,50 direto; 30% via Discover [F] | Banco local na maioria dos países [F2] | MoR com recolhimento de sales tax [F] | [pricing](https://gumroad.com/pricing) |
| **FastSpring** | [?] | [?] | Tem modelo de *Reseller Partner*, em que o revendedor compra do vendedor [F2]. Marketplace aberto não verificado [?] | Sem tabela pública (403) [?] | [?] | Proíbe processamento de pagamentos de terceiros [F2] | [docs](https://developer.fastspring.com/docs/reseller-stores) |

**Conclusão sobre MoR [F + H]:** para **produtos próprios**, Paddle e Creem são candidatos reais para quem está no Brasil (é preciso confirmar a aceitação de PF e o método de repasse). Para **destaques, publicidade e marketplace**, nenhum MoR verificado serve.

---

## 3. Recomendações por marco

Cada marco separa os requisitos **técnico** (T), **jurídico** (J), **fiscal** (Fi) e **comercial** (C).

### M0: MVP sem dinheiro (catálogo + link externo)
- **PF basta? Sim.** [H]
- T: nenhum provedor de pagamento.
- J: Termos de Uso, Política de Privacidade (LGPD), canal de notificação e retirada. Após o STF (Temas 987/533), provedores de aplicação respondem pelo regime do art. 21 (notificação extrajudicial) para ilícitos em geral, com dever de cuidado e autorregulação. Prazo de adequação de 60 dias contados da ata dos embargos, julgados em 17/06/2026 [F2 Teletime]. ⚖ Confirmar se catálogo com link externo é "marketplace" para fins do CDC. ⚖
- Fi: sem receita, sem tributo. [H]
- C: validar demanda; as regras de ranking não podem parecer pagas se não forem. [H]

### M1: produtos próprios (ex.: app de escrita) para clientes internacionais
- **Provedor:** **Paddle** (5% + US$ 0,50) ou **Creem** (3,9% + US$ 0,40, aceita comerciante no Brasil) [F]. **Não usar** Lemon Squeezy, Polar nem Stripe MP (indisponíveis para o Brasil) [F]. Paddle aceita Pix de compradores brasileiros [F2], mas, como o MoR é estrangeiro, o comprador tende a pagar IOF de compra internacional (3,5% no fluxo Stripe [F]; Paddle [?]).
- **PF basta? Tecnicamente sim**, se o MoR aceitar PF ([?] Paddle e Creem: confirmar no onboarding). **CNPJ recomendado** quando a receita tornar o carnê-leão (tabela progressiva, até 27,5%) mais caro que ME no Simples. [H ⚖]
- T: integração de checkout do MoR e entrega de licença.
- J: contrato com o MoR; EULA do app; política de reembolso alinhada à do MoR (Stripe MP, por exemplo, aplica *cooling-off* regional [F]).
- Fi (PF): receita do exterior recebida por PF → **carnê-leão mensal** e DIRPF. Conversão pelo dólar do país de origem e depois pela taxa de compra do BCB. Livro-caixa só se a atividade permitir [F Receita, ver 4.1]. ⚖ Classificar a receita (prestação de serviço x licença/royalty pago pelo MoR).
- Fi (PJ): ME, CNAE de software (§5º-D IV/V) → Anexo III com Fator R ≥ 28%, senão Anexo V. Receita de exportação segregada; PIS/COFINS/ISS de exportação de serviço com tratamento favorecido ⚖ [F LC 123 art. 18 §4º-A IV; isenções específicas não reverificadas: ver 4.4].
- C: preço em USD; o MoR converte e paga. Comparar custo total: taxa do MoR + spread do repasse + câmbio de entrada.

### M2: destaques pagos e publicidade
- **Provedor:** **Stripe Brasil** (cartão nacional 3,99% + R$ 0,39; Pix 1,19%; Billing 0,7% se recorrente) [F] ou **Asaas** / **Mercado Pago** para Pix barato [F/F2]. MoR **não** serve (Paddle e Polar proíbem anúncios e listagens pagas) [F]. Anunciantes estrangeiros com cartão internacional na conta BR: taxa não publicada [?].
- **PF ou CNPJ? CNPJ recomendado antes de abrir a conta Stripe**, porque o tipo PF/PJ não muda depois da verificação [F] e a migração exigiria nova conta [F2]. É atividade empresarial habitual, com clientes que pedem nota fiscal. ⚖ **MEI não cobre** agenciamento de espaço publicitário (as ocupações MEI de publicidade são panfleteiro, promotor de vendas e carro de som) [F gov.br].
- T: produto "destaque" com preço fixo, sem percentual sobre vendas. Sinalização visível de "patrocinado".
- J: moderação prévia do conteúdo destacado ou anunciado (presunção de culpa do STF para anúncios e impulsionamentos pagos [F2]) ⚖. Política de anúncios. CDC para anunciante PF brasileiro.
- Fi: preço fixo mantém o VibeGalaxy fora do art. 22 da LC 214 (§2º exclui publicidade e busca/comparação que não cobra com base em vendas) [F] ⚖. Simples Anexo V/III (publicidade, §5º-I) [F]. ISS municipal. Exportação quando o anunciante é estrangeiro ⚖ (onde está o "resultado" de um anúncio visto no mundo todo?).
- C: tabela de preços pública; contrato de anúncio; NFS-e.

### M3: intermediação de vendas de terceiros
- **Etapa 3a (recomendada antes): afiliados / link externo.** Cada vendedor usa o próprio MoR (Paddle, Creem, Gumroad) e o VibeGalaxy recebe comissão de afiliado. A plataforma não toca no dinheiro do comprador nem controla a cobrança, o que tende a mantê-la fora do art. 22 ⚖. Creem tem split para afiliados [F]; programas de afiliados dos demais [?]. **CNPJ recomendado.** [H]
- **Etapa 3b: split real (checkout próprio).** **CNPJ necessário** [H ⚖]. Só vendedores brasileiros: **Stripe Connect BR** (melhor API, cartões), **Mercado Pago Split** ou **Asaas** (Pix barato) [F]. Vendedores estrangeiros: uma plataforma brasileira não paga cross-border self-serve [F]; avaliar entidade no exterior (EUA/UK/UE) ⚖ ou manter 3a.
- J: o marketplace responde pelo CDC (STF) [F2]; termos com vendedores; KYC pelo PSP; notificação e retirada; contrato do PSP sobre chargeback.
- Fi: **plataforma digital** (art. 22 LC 214): responsabilidade solidária, substituição de fornecedor estrangeiro, informações ao fisco, split payment [F] ⚖. NFS-e sobre a comissão; intermediação no Simples = §5º-I (Anexo V/III com Fator R) [F]. No UK/UE, a plataforma pode ser fornecedora presumida de serviços eletrônicos [F gov.uk; UE ?].
- C: comissão, política de reembolso e disputas, repasse D+n.

### M4: assinaturas
- **Assinatura de vendedores** (plano "Pro" para desenvolvedores): mesma lógica do M2 (serviço próprio). Stripe Billing 0,7% + Pix Automático [F]. **CNPJ.**
- **Assinatura de produto próprio** (ex.: app de escrita SaaS): mesma lógica do M1, via MoR (Paddle ou Creem suportam assinaturas [F2/H]).
- **Assinatura de compradores com acesso a produtos de terceiros**: equivale a 4/6b, com a plataforma como comerciante. Evitar até haver estrutura jurídica. ⚖

---

## 4. Fiscal e jurídico Brasil (conceitual, tudo ⚖)

### 4.1 Recebimento do exterior como PF
- **Carnê-leão mensal** para rendimentos recebidos do exterior, inclusive prestação de serviços. Conversão: dólar fixado pela autoridade do país de origem na data do recebimento → reais pela taxa de compra do BCB do último dia útil da 1ª quinzena do mês anterior [F: [Orientações carnê-leão](https://www.gov.br/receitafederal/pt-br/assuntos/orientacao-tributaria/declaracoes-e-demonstrativos/dirpf/carne-leao); [Rendimentos do trabalho](https://www.gov.br/receitafederal/pt-br/assuntos/meu-imposto-de-renda/preenchimento/manual-mir/rendimentos/rendimentos-do-trabalho)]. Livro-caixa limitado à receita do mês, com excesso transportável até dezembro [F2 página de deduções]. ⚖ Se a venda de licença de software por PF admite livro-caixa.
- **Câmbio/IOF:** o Decreto 6.306/2007, art. 15-B, previa **alíquota zero** no ingresso de receitas de exportação de bens e serviços (§4º: serviços das seções I a V da NBS) [F2 textos de 2014/2016]. O caput foi reescrito pelo Decreto 12.466/2025, e a **redação vigente não foi confirmada** [?] ⚖. Para PF, ⚖ se o ingresso se qualifica como exportação ou cai na alíquota geral.
- **Declaração:** DIRPF anual com os dados do carnê-leão importados [F2 gov.br].
- **Compra internacional por brasileiro** (Pix de comprador BR para empresa estrangeira): **IOF de 3,5%**, cobrado do comprador por padrão na Stripe [F Stripe Pix]. Limites: US$ 3.000/dia e US$ 10.000/mês por cliente e empresa [F].

### 4.2 Quando formalizar [H ⚖]
- **Necessário:** intermediação com split (M3b); qualquer contrato com PSP que exija CNPJ (Pagar.me/Stone [F]); emissão de NF para anunciantes PJ.
- **Recomendado:** antes de abrir a conta de pagamento do VibeGalaxy (M2), por causa da conta Stripe PF/PJ imutável [F]; quando a renda de M1 tornar o carnê-leão menos vantajoso que o Simples; para separar patrimônio (ME/SLU) e passar mais credibilidade a MoRs e anunciantes.

### 4.3 MEI e CNAEs
- **Limite do MEI: R$ 81 mil/ano**. O PLP 186/2026 (R$ 110 mil em 2027 e R$ 140 mil em 2028) **ainda está em tramitação** [F: [gov.br/memp](https://www.gov.br/memp/pt-br/teto-do-mei), mod. 16/09/2026].
- Ocupações oficiais (Anexo XI da Res. CGSN 140/2018, via Portal do Empreendedor) **verificadas nas letras A, E, I e P**. Existem: "Editor de lista de dados e de outras informações" (5819-1/00), "Instrutor de informática" (8599-6/03), "Instalador de rede de computadores" (6190-6/99), "Promotor de vendas" (7319-0/02). **Não encontramos** desenvolvimento ou licenciamento de software (6201-5/01, 6202-3/00, 6203-1/00), agenciamento de publicidade (7312-2/00) nem intermediação de negócios [F nas letras lidas; lista completa [?]] ([A](https://www.gov.br/empresas-e-negocios/pt-br/empreendedor/quero-ser-mei/atividades-permitidas/a), [E](https://www.gov.br/empresas-e-negocios/pt-br/empreendedor/quero-ser-mei/atividades-permitidas/e), [I](https://www.gov.br/empresas-e-negocios/pt-br/empreendedor/quero-ser-mei/atividades-permitidas/i), [P](https://www.gov.br/empresas-e-negocios/pt-br/empreendedor/quero-ser-mei/atividades-permitidas/p)).
- ⚖ Usar "Editor de lista de dados" para um catálogo é enquadramento forçado e não cobre venda de software, comissões nem publicidade. **Não recomendado sem contador.** [H]

### 4.4 Simples Nacional
| Atividade | Dispositivo LC 123, art. 18 | Anexo |
|---|---|---|
| Elaboração de programas, inclusive jogos | §5º-D, IV | III; **V se Fator R < 28%** (§5º-M, II) [F] |
| Licenciamento/cessão de uso de software | §5º-D, V | III; V se Fator R < 28% [F] |
| Criação de páginas web | §5º-D, VI | III / V [F] |
| Jornalismo e publicidade | §5º-I | V; **III se Fator R ≥ 28%** (§5º-J) [F] |
| Representação comercial e intermediação de negócios e serviços de terceiros | §5º-I | V / III [F] |

Fonte: [LC 123/2006 (Planalto)](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp123.htm). Receita de exportação: segregada (§4º-A, IV) e com limite adicional próprio (art. 3º §14) [F]. Exclusão de PIS/COFINS/ISS sobre exportação de serviços (LC 116 art. 2º I; Leis 10.637 e 10.833) **não reverificada** [?] ⚖. No regime regular, o ISS sobre exportação só não incide se o resultado se verificar no exterior ⚖.

### 4.5 Reforma Tributária (LC 214/2025, alterada pela LC 227/2026)
- **Art. 22 (plataformas digitais)** [F: [Planalto, compilado](https://www.planalto.gov.br/ccivil_03/LEIS/LCP/Lcp214compilado.htm)]:
  - §1º: plataforma = intermediária entre fornecedores e adquirentes que controla ao menos um elemento essencial: **cobrança, pagamento, definição de condições ou entrega**.
  - §2º: **não é plataforma** quem exerce apenas acesso à internet, serviço de pagamento de instituição autorizada pelo BCB, **publicidade** ou **busca/comparação que não cobra com base nas vendas**.
  - Caput: responsabilidade **solidária e em substituição** quando o fornecedor é residente no exterior; solidária com o fornecedor nacional se a plataforma não presta as informações do §5º ou se o fornecedor não emite NF-e.
  - §6º: a plataforma que inicia o pagamento fornece dados para o **split payment**. §7º: afasta a responsabilidade se o split for viável e as informações forem prestadas. §11: sem controle de elemento essencial, não há responsabilidade. §§12-13: opção de emitir NF-e ou recolher em nome do fornecedor.
  - LC 227/2026 alterou o caput (II) e os §§7º e 13-15, e revogou os §§8º-9º [F anotações do Planalto].
- **Exportação de serviços:** imune de IBS/CBS; exportação = fornecimento a residente no exterior **com consumo no exterior** (arts. 79-80) [F].
- **Cronograma:** CBS e IBS com alíquotas de referência por resolução do Senado (CBS 2027-2035; IBS 2029-2035) [F art. 18]. Teste de 2026 (CBS 0,9% / IBS 0,1%), extinção de PIS/COFINS em 2027 e transição do ISS em 2029-2032: **não lidos no texto** [?] (EC 132/2023 e arts. finais da LC 214). Regulamentação: Decreto 12.955/2026 (CBS) e Resolução CGIBS 6/2026 (IBS) [F2 EY]. Calendário do split payment: [?].

### 4.6 Marco Civil, art. 19: STF, Temas 987 e 533
- Mérito em **26/06/2025**; art. 19 parcialmente inconstitucional. Para ilícitos em geral vale o regime do **art. 21** (remoção após notificação extrajudicial, salvo dúvida razoável). Para crimes contra a honra segue o art. 19 (ordem judicial), sem prejuízo de remoção por notificação. **Presunção relativa de culpa em anúncios e impulsionamentos pagos**, independentemente de notificação. Dever de cuidado diante de conteúdos graves (rol fechado). Deveres de autorregulação. O art. 19 continua aplicável a e-mail, reuniões fechadas e mensageria privada [F2: [resumo oficial STF (PDF, 403)](https://www.stf.jus.br/arquivo/cms/noticiaNoticiaStf/anexo/Informac807a771oa768SociedadeArt19MCI_vRev.pdf); [Teletime 17/06/2026](https://teletime.com.br/17/06/2026/stf-conteudos-marco-civil-internet/)].
- **Marketplaces respondem civilmente pelo CDC** [F2]. Embargos julgados em **17/06/2026**, decisão unânime; 60 dias para adequação ao dever de cuidado após a ata [F2].
- **Implicações [H ⚖]:** (a) destaques e anúncios pagos exigem revisão prévia; (b) catálogo moderado precisa de canal de notificação, prazos, registro de decisões e contraditório para o desenvolvedor listado; (c) se o VibeGalaxy for qualificado como marketplace (M3), passa a ter responsabilidade de fornecedor na cadeia de consumo.

### 4.7 CDC, art. 49, e produtos digitais
- 7 dias para desistir de contratação fora do estabelecimento, com devolução imediata e corrigida [F: [CDC](https://www.planalto.gov.br/ccivil_03/leis/l8078compilado.htm)]. O Decreto 7.962/2013 exige identificação do fornecedor (nome empresarial, CPF/CNPJ, endereço) e meios eficazes para o arrependimento [F: [Decreto 7.962](https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2013/decreto/d7962.htm)].
- ⚖ A aplicação a software baixado ou já consumido é controvertida. Política conservadora: aceitar reembolso em 7 dias para consumidores brasileiros. [H]
- Exigir CPF/CNPJ e endereço visíveis no site é relevante para operar como PF (exposição de dados pessoais). [H]

### 4.8 Venda a consumidores estrangeiros: por que o MoR resolve
- **UE:** um fornecedor não estabelecido na UE que presta serviços a não contribuintes usa o **non-Union OSS** em um Estado-membro de identificação; a página oficial **não menciona limite mínimo** para esse regime [F: [EU OSS](https://vat-one-stop-shop.ec.europa.eu/one-stop-shop/register-oss_en)].
- **UK:** fornecedor de fora do UK com serviços digitais a consumidores do UK precisa se registrar no VAT. A página não menciona limite. **Plataforma que fixa termos, autoriza a cobrança ou a entrega é tratada como fornecedora**; quem só processa pagamento não é [F: [gov.uk](https://www.gov.uk/guidance/the-vat-rules-if-you-supply-digital-services-to-private-consumers)].
- Outros (Austrália, Canadá, Japão, estados dos EUA etc.): regimes semelhantes [H].
- **O MoR é o vendedor legal ao consumidor** e assume registro, cálculo, recolhimento e disputas. O dono vende ao MoR (operação B2B com uma única contraparte estrangeira). [F Stripe MP/Creem; H quanto à natureza da operação ⚖]

---

## 5. Correções à pesquisa anterior

| Afirmação anterior | Situação em 2026-12-14 |
|---|---|
| "Lemon Squeezy para de processar em 31/03/2027" | **Essencialmente correto**: o banner diz que o serviço "will shut down on March 31, 2027" e não aceita novos cadastros. Não há data separada para o fim do processamento [F] |
| "Paddle proíbe marketplaces" | **Confirmado** [F]. Acréscimo: também proíbe "ad-based listing services" (relevante para destaques) |
| "Polar não paga vendedores no Brasil" | **Confirmado** (o Brasil não está na lista de payout) [F]. Acréscimo: a AUP também proíbe marketplace e publicidade |
| Cross-border payouts só para plataformas em EUA/UK/EEE/CA/CH | **Confirmado** [F]. Acréscimo: Global Payouts só para EUA/GB (prévia em países da UE) |
| Pix no Stripe BR "invite only" | **Desatualizado**: a doc atual diz "Immediate, subject to review" e lista o BR entre os países que aceitam Pix (1,19%) [F]. Novidade: contas nos EUA e na Europa também aceitam Pix de brasileiros, com IOF de 3,5% [F] |
| Stripe Managed Payments "indisponível no Brasil" | **Confirmado** (o Brasil não está nos locais de empresa) [F]. Acréscimo: não suporta Connect/plataformas e exige venda direta |
| Taxas de split Asaas/MP/Pagar.me/iugu | Asaas: **nenhuma tarifa de split separada publicada**, percentual sobre o líquido [F]. MP: tarifa de split não publicada [?]. Pagar.me: **exige CNPJ ou MEI** [F]. iugu: só fontes secundárias [F2] |
| "Nenhum MoR verificado resolve marketplace" | **Confirmado e ampliado**: Creem também proíbe. Creem é **nova opção para produtos próprios** com comerciante no Brasil [F] |

---

## 6. Perguntas para advogado e contador

**Contador**
1. Receita de MoR estrangeiro (Paddle/Creem) recebida por PF: é rendimento de serviço ou royalty? Carnê-leão ou outra forma? Cabe livro-caixa?
2. A partir de qual receita mensal a ME no Simples (Fator R, pró-labore) fica mais vantajosa que a PF? Qual CNAE principal e quais secundários (software, publicidade, intermediação)?
3. A receita do MoR configura exportação de serviço (exclusão de PIS/COFINS/ISS no Simples; IOF zero no câmbio pela redação vigente do Decreto 6.306)? Que documentação guardar?
4. Destaques pagos: publicidade (Anexo V/III) ou serviço de informação? Código de serviço da LC 116 e ISS do município.
5. Anunciante estrangeiro: tratamento como exportação quando o anúncio é exibido também no Brasil?
6. Comissão de afiliado paga por MoR estrangeiro: natureza e tributação.
7. Reforma: no modelo com preço fixo (§2º do art. 22) o VibeGalaxy está fora da responsabilidade de plataforma? No modelo de afiliados? E com split?
8. Cronograma vigente de CBS/IBS e do split payment para a nossa atividade (2027+).

**Advogado**
9. Catálogo com link externo e destaques pagos: aplica-se o regime de marketplace (CDC) definido pelo STF ou o regime geral do art. 21?
10. Deveres de autorregulação pós-STF (canal de notificação, prazos, relatórios) aplicáveis a uma plataforma pequena.
11. Presunção de culpa em anúncio pago: que diligência prévia é suficiente?
12. CDC art. 49 para software baixado ou SaaS; redação da política de reembolso para consumidor BR e estrangeiro.
13. Operar como PF: exposição de CPF e endereço (Decreto 7.962) e responsabilidade patrimonial ilimitada. Momento de abrir SLU.
14. Split com PSP: risco de enquadramento como instituição de pagamento ou subcredenciador; cláusulas de chargeback.
15. Vendedores estrangeiros: entidade no exterior (EUA/UK/UE)? Implicações de CFC, preços de transferência e residência fiscal.
16. Termos do MoR (Paddle/Creem): aceitam PF residente no Brasil? Cláusulas de indenização e retenção de saldo.

---

## 7. Limitações e itens não verificados [?]

- **Páginas com 403/404 nesta rodada** (falha de acesso não é inexistência): PayPal BR (termos e tarifas), FastSpring pricing, notícia e PDF de tese do STF, portal de repercussão geral do STF, Paddle `/legal/aup` (usada a `/support/aup/`).
- **Não verificados:** aceitação de PF brasileira por Paddle, Creem e Gumroad; método e custo de repasse da Paddle ao Brasil; Gumroad pagar banco brasileiro; taxa de cartão internacional, conversão e disputa da Stripe BR; se uma plataforma Stripe Connect BR pode ser PF; colunas da tabela PayPal Commerce Platform para o Brasil; tarifas oficiais de split de MP, iugu e Pagar.me; Adyen for Platforms no Brasil; Wise USD para residentes no Brasil (conflito); preço atual do Stripe Managed Payments.
- **Fiscal não lido em fonte primária:** redação vigente do art. 15-B do Decreto 6.306 (após o Decreto 12.466/2025); arts. 31-35 e disposições transitórias da LC 214 (alíquotas de 2026, extinção de PIS/COFINS, cronograma do split); LC 116 art. 2º e Leis 10.637/10.833 sobre exportação; texto final da tese do STF após os embargos; regra da UE sobre plataforma como fornecedora presumida de serviços eletrônicos (Reg. de Execução 282/2011, art. 9º-A); lista MEI completa (só as letras A, E, I e P foram lidas).
- Todas as taxas mudam; reconfirmar no momento da contratação. Valores sem impostos e sem spread cambial.
