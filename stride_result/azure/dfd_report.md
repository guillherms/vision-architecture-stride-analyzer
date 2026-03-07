# STRIDE Threat Analysis (Fluxos)

## actor_user → external_entry_point

### Spoofing  
Descrição: Usuário malicioso pode se passar por um usuário legítimo.  
Impacto: Acesso indevido a funcionalidades e dados.  

Mitigações:
- Autenticação forte no ponto de entrada
- Proteção contra automação (rate limit/captcha quando aplicável)

### Tampering  
Descrição: Requisições podem ser modificadas em trânsito.  
Impacto: Execução de ações não autorizadas ou alteração de parâmetros.  

Mitigações:
- Criptografia em trânsito
- Assinatura/validação de integridade de payloads

### Denial of Service  
Descrição: Envio de alto volume de requisições ao ponto de entrada.  
Impacto: Indisponibilidade para usuários legítimos.  

Mitigações:
- Rate limiting e quotas por origem
- Proteções anti-abuso e timeouts


## edge_gateway → edge_portal

### Tampering  
Descrição: Mensagens internas podem ser alteradas se não houver validação.  
Impacto: Respostas incorretas e possível bypass de regras.  

Mitigações:
- Validação estrita de schema/contrato
- Autenticação mútua entre componentes

### Information Disclosure  
Descrição: Dados sensíveis podem vazar em headers/logs/respostas.  
Impacto: Exposição de tokens, identificadores e informações de sessão.  

Mitigações:
- Minimização de dados trafegados
- Redação/mascara em logs e respostas

### Denial of Service  
Descrição: Solicitações excessivas podem sobrecarregar o portal.  
Impacto: Lentidão ou indisponibilidade do portal.  

Mitigações:
- Circuit breaker e limites de concorrência
- Cache e controles de backpressure


## edge_gateway → integration_orchestrator

### Spoofing  
Descrição: Um emissor indevido pode tentar chamar o orquestrador como se fosse o gateway.  
Impacto: Execução de fluxos internos sem autorização.  

Mitigações:
- Autenticação serviço-a-serviço
- Autorização por identidade/escopo

### Tampering  
Descrição: Parâmetros de orquestração podem ser manipulados.  
Impacto: Chamada a destinos/ações não previstas.  

Mitigações:
- Validação de entradas e allowlist de operações
- Assinatura/controle de integridade do contexto

### Denial of Service  
Descrição: Gateway pode saturar o orquestrador com picos de chamadas.  
Impacto: Falha em cascata e indisponibilidade.  

Mitigações:
- Rate limit interno e fila/buffer
- Timeouts e retries com política controlada


## edge_gateway → security_identity_provider

### Spoofing  
Descrição: Tentativa de se passar por cliente confiável no provedor de identidade.  
Impacto: Emissão de tokens indevidos.  

Mitigações:
- Credenciais de cliente protegidas e rotacionadas
- Validação de client/redirect/escopos

### Information Disclosure  
Descrição: Tokens/códigos podem ser expostos durante a troca.  
Impacto: Sequestro de sessão e acesso indevido.  

Mitigações:
- Criptografia em trânsito
- Evitar exposição de tokens em logs/URLs

### Denial of Service  
Descrição: Volume alto de autenticações pode degradar o provedor.  
Impacto: Falha de login e interrupção do serviço.  

Mitigações:
- Cache/validação local quando aplicável
- Rate limit e backoff nas tentativas


## edge_portal → actor_user

### Information Disclosure  
Descrição: Portal pode retornar dados sensíveis além do necessário.  
Impacto: Vazamento de informações do usuário/negócio.  

Mitigações:
- Controle de acesso e filtragem por autorização
- Revisão de conteúdo e headers de segurança

### Tampering  
Descrição: Conteúdo entregue pode ser manipulado se não protegido.  
Impacto: Injeção de conteúdo malicioso no cliente.  

Mitigações:
- Criptografia em trânsito
- Assinatura/integridade de conteúdo estático quando aplicável

### Repudiation  
Descrição: Usuário pode negar ações feitas via portal se não houver trilha.  
Impacto: Dificuldade de auditoria e investigação.  

Mitigações:
- Logs de auditoria com correlação de requisições
- Carimbo de tempo e retenção adequada


## edge_portal → external_web_service

### Spoofing  
Descrição: Portal pode se conectar a serviço falso se não validar o destino.  
Impacto: Roubo de dados e respostas manipuladas.  

Mitigações:
- Validação de identidade do serviço remoto
- Allowlist de endpoints/hosts

### Information Disclosure  
Descrição: Portal pode enviar dados desnecessários ao serviço externo.  
Impacto: Exposição de PII/tokens para terceiros.  

Mitigações:
- Minimização de dados e segregação por finalidade
- Tokenização/escopos mínimos

### Tampering  
Descrição: Respostas do serviço externo podem ser alteradas e propagadas.  
Impacto: Exibição de informações incorretas ou conteúdo malicioso.  

Mitigações:
- Validação de schema e sanitização
- Tratamento de erros e confiança zero em payload externo


## external_entry_point → edge_gateway

