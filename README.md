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
| 1 | `CRITICAL` | Credenciais hardcoded | `src/utils.js:2-5` | Credenciais estão hardcoded no código. Por exemplo: dbPass: "senha_super_secreta_prod_123". |
| 2 | `MEDIUM` | Queries N+1 aninhadas | `src/AppManager.js:83-128` | Várias queries aninhadas N+1 em `GET /api/admin/financial-report` geram sobrecarga desnecessária de I/O no banco causando gargalo de performance. |
| 3 | `MEDIUM` | Validação ausente | `src/AppManager.js:131` | Na rota DELETE /api/users/:id o parametro id não é validado. |
| 4 | `LOW` | Magic Number | `src/utils.js:19-22` | A função badCrypto usa números mágicos sem constantes nomeadas: 10000 (iterações), 2 (trecho do Base64) e 10 (tamanho final do retorno). |
| 5 | `LOW` | Nomenclatura de variáveis ruins | `src/AppManager.js:29-33` | O payload e as variáveis locais usam abreviações que reduzem a clareza do código. Por exemplo: u (req.body.usr), e (req.body.eml), p (req.body.pwd), cid (req.body.c_id) e cc (req.body.card). |

### 3. `task-manager-api` (Python / Flask — API de Task Manager)

| # | Severidade | Problema / Anti-pattern | Arquivo / Linhas | Justificativa de Relevância |
|---|---|---|---|---|
| 1 | `CRITICAL` | Credenciais hardcoded | `app.py:13` | Exposição de SECRET_KEY = 'super-secret-key-123' hardcoded no código. |
| 2 | `MEDIUM` | Queries N+1 aninhadas | `routes/task_routes.py:12-63` | Em GET /tasks, o código busca todas as tarefas com Task.query.all() e, dentro do loop, dispara queries individuais para User.query.get(t.user_id) e Category.query.get(t.category_id). |
| 3 | `MEDIUM` | Duplicação de código | `vários` | A lógica que verifica se o status é diferente de 'done' e 'cancelled' está repetida manualmente em task_routes.py, user_routes.py e report_routes.py, mesmo já existindo o método Task.is_overdue() em task.py. |
| 4 | `LOW` | Magic Number | `routes/task_routes.py:96,99` | Limites numéricos literais usados diretamente nas rotas. Por exemplo: 3, 200. |
| 5 | `LOW` | Nomenclatura de variáveis ruins | `models/category.py:14` | Variável d sendo usada reduzindo a clareza do código. |

---

## Construção da Skill

### Decisões de Design (`SKILL.md` e Arquivos de Referência)

A skill `refactor-arch` foi estruturada em `.agents/skills/refactor-arch/` seguindo o princípio de **carregamento progressivo de contexto** (*progressive disclosure*): o `SKILL.md` orquestra as 3 fases sequenciais (Análise, Auditoria com *gate* obrigatório de confirmação humana e Refatoração com autoauditoria e validação), enquanto o conhecimento de domínio fica distribuído em 5 arquivos de referência em Markdown carregados apenas na fase correspondente:

```text
.agents/skills/refactor-arch/
├── SKILL.md
└── references/
    ├── project-analysis.md       # Fase 1 — Heurísticas de análise e classificação de maturidade
    ├── antipatterns-catalog.md   # Fase 2 — Catálogo com 14 anti-patterns (AP-01 a AP-14)
    ├── audit-report-template.md  # Fase 2 — Template padronizado do relatório de auditoria
    ├── mvc-guidelines.md         # Fase 3 — Responsabilidades de camadas e layouts MVC alvo
    └── refactoring-playbook.md   # Fase 3 — Padrões antes/depois e protocolo de validação
```

