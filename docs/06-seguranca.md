# 06 · Segurança, privacidade e confiança

> Estado: **proposta** (revisão F1, 2026-12-14). Itens ⚖ exigem **validação jurídica, contábil ou fiscal**; nada aqui é parecer. Revisão **defensiva** apenas — nenhum teste ofensivo nem acesso a sistemas externos.
> Referências: OWASP ASVS 5.0 (nível 1 no MVP, nível 2 para autenticação, admin e dinheiro) [?: confirmar versão vigente na fundação], OWASP Top 10, OWASP API Security Top 10, OWASP Cheat Sheets (sessão, uploads, SSRF), NIST SP 800-63B (autenticação), SLSA e OpenSSF (cadeia de fornecimento).
> Fiscal e pagamentos: `docs/pesquisa/pagamentos-e-fiscal.md`. Operação, backups e continuidade: `docs/08-operacao.md`.

## 1. Responsabilidade por modelo de operação

| Modelo | O que a plataforma faz | Responsabilidade principal [H] ⚖ | Controles mínimos |
|---|---|---|---|
| **A. Divulgar link externo** (MVP) | Exibe ficha e redireciona | Provedor de aplicação (Marco Civil). **[?]⚖** STF (2025) declarou o art. 19 parcialmente inconstitucional, ampliando hipóteses de responsabilidade após notificação extrajudicial e impondo deveres de cuidado — alcance para catálogo moderado depende de parecer. No exterior: regimes de notificação e retirada (ex.: DMCA nos EUA, DSA na UE para plataformas) ⚖ | Moderação prévia, canal de notificação com prazo, retirada ágil, checagem de URL, termos e política de publicação |
| **B. Vender serviços próprios** (destaque, publicidade, serviços) | A plataforma é a vendedora | Relação de consumo direta; tributação da receita; regras de publicidade (rotulagem) ⚖. **STF 2025 (Temas 987/533):** presunção de responsabilidade da plataforma por conteúdo **pago ou impulsionado**, mesmo sem notificação [F secundária/⚖] | **Moderação prévia de todo conteúdo pago**, rótulo "Patrocinado/Destaque pago" visível, termos do anunciante, emissão fiscal conforme o enquadramento (`01-produto.md` §7.3) |
| **C. Hospedar arquivos de terceiros** (V2) | Armazena e entrega arquivos | Maior exposição: malware, pirataria, conteúdo ilícito; obrigação prática de preservar arquivos vendidos ⚖ | Varredura, quarentena, hash, tipos permitidos, retirada rápida, proveniência, preservação (ver `08-operacao.md` §5) |
| **D. Intermediar vendas de terceiros** (V2) | Checkout, split ou MoR, repasse | Consumidor (arrependimento, reembolso; marketplaces respondem pelo CDC ⚖), **responsabilidade solidária de IBS/CBS como "plataforma digital"** (LC 214 art. 22, alterada pela LC 227/2026) ⚖, impostos sobre vendas a estrangeiros (VAT/GST; nenhum MoR verificado aceita marketplace de terceiros) ⚖, PLD/KYC via provedor | Provedor adequado a marketplace, KYC do vendedor, política de reembolso, conciliação |

## 2. Privacidade e proteção de dados (internacional)
- **Leis aplicáveis [H] ⚖:** LGPD (Brasil); **GDPR/UK GDPR** se a plataforma oferece serviços a pessoas na UE/Reino Unido (art. 3(2) — provável, por ser internacional em inglês e espanhol), podendo exigir **representante na UE/UK** (art. 27) e registros de tratamento; leis estaduais dos EUA (ex.: CCPA/CPRA) provavelmente abaixo dos limiares no início. Definir no E-F1.3.
- **Papéis:** VibeGalaxy controladora de contas e uso; provedores (hospedagem, e-mail, pagamentos) operadores/suboperadores com DPA assinado; encarregado/DPO indicado (o titular pode exercer no início ⚖).
- **Inventário (MVP):** e-mail, nome, avatar, dados OAuth, idioma/país, avaliações/favoritos, eventos de interação pseudonimizados, logs técnicos (IP com retenção curta), verificação de domínio. **Sem dados sensíveis**; dados de cartão **nunca** passam pela plataforma.
- **Bases legais [H] ⚖:** contrato (conta, publicação); legítimo interesse (segurança, antifraude, métricas agregadas, rankings) com teste de balanceamento; consentimento (marketing, cookies não essenciais).
- **Direitos do titular:** exportação (JSON) e exclusão de conta pelo próprio usuário; resposta em até 15 dias (LGPD) / 1 mês (GDPR).
- **Contato com criadores (D-092):** o VibeGalaxy nunca mostra e-mails; a mensagem chega ao criador com `Reply-To` do remetente, e os endereços só se revelam se o criador responder. Limites por dia, palavras bloqueadas, "Isto é spam" por link assinado (90 dias) e bloqueio pela equipe. Mensagens guardadas 90 dias; saem com a conta e entram no "Baixar meus dados".
- **Textos publicados (D-091):** Termos, Privacidade, Regras de publicação e Direitos autorais em `apps/core/legal_texts/` (versão em `apps/core/legal.py`; mudança importante = nova data e novo aceite). Primeira versão escrita pela IA a partir deste documento; **revisão por advogado antes da abertura ao público** ⚖. Operador e e-mail de contato vêm do `.env`.
- **Minimização e retenção:** IP bruto ≤ 30 dias; eventos brutos 13 meses e depois só agregados; logs sem PII; contas inativas sem conteúdo removidas após aviso (prazo a definir).
- **Cookies/consentimento:** só essenciais + analytics sem cookies no MVP → sem banner de consentimento complexo [H ⚖ confirmar para UE]; qualquer pixel de publicidade futuro exige consentimento prévio.
- **Transferência internacional:** provedores com cláusulas-padrão (SCCs) e DPA; registrar onde cada dado está — inclusive o **serviço de tradução automática interna** da moderação, que recebe conteúdo de usuários.