### Spoofing  
Descrição: Chamadas podem vir de origem não confiável se o gateway aceitar indevidamente.  
Impacto: Acesso não autorizado à camada interna.  

Mitigações:
- Autenticação/validação de origem no gateway
- Regras de autorização por rota/escopo

### Tampering  
Descrição: Requisições podem ser alteradas antes de chegar ao gateway.  
Impacto: Execução de operações com parâmetros adulterados.  

Mitigações:
- Criptografia em trânsito
- Validação de integridade e assinatura quando aplicável

### Denial of Service  
Descrição: Ponto de entrada pode encaminhar tráfego excessivo ao gateway.  
Impacto: Degradação/queda do gateway e serviços a jusante.  

Mitigações:
- Rate limiting no gateway
- Limites de tamanho de requisição e timeouts


## external_entry_point → security_identity_provider

### Spoofing  
Descrição: Atacante pode tentar abusar do fluxo de autenticação como cliente legítimo.  
Impacto: Tokens emitidos para entidade errada.  

Mitigações:
- Validação rígida de cliente/redirect e escopos
- Detecção de anomalias e bloqueios

### Repudiation  
Descrição: Falta de evidências pode impedir atribuição de ações de autenticação.  
Impacto: Investigação e resposta a incidentes prejudicadas.  

Mitigações:
- Logs de auditoria no provedor e correlação por ID
- Retenção e proteção de logs

### Denial of Service  
Descrição: Explosão de tentativas de login pode sobrecarregar o provedor.  
Impacto: Indisponibilidade de autenticação para todos.  

Mitigações:
- Rate limit e bloqueio progressivo
- Backoff e desafios adicionais em casos suspeitos


## external_web_service → edge_portal

### Tampering  
Descrição: Serviço externo pode enviar payload inesperado ao portal.  
Impacto: Quebra de fluxo, injeções e comportamento indevido.  

Mitigações:
- Validação estrita e sanitização de respostas
- Isolamento de parsing e limites de payload

### Information Disclosure  
Descrição: Serviço externo pode induzir o portal a expor dados em mensagens de erro.  
Impacto: Vazamento de detalhes internos e dados sensíveis.  

Mitigações:
- Tratamento de erro padronizado sem detalhes
- Redação de informações sensíveis

### Denial of Service  
Descrição: Respostas lentas/grandes podem consumir recursos do portal.  
Impacto: Lentidão e indisponibilidade para usuários.  

Mitigações:
- Timeouts e limites de tamanho
- Circuit breaker para dependência externa


## integration_orchestrator → edge_gateway

### Spoofing  
Descrição: Chamadas de retorno podem ser falsificadas como se fossem do orquestrador.  
Impacto: Gateway executa ações internas indevidas.  

Mitigações:
- Autenticação mútua entre serviços
- Autorização por identidade e rota

### Tampering  
Descrição: Contexto de orquestração pode ser alterado no retorno.  
Impacto: Decisões incorretas e possíveis bypasses.  

Mitigações:
- Assinatura/validação de integridade do contexto
- Validação de schema e campos obrigatórios

### Denial of Service  
Descrição: Orquestrador pode gerar picos de callbacks ao gateway.  
Impacto: Saturação do gateway e degradação global.  

Mitigações:
- Controle de concorrência e fila
- Rate limit interno


## integration_orchestrator → edge_portal

### Information Disclosure  
Descrição: Orquestrador pode enviar dados além do necessário ao portal.  
Impacto: Exposição de dados internos ao usuário final.  

Mitigações:
- Contratos de resposta mínimos
- Revisão de autorização por campo (field-level)

### Tampering  
Descrição: Dados agregados podem ser adulterados antes de chegar ao portal.  
Impacto: Usuário recebe informações incorretas ou maliciosas.  

Mitigações:
- Validação de integridade e schema
- Sanitização antes de renderizar

### Denial of Service  
Descrição: Respostas pesadas podem degradar o portal.  
Impacto: Lentidão/indisponibilidade da interface.  

Mitigações:
- Paginação/limites de payload
- Cache e timeouts


## integration_orchestrator → external_backend_service

### Spoofing  
Descrição: Orquestrador pode se conectar a backend falso se não houver validação.  
Impacto: Exfiltração de dados e respostas maliciosas.  

Mitigações:
- Validação de identidade do serviço remoto
- Allowlist de destinos

### Tampering  
Descrição: Respostas do backend podem ser manipuladas e propagadas.  
Impacto: Decisões de negócio incorretas e dados corrompidos.  

Mitigações:
- Validação de schema e regras de negócio
- Assinatura/controle de integridade quando aplicável

### Denial of Service  
Descrição: Dependência externa lenta pode travar o orquestrador.  
Impacto: Indisponibilidade de fluxos e efeito cascata.  

Mitigações:
- Circuit breaker e timeouts
- Retries com limites e fallback


## integration_orchestrator → external_saas_service

### Information Disclosure  
Descrição: Envio de dados sensíveis para serviço SaaS além do necessário.  
Impacto: Exposição a terceiros e risco de compliance.  