- **`SKILL.md`:** Define as regras globais (agnosticismo, evidência baseada em arquivo/linha exatos, *gate* humano obrigatório em texto plano antes de alterar arquivos, retrocompatibilidade de endpoints e zero dependências desnecessárias) e o passo a passo das Fases 1, 2 e 3.
- **Análise de projeto (`project-analysis.md`):** Heurísticas para ignorar artefatos gerados, detectar linguagem/framework/versões via manifestos, identificar drivers SQL/ORMs, mapear endpoints e classificar a maturidade arquitetural (*Monolithic / Flat*, *Partially Layered* ou *Layered with Violations*).
- **Catálogo de anti-patterns (`antipatterns-catalog.md`):** 14 anti-patterns (`AP-01` a `AP-14`) com sinais objetivos de detecção, impacto e escala de severidade (`CRITICAL` → `LOW`), incluindo seção dedicada a APIs deprecated em Python/Flask/SQLAlchemy e Node.js/Express.
- **Template de relatório (`audit-report-template.md`):** Estrutura fixa do relatório de auditoria com ordenação obrigatória por severidade, contagem no sumário, uso dos IDs `AP-XX` e pausa explícita `[y/n]` antes da Fase 3.
- **Guidelines de arquitetura (`mvc-guidelines.md`):** Matriz de responsabilidades (*deve fazer* / *não deve fazer*) para `config/`, `database`, `models/`, `controllers/`, `views/` (ou `routes/`), `middlewares/` e entry point, com layouts de referência por stack e regras de adaptação para projetos já parcialmente organizados.
- **Playbook de refatoração (`refactoring-playbook.md`):** Padrões concretos de transformação antes/depois cobrindo os anti-patterns do catálogo (em Python e Node.js) + protocolo obrigatório de autoauditoria e smoke tests na Fase 3.

### Catálogo de Anti-patterns Incluídos

| ID | Anti-pattern | Severidade | Motivo da Inclusão |
|---|---|---|---|
| `AP-01` | SQL Injection & Arbitrary Query Execution | `CRITICAL` | Prevenir concatenação de input em SQL e endpoints administrativos sem autenticação/com execução arbitrária. |
| `AP-02` | Hardcoded Credentials & Sensitive Data Exposure | `CRITICAL` | Eliminar segredos em código-fonte (`SECRET_KEY`, senhas DB/SMTP) e vazamentos de `senha`/cartão em logs e JSON. |
| `AP-03` | God Class / God Module | `CRITICAL` | Quebrar monolitos que concentram múltiplos domínios, banco, regras de negócio e roteamento no mesmo arquivo. |
| `AP-04` | Insecure Cryptography & Broken Authentication | `CRITICAL` | Substituir hashes fracos/customizados (`MD5`, `badCrypto`) e tokens falsos por soluções seguras nativas/bundled. |
| `AP-05` | Fat Routes / Fat Controllers & Layer Violation | `HIGH` | Remover SQL direto e regras pesadas de rotas/entry-points (inclusive `/health` e `/admin/*`) e separar domínios misturados. |
| `AP-06` | Mutable Global State & Tight Coupling | `HIGH` | Eliminar caches globais sem limite, conexões SQLite globais compartilhadas entre threads e acoplamento no boot. |
| `AP-07` | Callback Hell, Swallowed Exceptions & Missing Error Middleware | `HIGH` | Trocar callbacks aninhados por `async/await`, eliminar `except:` bare e centralizar tratamento de erros sem vazar `str(e)`. |
| `AP-08` | Deprecated APIs & Unsafe Runtime Configuration | `HIGH` | Detectar APIs obsoletas (`datetime.utcnow()`, `Model.query.get()`, `new Buffer()`, etc.) e `debug=True` hardcoded. |
| `AP-09` | N+1 Queries & Missing Referential Integrity | `MEDIUM` | Eliminar queries em loops com `JOIN`/eager loading e garantir `PRAGMA foreign_keys = ON` + `FOREIGN KEY`/`ON DELETE`. |
| `AP-10` | Code Duplication & Dead Code | `MEDIUM` | Extrair validações duplicadas, reaproveitar métodos de model existentes (ex.: `is_overdue()`) e remover módulos mortos. |
| `AP-11` | Missing Input Validation, Raw Console Logging & Inconsistent Responses | `MEDIUM` | Padronizar validação de payloads/params, substituir `print()`/`console.log()` por logger estruturado e uniformizar JSON. |
| `AP-12` | Magic Numbers & Hardcoded Literals | `LOW` | Centralizar faixas, limites, taxas, status e configurações em constantes `UPPER_SNAKE_CASE`. |
| `AP-13` | Poor Naming & Shadowing Built-ins | `LOW` | Renomear variáveis crípticas/numeradas (`cursor2`, `u`, `cid`, `d`) e evitar sombreamento de built-ins (`id`). |
| `AP-14` | Non-Idiomatic Code Patterns | `LOW` | Adotar construções idiomáticas de Python 3 (f-strings, `isinstance`, `+=`) e JS moderno (`const`, `async/await`). |

### Garantia de Agnosticismo de Tecnologia

