# STRIDE Threat Analysis (Fluxos)

## actor_user → edge_ddos_protection

### Spoofing
Descrição: Origem do tráfego pode ser falsificada para parecer um usuário legítimo.  
Impacto: Tráfego malicioso passa pelos controles iniciais e segue para os serviços internos.  

Mitigações:
- Autenticação forte no aplicativo (não confiar em IP/origem)
- Rate limiting e validação de sessão/token no backend

### Denial of Service
Descrição: Envio de alto volume de requisições para saturar a borda.  
Impacto: Indisponibilidade para usuários legítimos e degradação de desempenho.  

Mitigações:
- Limites por IP/identidade e desafios adaptativos
- Monitoramento e auto-bloqueio por anomalia

---

## edge_ddos_protection → edge_cdn

### Tampering
Descrição: Requisições podem ser alteradas no caminho (headers/parâmetros) antes de chegar ao CDN.  
Impacto: Cache poisoning, bypass de regras e comportamento inesperado no serviço.  

Mitigações:
- TLS fim-a-fim e validação de integridade de headers
- Normalização/validação estrita de requests no próximo salto

### Denial of Service
Descrição: Tráfego volumoso repassado pode sobrecarregar o CDN.  
Impacto: Indisponibilidade e aumento de latência nas entregas.  

Mitigações:
- Proteções de absorção e limites de encaminhamento
- Alertas e políticas de bloqueio/filtragem por padrão de ataque

---

## edge_cdn → edge_waf

### Spoofing
Descrição: Um cliente pode tentar se passar pelo CDN ao acessar o WAF diretamente.  
Impacto: Controles assumidos como “tráfego confiável” podem ser burlados.  

Mitigações:
- Restringir origem aceita (allowlist de origem) e exigir autenticação mútua entre componentes
- Validar headers de origem com assinatura/validação no WAF

### Tampering
Descrição: Manipulação de headers que afetam inspeção e roteamento (ex.: host, forwarding).  
Impacto: Bypass de regras do WAF e exposição do backend.  

Mitigações:
- Remover/reescrever headers sensíveis no ponto de entrada
- Regras de WAF com normalização e validação canônica

---

## edge_cdn → compute_load_balancer

### Information Disclosure
Descrição: Dados sensíveis podem trafegar e ser expostos se não houver proteção adequada no trânsito.  
Impacto: Vazamento de credenciais, tokens ou dados de sessão.  

Mitigações:
- TLS forte e políticas de segurança de transporte
- Minimizar dados sensíveis em headers/cookies; rotação de tokens

### Denial of Service
Descrição: Pico de tráfego do CDN pode saturar o balanceador público.  
Impacto: Interrupção do acesso ao serviço e cascata para a camada de computação.  

Mitigações:
- Rate limiting no balanceador e limites por rota
- Monitoramento de saturação e políticas de proteção por camada

---

## compute_service → data_cache

### Tampering
Descrição: Escritas/leituras podem ser manipuladas para inserir valores incorretos no cache.  
Impacto: Respostas incorretas, fraude lógica e inconsistência de dados.  

Mitigações:
- Autenticação/autorização forte do cliente do cache e segregação de rede
- Validação de dados e uso de TTL/namespace por aplicação

### Elevation of Privilege
Descrição: Serviço pode acessar chaves/segmentos de cache além do necessário por permissões excessivas.  
Impacto: Acesso indevido a dados de outras funções/tenant.  

Mitigações:
- Princípio do menor privilégio para acesso ao cache
- Segmentação (namespaces) e controles por identidade do serviço

---

## compute_service → data_database

### Injection/Tampering (Tampering)
Descrição: Entrada não validada pode alterar comandos/consultas e modificar dados.  
Impacto: Corrupção de dados e alterações não autorizadas em registros.  

Mitigações:
- Consultas parametrizadas e validação de input
- Privilégios mínimos na conta de acesso ao banco (RBAC)

### Repudiation
Descrição: Operações no banco podem não ser atribuíveis a uma identidade/ação específica.  
Impacto: Dificuldade de auditoria e investigação de mudanças indevidas.  

Mitigações:
- Auditoria de queries/alterações com identidade do serviço e correlação de requisição
- Logs imutáveis e retenção adequada

### Information Disclosure
Descrição: Leitura não autorizada via permissões amplas ou consultas indevidas.  
Impacto: Vazamento de dados persistentes sensíveis.  

Mitigações:
- Controle de acesso por função/tabela e mascaramento quando aplicável
- Criptografia em trânsito e em repouso; rotação de credenciais

---

# STRIDE Threat Analysis (Componentes)

## actor_user
Ameaças:
- STRIDE: Spoofing  
  Usuário pode se passar por outro por roubo/reuso de credenciais.
- STRIDE: Repudiation  
  Ações podem ser negadas se não houver trilha de auditoria associada à identidade.
- STRIDE: Denial of Service  
  Pode automatizar tráfego abusivo para degradar o serviço.

## backup_service
Ameaças:
- STRIDE: Information Disclosure  
  Backups podem expor dados se acessíveis por permissões excessivas.
- STRIDE: Tampering  
  Backups podem ser alterados, comprometendo restauração confiável.