## 3. Controles por fase e criticidade

Criticidade: **C** crítica (bloqueia produção) · **A** alta (antes do lançamento público) · **M** média (pode seguir com plano registrado).

| Fase / bloco | Controle | Crit. |
|---|---|---|
| **Fundação** | Repositório privado; proteção de branch; nenhum segredo versionado (varredura de segredos no CI); `.env.example` sem valores | C |
| | Gestão de segredos no provedor; segredos separados por ambiente; rotação documentada; menor privilégio em tokens de deploy | C |
| | Tipagem estática verificada no CI (type hints + verificador, ou equivalente da stack); validação de entrada por esquema em **toda** fronteira (formulários, rotas, webhooks, jobs) | C |
| | Headers: HSTS, CSP com nonce, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`, `frame-ancestors` | A |
| | Cadeia de fornecimento: lockfile obrigatório; instalação determinística; **scripts de instalação de dependências desabilitados** por padrão; atraso mínimo para versões novas (ex.: 7 dias) no bot de atualização; poucas dependências; auditoria no CI | C |
| | Logs estruturados sem PII; correlação por `requestId` | A |
| **Identidade** | Autenticação por biblioteca mantida (não caseira); link mágico de uso único com expiração ≤ 15 min; OAuth com `state`/PKCE | C |
| | Sessão em cookie `HttpOnly; Secure; SameSite=Lax`, rotação no login e em elevação de privilégio, expiração por inatividade, revogação de sessões | C |
| | Login com alternativa ao link mágico (passkey ou senha + OAuth) e segundo provedor de e-mail configurável — falha do e-mail não pode trancar usuários | A |
| | **MFA obrigatório** (TOTP/passkey; fora do beta fechado, obrigatório antes da abertura pública, D-072) para admin, moderador e — a partir da V2 — para alterar dados de recebimento; MFA opcional para todos | C |
| | RBAC (usuário, criador, **curador**, moderador, admin) + política central `can(ator, ação, recurso)` testada; verificação **no servidor** em toda ação | C |
| | Proteção contra enumeração de contas e força bruta (respostas uniformes, limite por IP e por conta) | A |
| **Catálogo e publicação** | **Isolamento entre criadores**: toda consulta de escrita/leitura privada filtrada por dono; testes de autorização horizontal (criador A não acessa B) | C |
| | Importação por URL com proteção **SSRF** (bloqueio de IPs privados/link-local/metadata, resolução DNS fixada, timeout, tamanho máximo, sem redirecionar para rede interna) | C |
| | Uploads de imagem: tipos permitidos por assinatura (não extensão), reprocessamento/strip de metadados, tamanho máximo, servidos de domínio de mídia separado | C |
| | Descrição em Markdown sanitizada por lista branca; nada de HTML do usuário | C |
| | Links externos: só `https`, normalização, verificação de reputação (API com termos de uso comercial), `rel="noopener noreferrer ugc"`, página de saída com aviso para domínios não verificados [H] | A |
| | Verificação de domínio com token aleatório por alvo (host, ou host + caminho em hospedagem compartilhada), revalidação periódica (antes da abertura pública) | A |
| **Publicação comunitária e reivindicação** | Modalidade **Oficial** exige a mesma prova de vínculo já no núcleo; prova de domínio usa a Public Suffix List (em subdomínio compartilhado — github.io, vercel.app etc. — a prova vale só para o subdomínio); reivindicação só com prova forte (OAuth de dono/admin do repositório, DNS/meta tag, arquivo no repositório) ou análise manual com evidência; transferência com atraso e notificação ao administrador anterior; contestação; histórico imutável | C |
| | Toda página comunitária com canal de correção/remoção e contato; publicação comunitária só para nível Padrão+; links apenas para fontes oficiais; conteúdo pago só para loja oficial/autorizada | C |
| | Dados pessoais de criadores vindos de terceiros (nome, login, avatar): mínimo necessário, nunca usados para marketing ou contato em massa; remoção atendida | A |
| | Importação: só domínios suportados, via API (sem scraping), segredos de API no servidor, limites por fonte, nada de execução de conteúdo importado | C |
| **Comunidade (complementos)** | Interruptores de comentários por página, idioma e global; pré-moderação para contas Nova; reavaliar comentários em páginas não reivindicadas na abertura pública. Comentários: Markdown restrito sanitizado, links `rel="ugc nofollow"`, limites por hora, restrições para contas novas, histórico de edição, ocultação por regra ponderada (não por contagem bruta) | C |
| | Proteção contra manipulação coordenada (votos, avaliações, denúncias) — `03-descoberta.md` §6 | A |
| **Descoberta e eventos** | Rate limit por ator e rota (busca, eventos); proteção contra raspagem abusiva (limites + WAF do provedor) | A |
| | Eventos pseudonimizados; sem IP bruto persistido; deduplicação | A |
| **Reputação e moderação** | Anti-abuso de avaliações (níveis de conta, `03-descoberta.md` §1/§6); Turnstile/desafio em cadastro, publicação e denúncia | A |
| | **Log de auditoria** append-only de ações de admin/moderação (quem, quando, o quê, campos alterados; **sem dados pessoais nem texto livre**, para não conflitar com a exclusão de conta — `04a-esquema-logico.md` §3.11) | C |
| **Lançamento público** | Revisão de segurança independente completa; verificação de headers; teste de restauração de backup; plano de resposta a incidentes publicado internamente; `security.txt` e canal de divulgação responsável | C |
| **Monetização direta (V1)** | Checkout hospedado pelo provedor (sem dados de cartão); webhooks com assinatura verificada, idempotência e reprocessamento; reconciliação de pedidos; rótulo de anúncio | C |
| **Comércio de terceiros (V2)** | KYC de vendedores pelo provedor; MFA para dados de recebimento; alterações de conta de recebimento com atraso/confirmação por e-mail; limites e retenção de repasse para contas novas; monitoramento de chargeback por vendedor; segregação de funções no admin financeiro | C |
| **Arquivos de terceiros (V2)** | Quarentena + varredura antivírus em worker isolado (sem rede de saída); hash SHA-256 publicado; downloads por URL assinada de curta duração; domínio de arquivos separado com `Content-Disposition: attachment`; versionamento + bloqueio contra exclusão (ver `08-operacao.md` §5); executáveis desktop só após política de assinatura de código | C |
| **Licenças e assinaturas (V3)** | Chaves assinadas (Ed25519) com rotação de chave; limites de ativação; revogação | A |

## 4. Requisitos de segurança antes de cada funcionalidade entrar em produção

| Funcionalidade | Não entra em produção sem |
|---|---|
| Cadastro/login | Biblioteca de auth mantida configurada conforme §3; MFA para papéis privilegiados; testes de sessão e de autorização; limites contra força bruta; revisão independente |
| Publicação de produto (oficial/comunitária/editorial) | SSRF testado; sanitização; uploads de imagem seguros; testes de isolamento entre criadores; moderação prévia ativa; proveniência registrada; canal de correção/remoção funcionando |
| Importação do GitHub | Só via API com cache/ETag e limites; nenhum segredo exposto; testes de URL maliciosa (SSRF, domínios não suportados) |
| Reivindicação | Provas testadas (inclusive tentativas de reivindicar projeto alheio); contestação; histórico imutável; revisão de segurança independente |
| Comentários e votos | Sanitização; limites; níveis de conta; ocultação ponderada; ferramentas de moderação prontas |
| Busca/eventos | Rate limit; ausência de PII nos eventos; consultas parametrizadas |
| Avaliações/denúncias | Níveis de conta; Turnstile; auditoria das ações de moderação; canal de contestação |
| Admin | MFA obrigatório; RBAC testado; auditoria; nenhuma ação destrutiva sem confirmação e registro |
| Pagamento à plataforma | Provedor aprovado (D-006); webhooks assinados e idempotentes; reconciliação; termos do anunciante ⚖; enquadramento fiscal definido ⚖ |
| Intermediação | Tudo acima + KYC, política de reembolso ⚖, contrato de vendedor ⚖, conciliação automática, monitoramento de fraude |
| Hospedagem de arquivos | Varredura + quarentena; integridade (hash); preservação com cópia independente e teste de restauração; política de direitos autorais ⚖ |

## 5. Confiança no conteúdo e nos criadores
- **Páginas comunitárias:** faixa "não administrada pelo criador"; sem logos/capturas de terceiros sem autorização (capas geradas pela plataforma); sem badges oficiais de lojas (só em páginas reivindicadas); sem monetização; aviso "não oficial" nas páginas de alternativas a marcas (`pesquisa/integracoes-e-termos.md`) ⚖.
- **Downloads:** nunca rotular arquivo como "seguro"; páginas não reivindicadas não linkam executáveis; reivindicação não é garantia de segurança — comunicação explícita das limitações da verificação.
- **Datasets:** proibidos dados pessoais; origem e licença declaradas; denúncia específica "contém dados pessoais" com quarentena automática.
- **Selos (MVP):** todo produto publicado passou por revisão humana; selos visíveis **Domínio verificado** e **Conta vinculada** ("verificado" fica reservado a domínio e, na V2, a KYC de vendedores — evita sinal de confiança enganoso), cada um com explicação do critério.
- **Autenticidade:** e-mail verificado + OAuth (MVP); domínio por meta tag/DNS TXT; KYC pelo provedor para quem recebe (V2).
- **Validação de produtos (MVP):** URL ativa, HTTPS, reputação do domínio (API com termos comerciais — a Safe Browsing Lookup gratuita é não comercial; avaliar Google Web Risk ou alternativa ⚖), duplicidade, checklist humano (descrição honesta, sem coleta abusiva de dados, licença declarada).
- **Isolamento de conteúdo não confiável:** demos embutidas (futuro) só em iframe `sandbox` em domínio separado; nenhuma execução de código de terceiros na infraestrutura da plataforma.
- **Riscos por formato (D-041):** planilhas e documentos podem conter **macros ou scripts** → atributo obrigatório "contém macros/scripts" visível na página e no card de detalhe, aviso em linguagem simples, nunca rótulo de "seguro"; livros/guias e jogos têm **risco maior de cópia de obra de terceiros e de conteúdo gerado em massa** → declaração de autoria/licença, verificação de duplicidade de título/autor e prioridade de retirada; páginas comunitárias de livros e jogos pagos apontam só para a loja oficial (Amazon, itch.io, Steam etc.).
- **Direitos autorais e PI:** declaração de titularidade/licença na publicação; canal de notificação com prazo; retirada e contestação; reincidência leva a banimento ⚖.
- **Fraude e avaliações falsas:** `03-descoberta.md` §6. **Denúncias (operador único):** denúncia de segurança coloca o produto em **quarentena automática** (oculto) até a análise; metas de resposta de **melhor esforço** declaradas nos termos (segurança 24 h, direitos autorais 72 h, demais 7 dias); limite de publicações por criador/dia e fila de moderação com teto (novas submissões aguardam quando a fila excede a capacidade); decisão motivada; uma contestação. Moderação em 3 idiomas apoiada por tradução automática interna (não publicada) ⚖.
- **Reembolsos e pagamentos (V2):** política simples e mensurável ⚖; nenhum dado de cartão na plataforma; chargebacks monitorados.

## 6. Políticas a redigir (com validação ⚖), em inglês, pt-BR e es
1. Termos de uso (consumidor e criador) — versão de referência em inglês, com regra de prevalência definida ⚖.
2. Política de privacidade e cookies (LGPD + GDPR).
3. Política de publicação e conteúdo (proibidos: malware, coleta oculta de dados, conteúdo ilícito, plágio, promessas enganosas, IA que imita pessoas reais sem consentimento etc.).
4. Diretrizes de avaliações. 5. Procedimento de direitos autorais (notificação e retirada). 6. (V1) Termos do anunciante. 7. (V2) Termos do vendedor, reembolso, licenças padrão.

## 7. Resposta a incidentes
1. **Detectar** (alertas de erro, uptime, anomalias de login/pagamento, relato externo via `security.txt`).
2. **Conter** (revogar sessões/tokens, desativar funcionalidade por *feature flag*, colocar produto em quarentena, modo somente leitura).
3. **Avaliar** (dados afetados, titulares, jurisdições) e **registrar** tudo com horário.
4. **Comunicar** ⚖: ANPD e titulares quando houver risco relevante (prazo regulamentar vigente); autoridade da UE em até 72 h se aplicável o GDPR; criadores afetados.
5. **Recuperar** (restaurar de backup, rotacionar segredos) e **aprender** (pós-incidente registrado em `.ia/problemas.md`).
Runbooks de emergência: `docs/08-operacao.md` §6.

## 8. Revisões de segurança planejadas
- Revisão independente (autor ≠ revisor) em: identidade, publicação/importação por URL, admin/moderação, pagamentos, arquivos.
- Checklist de prontidão antes do lançamento (bloco de lançamento no roadmap).
- Revisão periódica de dependências e permissões de provedores (trimestral).