- **Heurísticas baseadas em manifestos e padrões estruturais:** a Fase 1 inspeciona manifestos (`requirements.txt`, `package.json`, `pom.xml`, `go.mod`, etc.) e classifica a maturidade do projeto em vez de assumir uma linguagem ou estrutura fixa.
- **Catálogo orientado a conceitos arquiteturais e sinais multi-stack:** cada `AP-XX` descreve o anti-pattern de forma independente de tecnologia e lista sinais concretos equivalentes em diferentes ecossistemas (ex.: `cursor.execute` / `Model.query.get` em Python e `db.all` / callbacks aninhados em Node.js).
- **Adaptação à maturidade na Fase 3:** em projetos monolíticos cria toda a árvore MVC do zero; em projetos parcialmente organizados preserva convenções saudáveis já existentes (como `routes/` com Blueprints e Flask-SQLAlchemy no Projeto 3) e introduz apenas as camadas ausentes (`controllers/`, `config/`, `middlewares/`).
- **Zero dependências externas desnecessárias:** prioriza bibliotecas padrão ou já presentes no projeto (`werkzeug.security`, `itsdangerous`, `logging` no Flask; `crypto.scryptSync`, `randomBytes` no Node.js).

### Desafios Encontrados e Soluções

- **Desafio 1 — Garantir varredura completa de achados `MEDIUM` e `LOW`:** inicialmente agentes tendiam a focar apenas em achados `CRITICAL`/`HIGH` e resumir ou omitir problemas como N+1, magic numbers e nomes ruins.
  - **Solução:** tornou-se obrigatório no `SKILL.md` e no `audit-report-template.md` auditar explicitamente de `AP-01` a `AP-14` com os IDs exatos e verificação dedicada de loops, duplicação, constantes e nomenclatura.
- **Desafio 2 — Pausa humana real antes da Fase 3 e validação baseada em evidências:** evitar que o agente modificasse arquivos antes da aprovação ou afirmasse que um problema foi resolvido sem checar o código final.
  - **Solução:** adicionou-se a regra de *Mandatory Human Gate* (imprimindo o relatório completo em Markdown antes de pedir `[y/n]`) e o *Phase 3 Self-Audit & Validation Protocol* exigindo busca ativa nos arquivos refatorados + smoke tests antes do resumo final.
- **Desafio 3 — Caminho do relatório ao executar a skill dentro do subdiretório do projeto:** na execução do Projeto 2 (`ecommerce-api-legacy`), o relatório foi salvo inicialmente em `ecommerce-api-legacy/reports/audit-project-2.md` em vez da pasta raiz `reports/`.
  - **Solução:** moveu-se o relatório para `reports/audit-project-2.md` e verificou-se o caminho raiz na execução do Projeto 3 (`reports/audit-project-3.md`).

---

## Resultados

### Resumo dos Relatórios de Auditoria

| Projeto | Stack | `CRITICAL` | `HIGH` | `MEDIUM` | `LOW` | Total de Findings | Relatório Completo |
|---|---|---:|---:|---:|---:|---:|---|
| `code-smells-project` | Python / Flask | 4 | 4 | 3 | 3 | **14** | `reports/audit-project-1.md` |
| `ecommerce-api-legacy` | Node.js / Express | 3 | 4 | 3 | 3 | **13** | `reports/audit-project-2.md` |
| `task-manager-api` | Python / Flask | 2 | 4 | 3 | 3 | **12** | `reports/audit-project-3.md` |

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
├── app.py                        # Application Factory (create_app) enxuto
├── database.py                   # SQLAlchemy + listener PRAGMA foreign_keys = ON + UTCDateTime
├── seed.py                       # Seed compatível com create_app(), senhas com hash seguro e UTC aware
├── .env.example                  # Exemplo de variáveis de ambiente
├── requirements.txt
├── config/
│   ├── __init__.py
│   ├── settings.py               # Configurações via env vars (SECRET_KEY, DATABASE_URL, DEBUG, HOST, PORT)
│   └── constants.py              # Limites, status, papéis, prioridades e formatos centralizados
├── models/
│   ├── __init__.py
│   ├── user.py                   # werkzeug.security (PBKDF2/scrypt), sem vazamento de password, queries SQLAlchemy 2.0
│   ├── task.py                   # joinedload, ondelete CASCADE/SET NULL, agregações SQL e is_overdue() reutilizado
│   └── category.py               # Contagem de tasks via outerjoin/group_by
├── controllers/
│   ├── __init__.py
│   ├── user_controller.py
│   ├── task_controller.py
│   ├── category_controller.py    # Extraído de report_routes.py
│   ├── report_controller.py
│   └── health_controller.py      # Extraído de app.py
├── routes/
│   ├── __init__.py               # Registro centralizado dos 5 Blueprints
│   ├── user_routes.py
│   ├── task_routes.py
│   ├── category_routes.py        # Novo Blueprint dedicado para /categories
│   ├── report_routes.py
│   └── health_routes.py          # Novo Blueprint dedicado para / e /health
├── middlewares/
│   ├── __init__.py
│   └── error_handler.py          # AppError, HTTPException, IntegrityError, SQLAlchemyError e rollback automático
└── utils/
    ├── __init__.py
    ├── auth.py                   # Tokens assinados com itsdangerous.URLSafeTimedSerializer
    ├── validators.py             # Validação centralizada de JSON, tipos, cores hex e query params
    └── helpers.py                # utc_now() (timezone.utc), normalize_utc(), format_timestamp() e calculate_percentage()