Mitigações:
- Minimização/anonimização de dados
- Escopos mínimos e segregação de dados

### Spoofing  
Descrição: Serviço SaaS falso pode receber chamadas se o destino não for validado.  
Impacto: Roubo de credenciais/dados e respostas enganosas.  

Mitigações:
- Validação de identidade do serviço remoto
- Allowlist de endpoints e rotação de segredos

### Denial of Service  
Descrição: Falhas/latência do SaaS podem bloquear o orquestrador.  
Impacto: Fluxos críticos indisponíveis.  

Mitigações:
- Timeouts, circuit breaker e fallback
- Filas e processamento assíncrono quando possível


---

# STRIDE Threat Analysis (Componentes)

## actor_user

Ameaças:
- STRIDE: Spoofing  
  descrição curta: Usuário pode usar credenciais de terceiros para agir como outro.
- STRIDE: Repudiation  
  descrição curta: Pode negar ações realizadas se não houver auditoria/correlação.
- STRIDE: Tampering  
  descrição curta: Pode manipular requisições enviadas ao sistema (parâmetros/headers).

## edge_gateway

Ameaças:
- STRIDE: Spoofing  
  descrição curta: Aceitar chamadas sem validação forte de identidade/origem.
- STRIDE: Tampering  
  descrição curta: Encaminhar requisições adulteradas para serviços internos.
- STRIDE: Denial of Service  
  descrição curta: Ser sobrecarregado por tráfego de entrada e causar falha em cascata.

## edge_portal

Ameaças:
- STRIDE: Information Disclosure  
  descrição curta: Expor dados sensíveis em respostas, erros ou logs.
- STRIDE: Tampering  
  descrição curta: Consumir conteúdo externo não sanitizado e refletir ao usuário.
- STRIDE: Denial of Service  
  descrição curta: Ficar indisponível por picos, payloads grandes ou dependências lentas.

## external_backend_service

Ameaças:
- STRIDE: Spoofing  
  descrição curta: Ser chamado por cliente não autorizado fingindo ser o orquestrador.
- STRIDE: Information Disclosure  
  descrição curta: Retornar dados sensíveis sem controles adequados.
- STRIDE: Denial of Service  
  descrição curta: Indisponibilidade/latência impactar fortemente o orquestrador.

## external_entry_point

Ameaças:
- STRIDE: Spoofing  
  descrição curta: Receber tráfego de agentes maliciosos se não validar identidade.
- STRIDE: Denial of Service  
  descrição curta: Ser alvo de inundação de requisições e repassar carga ao gateway.
- STRIDE: Tampering  
  descrição curta: Permitir manipulação de conteúdo antes de encaminhar ao gateway.

## external_saas_service

Ameaças:
- STRIDE: Information Disclosure  
  descrição curta: Receber dados excessivos enviados pelo orquestrador.
- STRIDE: Repudiation  
  descrição curta: Falta de evidências/auditoria dificulta rastrear ações executadas.
- STRIDE: Denial of Service  
  descrição curta: Indisponibilidade afetar fluxos dependentes do orquestrador.

## external_web_service

Ameaças:
- STRIDE: Tampering  
  descrição curta: Enviar respostas malformadas/maliciosas consumidas pelo portal.
- STRIDE: Information Disclosure  
  descrição curta: Induzir exposição de dados via erros ou conteúdo retornado.
- STRIDE: Denial of Service  
  descrição curta: Responder lentamente e degradar o portal por dependência externa.

## integration_orchestrator

Ameaças:
- STRIDE: Elevation of Privilege  
  descrição curta: Orquestrar chamadas além do permitido se autorização for fraca por operação.
- STRIDE: Tampering  
  descrição curta: Propagar/combinar dados adulterados entre múltiplas integrações.
- STRIDE: Denial of Service  
  descrição curta: Ser afetado por falhas/latência de serviços externos e parar fluxos.

## security_identity_provider

Ameaças:
- STRIDE: Spoofing  
  descrição curta: Emissão de tokens se validações de cliente/fluxo forem insuficientes.
- STRIDE: Information Disclosure  
  descrição curta: Vazamento de tokens/códigos por respostas, logs ou redirecionamentos.
- STRIDE: Denial of Service  
  descrição curta: Ser saturado por tentativas de autenticação e derrubar logins.


---

# Observações de arquitetura

- Componentes expostos (sem boundary):
  - actor_user
  - external_backend_service
  - external_entry_point
  - external_saas_service
  - external_web_service
  - security_identity_provider

- Componentes internos:
  - edge_gateway (boundary_resource_group)
  - edge_portal (boundary_resource_group)
  - integration_orchestrator (boundary_resource_group)

- Possíveis superfícies de ataque:
  - Fluxos entre componentes sem boundary e componentes internos (external_entry_point → edge_gateway; integrações do integration_orchestrator com serviços externos)
  - Autenticação e troca de tokens (fluxos com security_identity_provider)
  - Consumo de conteúdo/integração externa no portal (edge_portal ↔ external_web_service)
  - Pontos suscetíveis a DoS por dependências externas e encadeamento de chamadas (gateway/orchestrator/portal)