- STRIDE: Elevation of Privilege  
  Credenciais do serviço podem permitir acesso ampliado a dados/armazenamento.

## communication_service
Ameaças:
- STRIDE: Information Disclosure  
  Mensagens/dados podem vazar por configuração incorreta de acesso.
- STRIDE: Spoofing  
  Produtores/consumidores podem ser falsificados sem autenticação forte.
- STRIDE: Denial of Service  
  Enfileiramento/entrega pode ser saturado por volume anormal.

## compute_load_balancer
Ameaças:
- STRIDE: Denial of Service  
  Componente público pode ser saturado por tráfego excessivo.
- STRIDE: Spoofing  
  Tráfego pode fingir ser de origem “confiável” via headers/encaminhamento.
- STRIDE: Information Disclosure  
  Metadados de roteamento/headers podem vazar informações sobre o backend.

## compute_service
Ameaças:
- STRIDE: Elevation of Privilege  
  Comprometimento do serviço pode permitir acesso a recursos internos além do necessário.
- STRIDE: Tampering  
  Alteração de lógica/configuração pode mudar comportamentos e regras de validação.
- STRIDE: Information Disclosure  
  Logs/erros podem expor segredos, tokens ou dados sensíveis.

## data_cache
Ameaças:
- STRIDE: Tampering  
  Valores podem ser envenenados, retornando dados incorretos.
- STRIDE: Information Disclosure  
  Cache pode expor dados se acessível indevidamente na rede privada.
- STRIDE: Denial of Service  
  Exaustão de memória/chaves pode degradar o sistema.

## data_database
Ameaças:
- STRIDE: Information Disclosure  
  Vazamento de dados por acesso indevido ou consultas amplas.
- STRIDE: Tampering  
  Alteração não autorizada de registros e esquemas.
- STRIDE: Denial of Service  
  Consultas pesadas/locks podem indisponibilizar o banco.

## data_storage
Ameaças:
- STRIDE: Information Disclosure  
  Objetos/arquivos podem ficar acessíveis por políticas permissivas.
- STRIDE: Tampering  
  Conteúdo pode ser modificado, afetando integridade de artefatos/dados.
- STRIDE: Repudiation  
  Alterações podem não ser rastreáveis sem trilhas de auditoria.

## edge_cdn
Ameaças:
- STRIDE: Information Disclosure  
  Cache pode servir conteúdo sensível indevidamente por regras de cache incorretas.
- STRIDE: Tampering  
  Cache poisoning pode induzir entrega de conteúdo alterado.
- STRIDE: Denial of Service  
  Saturação por requisições pode afetar disponibilidade.

## edge_ddos_protection
Ameaças:
- STRIDE: Denial of Service  
  Ataques volumétricos podem exceder a capacidade de mitigação.
- STRIDE: Spoofing  
  Tráfego com origem falsificada pode dificultar detecção/filtragem.
- STRIDE: Repudiation  
  Sem telemetria adequada, eventos podem não ser rastreados com precisão.

## edge_waf
Ameaças:
- STRIDE: Tampering  
  Regras podem ser contornadas via encoding/normalização inconsistente.
- STRIDE: Spoofing  
  Acesso direto ao WAF fingindo ser tráfego do CDN pode burlar premissas.
- STRIDE: Denial of Service  
  Alto volume pode causar degradação na inspeção e aumento de latência.

## obs_audit
Ameaças:
- STRIDE: Tampering  
  Logs podem ser alterados/apagados, quebrando cadeia de auditoria.
- STRIDE: Information Disclosure  
  Logs podem conter dados sensíveis (tokens, PII) e vazar.
- STRIDE: Denial of Service  
  Excesso de eventos pode esgotar armazenamento/ingestão e perder visibilidade.

## obs_monitoring
Ameaças:
- STRIDE: Information Disclosure  
  Métricas/traces podem expor detalhes internos e dados sensíveis.
- STRIDE: Tampering  
  Telemetria pode ser manipulada para ocultar incidentes.
- STRIDE: Denial of Service  
  Sobrecarga de métricas pode degradar coleta e alertas.

## security_key_management
Ameaças:
- STRIDE: Elevation of Privilege  
  Acesso indevido a chaves permite ampliar controle sobre dados e serviços.
- STRIDE: Information Disclosure  
  Exposição de material criptográfico compromete confidencialidade.
- STRIDE: Denial of Service  
  Indisponibilidade impede operações criptográficas e afeta todo o sistema.

---

# Observações de arquitetura

- Componentes expostos (sem boundary):
  - actor_user
  - edge_cdn
  - edge_ddos_protection
  - edge_waf

- Componentes internos:
  - backup_service, communication_service
  - compute_load_balancer
  - compute_service
  - data_cache, data_database, data_storage
  - obs_audit, obs_monitoring
  - security_key_management

- Possíveis superfícies de ataque:
  - Cadeia de entrada pública: actor_user → edge_ddos_protection → edge_cdn → edge_waf/compute_load_balancer
  - Ponto público no boundary_subnet_public: compute_load_balancer
  - Acessos laterais na rede privada: compute_service → data_cache/data_database/data_storage
  - Observabilidade e chaves como alvos de alto impacto: obs_audit/obs_monitoring/security_key_management