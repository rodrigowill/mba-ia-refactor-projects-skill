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
| `code-smells-project` | Python / Flask | 0 | 0 | 0 | 0 | **0** | `reports/audit-project-1.md` |
| `ecommerce-api-legacy` | Node.js / Express | 0 | 0 | 0 | 0 | **0** | `reports/audit-project-2.md` |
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
└── _TODO_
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
└── _TODO_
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

#### Projeto 2 — `ecommerce-api-legacy`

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
# Cole aqui os logs de inicialização e respostas dos endpoints (ou adicione screenshots)
```

#### 2. `ecommerce-api-legacy`

```text
# Cole aqui os logs de inicialização e respostas dos endpoints (ou adicione screenshots)
```

#### 3. `task-manager-api`

```text
# Cole aqui os logs de inicialização e respostas dos endpoints (ou adicione screenshots)
```

---

### Observações sobre o Comportamento em Stacks Diferentes

- **Python / Flask monolítico (`code-smells-project`):** _TODO_
- **Node.js / Express (`ecommerce-api-legacy`):** _TODO_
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