```
*(O módulo morto `services/notification_service.py` com credenciais SMTP hardcoded foi removido.)*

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
Seed concluído com sucesso!
  3 usuários
  4 categorias
  10 tasks
GET /health -> HTTP 200: {"status": "ok", "timestamp": "2026-12-24T22:18:44.072331+00:00"}
2026-12-24 19:18:44,582 [INFO] controllers.user_controller: User authenticated: id=1
POST /login -> HTTP 200: {"message": "Login realizado com sucesso", "token": "eyJ1c2VyX2lkIjoxLCJlbWFp...", "user": {"active": true, "created_at": "2026-12-24T22:18:44.062823+00:00", "email": "joao@email.com", "id": 1, "name": "João Silva", "role": "admin"}}
GET /tasks -> HTTP 200: {"total_tasks": 10, "primeira": "Implementar autenticação JWT", "overdue": true}
GET /tasks/stats -> HTTP 200: {"cancelled": 1, "completion_rate": 9.09, "done": 1, "in_progress": 3, "overdue": 2, "pending": 6, "total": 11}
GET /reports/summary -> HTTP 200: {"overview": {"total_categories": 4, "total_tasks": 10, "total_users": 3}, "overdue_count": 2}
```

---

### Observações sobre o Comportamento em Stacks Diferentes

- **Python / Flask monolítico (`code-smells-project`):** A skill identificou todos os 14 anti-patterns do catálogo (incluindo os 5 da análise manual), desmembrou os 2 monolitos (`models.py` e `controllers.py`) em 6 domínios MVC com Blueprints em `views/`, eliminou SQL Injection e queries N+1, removeu vazamento de senhas/`SECRET_KEY` e preservou os 19 endpoints originais sem adicionar dependências externas.
- **Node.js / Express (`ecommerce-api-legacy`):** A skill adaptou-se perfeitamente ao ecossistema Node.js/CommonJS, identificando 13 findings (com linhas exatas e cobrindo os 5 da análise manual), eliminando o callback hell e o N+1 aninhado com Promises/`async/await` e `LEFT JOIN`, substituindo `badCrypto` por `crypto.scryptSync` nativo, mascarando cartão nos logs, ativando `ON DELETE CASCADE` e mantendo 100% de compatibilidade com `api.http` sem adicionar pacotes npm.
- **Python / Flask parcialmente estruturado (`task-manager-api`):** A skill reconheceu a arquitetura *Partially Layered* (15 arquivos, 22 endpoints), preservou Flask-SQLAlchemy em `models/` e Blueprints em `routes/`, introduziu `config/`, `controllers/` e `middlewares/`, separou `category_routes.py` e `health_routes.py`, removeu o código morto (`services/notification_service.py`), eliminou 21 usos de `datetime.utcnow()` e 16 de `Model.query.get()` (APIs deprecated), trocou MD5/`fake-jwt-token` por `werkzeug.security` + `itsdangerous` e eliminou todos os N+1 com `joinedload`/`outerjoin`/`case`.

---

## Como Executar

### Pré-requisitos

- **Ferramenta de Agente:** Antigravity CLI (skills em `.agents/skills/refactor-arch/`) instalado, autenticado e configurado
- **Python:** 3.10+ e `pip` / `venv` (para `code-smells-project` e `task-manager-api`)
- **Node.js:** 18+ e `npm` (para `ecommerce-api-legacy`)

### Executando a Skill em Cada Projeto

#### 1. `code-smells-project`

```bash
cd code-smells-project
agy -i "/refactor-arch"
```

#### 2. `ecommerce-api-legacy`

```bash
cd ecommerce-api-legacy
agy -i "/refactor-arch"
```

#### 3. `task-manager-api`

```bash
cd task-manager-api
agy -i "/refactor-arch"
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
