# Refatoração Arquitetural Automatizada — Skill `refactor-arch`

Documentação do desafio de criação de uma Skill agnóstica de tecnologia para análise, auditoria de arquitetura/código e refatoração automatizada para o padrão **MVC (Model-View-Controller)**.

---

## Sumário

1. [Análise Manual](#análise-manual)
2. [Construção da Skill](#construção-da-skill)
3. [Resultados](#resultados)
4. [Como Executar](#como-executar)

---

## Análise Manual

Levantamento manual dos problemas arquiteturais, de segurança e de qualidade de código nos três projetos-alvo antes da construção da skill.

### 1. `code-smells-project` (Python / Flask — API de E-commerce)

| # | Severidade | Problema / Anti-pattern | Arquivo / Linhas | Justificativa de Relevância |
|---|---|---|---|---|
| 1 | `CRITICAL` | SQL Injection | `models.py:105` | Os parâmetros recebidos da requisição são concatenados diretamente na string SQL sem queries parametrizadas. |
| 2 | `MEDIUM` | Queries N+1 aninhadas | `models.py:171` | Para cada pedido retornado, o código abre um cursor2 para buscar itens_pedido e, dentro do loop de itens, abre um cursor3 para consultar o nome de cada produto individualmente causando gargalo de performance. |
| 3 | `MEDIUM` | Duplicação de código | `controllers.py:24,64` | As funções criar_produto e atualizar_produto duplicam as verificações de nome, preco e estoque. |
| 4 | `LOW` | Magic Number | `models.py:257-262` | Faixas de faturamento (10000, 5000, 1000) e percentuais de desconto (0.1, 0.05, 0.02) estão definidas como literais no código, sem constantes nomeadas. |
| 5 | `LOW` | Nomenclatura de variáveis ruins | `models.py:219,223` | Variáveis como cursor2 e cursor3 reduzem a clareza do código. |

### 2. `ecommerce-api-legacy` (Node.js / Express — LMS API com Checkout)

| # | Severidade | Problema / Anti-pattern | Arquivo / Linhas | Justificativa de Relevância |
|---|---|---|---|---|
| 1 | `CRITICAL` | Credenciais hardcoded | `utils.js:2-5` | Credenciais estão hardcoded no código. Por exemplo: dbPass: "senha_super_secreta_prod_123". |
| 2 | `MEDIUM` | Queries N+1 aninhadas | `AppManager.js:37-64` | Várias queries aninhadas N+1 gera sobrecarga desnecessária de I/O no banco causando gargalo de performance. |
| 3 | `MEDIUM` | Validação ausente | `AppManager.js:131` | Na rota DELETE /api/users/:id o parametro id não é validado. |
| 4 | `LOW` | Magic Number | `utils:19-22` | A função badCrypto usa números mágicos sem constantes nomeadas: 10000 (iterações), 2 (trecho do Base64) e 10 (tamanho final do retorno). |
| 5 | `LOW` | Nomenclatura de variáveis ruins | `AppManager:29-33` | O payload e as variáveis locais usam abreviações que reduzem a clareza do códgo. Por exemplo: u (req.body.usr), e (req.body.eml), p (req.body.pwd), cid (req.body.c_id) e cc (req.body.card). |

### 3. `task-manager-api` (Python / Flask — API de Task Manager)

| # | Severidade | Problema / Anti-pattern | Arquivo / Linhas | Justificativa de Relevância |
|---|---|---|---|---|
| 1 | `CRITICAL` | Credenciais hardcoded | `app.py:13` | Exposição de SECRET_KEY = 'super-secret-key-123' hardcoded no código. |
| 2 | `MEDIUM` | Queries N+1 aninhadas | `task_routes.py:12-63` | Em GET /tasks, o código busca todas as tarefas com Task.query.all() e, dentro do loop, dispara queries individuais para User.query.get(t.user_id) e Category.query.get(t.category_id). |
| 3 | `MEDIUM` | Duplicação de código | `vários` | A lógica que verifica se o status é diferente de 'done' e 'cancelled' está repetida manualmente em task_routes.py, user_routes.py e report_routes.py, mesmo já existindo o método Task.is_overdue() em task.py. |
| 4 | `LOW` | Magic Number | `task_routers.py:96,99` | Limites numéricos literais usados diretamente nas rotas. Por exemplo: 3, 200. |
| 5 | `LOW` | Nomenclatura de variáveis ruins | `category.py:14` | Variável d sendo usada reduzindo a clareza do código. |

---

## Construção da Skill

### Decisões de Design (`SKILL.md` e Arquivos de Referência)

_Descreva como o `SKILL.md` foi estruturado nas 3 fases (Análise, Auditoria com confirmação humana e Refatoração com validação) e como as responsabilidades foram divididas entre os arquivos de referência:_

```text
refactor-arch/
├── SKILL.md
└── references/
    ├── ...
```

- **`SKILL.md`:** _TODO_
- **Análise de projeto:** _TODO_
- **Catálogo de anti-patterns:** _TODO_
- **Template de relatório:** _TODO_
- **Guidelines de arquitetura (MVC):** _TODO_
- **Playbook de refatoração:** _TODO_

### Catálogo de Anti-patterns Incluídos

| # | Anti-pattern | Severidade | Motivo da Inclusão |
|---|---|---|---|
| 1 | _TODO_ | `CRITICAL` | _TODO_ |
| 2 | _TODO_ | `CRITICAL` | _TODO_ |
| 3 | _TODO_ | `HIGH` | _TODO_ |
| 4 | _TODO_ | `HIGH` | _TODO_ |
| 5 | _TODO_ | `MEDIUM` | _TODO_ |
| 6 | _TODO_ | `MEDIUM` | _TODO_ |
| 7 | _TODO (ex: APIs Deprecated)_ | `MEDIUM` / `LOW` | _TODO_ |
| 8 | _TODO_ | `LOW` | _TODO_ |

### Garantia de Agnosticismo de Tecnologia

_Explique quais estratégias e heurísticas foram usadas para que a skill funcione tanto em Python/Flask quanto em Node.js/Express (e em projetos monolíticos vs. parcialmente estruturados) sem acoplamento a uma única linguagem ou framework:_

- _TODO_

### Desafios Encontrados e Soluções

- **Desafio 1:** _TODO_
  - **Solução:** _TODO_
- **Desafio 2:** _TODO_
  - **Solução:** _TODO_

---

## Resultados

### Resumo dos Relatórios de Auditoria

| Projeto | Stack | `CRITICAL` | `HIGH` | `MEDIUM` | `LOW` | Total de Findings | Relatório Completo |
|---|---|---:|---:|---:|---:|---:|---|
| `code-smells-project` | Python / Flask | 4 | 4 | 3 | 3 | **14** | `reports/audit-project-1.md` |
| `ecommerce-api-legacy` | Node.js / Express | 3 | 4 | 3 | 3 | **13** | `reports/audit-project-2.md` |
| `task-manager-api` | Python / Flask | 0 | 0 | 0 | 0 | **0** | `reports/audit-project-3.md` |

---

### Comparação Antes / Depois da Estrutura dos Projetos

#### 1. `code-smells-project`

**Antes:**
```text
code-smells-project/
├── app.py
├── controllers.py
├── models.py
├── database.py
└── requirements.txt
```

**Depois:**
```text
code-smells-project/
├── app.py                        # Factory & composition root enxuto
├── database.py                   # Conexão por request (flask.g), PRAGMA foreign_keys, schema e seed com hash
├── requirements.txt
├── config/
│   ├── __init__.py
│   ├── settings.py               # Variáveis de ambiente (SECRET_KEY, DEBUG, HOST, PORT, CORS_ORIGINS)
│   └── constants.py              # Constantes de domínio, faixas de desconto, limites e status
├── models/
│   ├── __init__.py
│   ├── produto_model.py          # Queries parametrizadas de produtos
│   ├── usuario_model.py          # Projeção segura sem senha e verificação de hash
│   ├── pedido_model.py           # LEFT JOIN, batch IN (...) e transações atômicas
│   ├── relatorio_model.py        # Agregação SQL única de métricas de vendas
│   ├── health_model.py           # Contagens de saúde do banco
│   └── admin_model.py            # Operações administrativas transacionais
├── controllers/
│   ├── __init__.py
│   ├── produto_controller.py
│   ├── usuario_controller.py
│   ├── pedido_controller.py
│   ├── relatorio_controller.py
│   ├── health_controller.py
│   └── admin_controller.py
├── views/
│   ├── __init__.py               # Registro centralizado de Blueprints
│   ├── produto_routes.py
│   ├── usuario_routes.py
│   ├── pedido_routes.py
│   ├── relatorio_routes.py
│   ├── health_routes.py
│   └── admin_routes.py
├── middlewares/
│   ├── __init__.py
│   ├── error_handler.py          # Exceções tipadas (AppError) e handlers JSON centralizados
│   └── auth_middleware.py        # Decorator require_admin com token Bearer assinado
└── utils/
    ├── __init__.py
    ├── validators.py             # Validações reutilizáveis de payloads e query params
    ├── security.py               # PBKDF2-HMAC-SHA256 (werkzeug) e tokens assinados (itsdangerous)
    └── responses.py              # Envelopes padronizados de resposta JSON
```

#### 2. `ecommerce-api-legacy`

**Antes:**
```text
ecommerce-api-legacy/
├── src/
│   ├── app.js
│   ├── AppManager.js
│   └── utils.js
├── api.http
└── package.json
```

**Depois:**
```text
ecommerce-api-legacy/
├── api.http
├── package.json
└── src/
    ├── app.js                        # Composition root com DI, init assíncrono e graceful shutdown
    ├── config/
    │   ├── settings.js               # Variáveis de ambiente e constantes de domínio
    │   └── database.js               # Wrapper Promise sqlite3, transações, PRAGMA foreign_keys e ON DELETE CASCADE
    ├── models/
    │   ├── userModel.js
    │   ├── courseModel.js
    │   ├── enrollmentModel.js
    │   ├── paymentModel.js
    │   ├── auditLogModel.js
    │   └── reportModel.js            # Relatório financeiro em um único LEFT JOIN
    ├── controllers/
    │   ├── checkoutController.js     # Checkout transacional com cartão mascarado nos logs
    │   ├── reportController.js       # Agregação de relatório financeiro
    │   └── userController.js         # Deleção com validação de ID e 404
    ├── routes/
    │   ├── index.js                  # Agregador de routers sob /api
    │   ├── checkoutRoutes.js
    │   ├── reportRoutes.js
    │   └── userRoutes.js
    ├── middlewares/
    │   ├── errorHandler.js           # AppError, asyncHandler, 404 e errorHandler JSON centralizado
    │   └── requestLogger.js          # Log estruturado de requisições HTTP
    └── utils/
        ├── crypto.js                 # crypto.scryptSync + randomBytes(16) + timingSafeEqual
        ├── validators.js             # Validação de payload de checkout e IDs positivos
        └── logger.js                 # Logger JSON estruturado e mascaramento de cartão
```

#### 3. `task-manager-api`

**Antes:**
```text
task-manager-api/
├── app.py
├── database.py
├── seed.py
├── requirements.txt
├── models/
├── routes/
├── services/
└── utils/
```

**Depois:**
```text
task-manager-api/
└── _TODO_
```

---

### Checklists de Validação

#### Projeto 1 — `code-smells-project`

**Fase 1 — Análise**
- [x] Linguagem detectada corretamente
- [x] Framework detectado corretamente
- [x] Domínio da aplicação descrito corretamente
- [x] Número de arquivos analisados condiz com a realidade

**Fase 2 — Auditoria**
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados
- [x] Detecção de APIs deprecated incluída (se aplicável)
- [x] Skill pausa e pede confirmação antes da Fase 3

**Fase 3 — Refatoração**
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para visualização ou roteamento
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado
- [x] Entry point claro
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente

#### Projeto 2 — `ecommerce-api-legacy`

**Fase 1 — Análise**
- [x] Linguagem detectada corretamente
- [x] Framework detectado corretamente
- [x] Domínio da aplicação descrito corretamente
- [x] Número de arquivos analisados condiz com a realidade

**Fase 2 — Auditoria**
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados
- [x] Detecção de APIs deprecated incluída (se aplicável)
- [x] Skill pausa e pede confirmação antes da Fase 3

**Fase 3 — Refatoração**
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para visualização ou roteamento
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado
- [x] Entry point claro
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente

#### Projeto 3 — `task-manager-api`

**Fase 1 — Análise**
- [ ] Linguagem detectada corretamente
- [ ] Framework detectado corretamente
- [ ] Domínio da aplicação descrito corretamente
- [ ] Número de arquivos analisados condiz com a realidade

**Fase 2 — Auditoria**
- [ ] Relatório segue o template definido nos arquivos de referência
- [ ] Cada finding tem arquivo e linhas exatos
- [ ] Findings ordenados por severidade (CRITICAL → LOW)
- [ ] Mínimo de 5 findings identificados
- [ ] Detecção de APIs deprecated incluída (se aplicável)
- [ ] Skill pausa e pede confirmação antes da Fase 3

**Fase 3 — Refatoração**
- [ ] Estrutura de diretórios segue padrão MVC
- [ ] Configuração extraída para módulo de config (sem hardcoded)
- [ ] Models criados para abstrair dados
- [ ] Views/Routes separadas para visualização ou roteamento
- [ ] Controllers concentram o fluxo da aplicação
- [ ] Error handling centralizado
- [ ] Entry point claro
- [ ] Aplicação inicia sem erros
- [ ] Endpoints originais respondem corretamente

---

### Logs / Evidências das Aplicações Rodando Após Refatoração

#### 1. `code-smells-project`

```text
2026-12-24 18:27:00,619 [INFO] database: Database initialized successfully
GET /health -> HTTP 200: {"counts": {"pedidos": 0, "produtos": 10, "usuarios": 3}, "database": "connected", "status": "ok", "versao": "1.0.0"}
GET /produtos -> HTTP 200: {"sucesso": true, "total_itens": 10, "primeiro": "Notebook Gamer"}
GET /usuarios/1 -> HTTP 200: {"dados": {"criado_em": "2026-12-24 21:27:01", "email": "admin@loja.com", "id": 1, "nome": "Admin", "tipo": "admin"}, "sucesso": true}
POST /login -> HTTP 200: {"dados": {"email": "admin@loja.com", "id": 1, "nome": "Admin", "tipo": "admin"}, "mensagem": "Login OK", "sucesso": true, "token": "eyJ1c3VhcmlvX2lkIjoxLCJl..."}
GET /relatorios/vendas -> HTTP 200: {"dados": {"desconto_aplicavel": 0.0, "faturamento_bruto": 0.0, "faturamento_liquido": 0.0, "pedidos_aprovados": 0, "pedidos_cancelados": 0, "pedidos_pendentes": 0, "ticket_medio": 0, "total_pedidos": 0}, "sucesso": true}
```

#### 2. `ecommerce-api-legacy`

```text
GET /api/admin/financial-report -> HTTP 200: [{"course":"Clean Architecture","revenue":997,"students":[{"student":"Leonan","paid":997}]},{"course":"Docker","revenue":0,"students":[]}]
{"timestamp":"2026-12-24T21:51:19.099Z","level":"INFO","message":"Processing checkout payment","courseId":2,"maskedCard":"****4444"}
POST /api/checkout -> HTTP 200: {"msg":"Sucesso","enrollment_id":2}
{"timestamp":"2026-12-24T21:51:19.121Z","level":"INFO","message":"Processing checkout payment","courseId":1,"maskedCard":"****4444"}
POST /api/checkout -> HTTP 400: {"error":"Pagamento recusado"}
GET /api/admin/financial-report -> HTTP 200: [{"course":"Clean Architecture","revenue":997,"students":[{"student":"Leonan","paid":997}]},{"course":"Docker","revenue":497,"students":[{"student":"Guilherme","paid":497}]}]
DELETE /api/users/2 -> HTTP 200: {"msg":"Usuário e registros relacionados deletados com sucesso","deleted_user_id":2}
```

#### 3. `task-manager-api`

```text
# Cole aqui os logs de inicialização e respostas dos endpoints (ou adicione screenshots)
```

---

### Observações sobre o Comportamento em Stacks Diferentes

- **Python / Flask monolítico (`code-smells-project`):** A skill identificou todos os 14 anti-patterns do catálogo (incluindo os 5 da análise manual), desmembrou os 2 monolitos (`models.py` e `controllers.py`) em 6 domínios MVC com Blueprints em `views/`, eliminou SQL Injection e queries N+1, removeu vazamento de senhas/`SECRET_KEY` e preservou os 19 endpoints originais sem adicionar dependências externas.
- **Node.js / Express (`ecommerce-api-legacy`):** A skill adaptou-se perfeitamente ao ecossistema Node.js/CommonJS, identificando 13 findings (com linhas exatas e cobrindo os 5 da análise manual), eliminando o callback hell e o N+1 aninhado com Promises/`async/await` e `LEFT JOIN`, substituindo `badCrypto` por `crypto.scryptSync` nativo, mascarando cartão nos logs, ativando `ON DELETE CASCADE` e mantendo 100% de compatibilidade com `api.http` sem adicionar pacotes npm.
- **Python / Flask parcialmente estruturado (`task-manager-api`):** _TODO_

---

## Como Executar

### Pré-requisitos

- **Ferramenta de Agente:** _[Claude Code / Gemini CLI / OpenAI Codex]_ instalada, autenticada e configurada
- **Python:** 3.10+ e `pip` / `venv` (para `code-smells-project` e `task-manager-api`)
- **Node.js:** 18+ e `npm` (para `ecommerce-api-legacy`)

### Executando a Skill em Cada Projeto

#### 1. `code-smells-project`

```bash
cd code-smells-project
# Comando da ferramenta escolhida (ex: claude "/refactor-arch")
```

#### 2. `ecommerce-api-legacy`

```bash
cd ecommerce-api-legacy
# Comando da ferramenta escolhida (ex: claude "/refactor-arch")
```

#### 3. `task-manager-api`

```bash
cd task-manager-api
# Comando da ferramenta escolhida (ex: claude "/refactor-arch")
```

### Como Validar que a Refatoração Funcionou

#### 1. `code-smells-project`

```bash
cd code-smells-project
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app.py
# Em outro terminal, testar os endpoints com curl:
# curl http://localhost:5000/...
```

#### 2. `ecommerce-api-legacy`

```bash
cd ecommerce-api-legacy
npm install
npm start
# Em outro terminal, testar os endpoints com curl ou usando api.http:
# curl http://localhost:3000/...
```

#### 3. `task-manager-api`

```bash
cd task-manager-api
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python seed.py
python app.py
# Em outro terminal, testar os endpoints com curl:
# curl http://localhost:5000/...
```
