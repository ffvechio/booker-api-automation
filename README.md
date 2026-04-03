# 🤖 Automação de Testes Backend — Restful Booker API

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![Pytest](https://img.shields.io/badge/Pytest-7.4+-green?logo=pytest)
![Allure](https://img.shields.io/badge/Allure-Report-orange?logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCI+PHBhdGggZD0iTTEyIDJMMiAyMmgyMEwxMiAyeiIgZmlsbD0id2hpdGUiLz48L3N2Zz4=)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI%2FCD-black?logo=github-actions)
![License](https://img.shields.io/badge/License-MIT-purple)

> Projeto de automação de testes backend de nível profissional desenvolvido com **Python + Pytest + Allure**, cobrindo os endpoints da API pública [Restful Booker](https://restful-booker.herokuapp.com). Idealizado para compor portfólio e demonstrar boas práticas de mercado em QA de APIs.

---

## 📋 Índice

- [Sobre o Projeto](#-sobre-o-projeto)
- [Tecnologias Utilizadas](#-tecnologias-utilizadas)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Fluxo de Execução](#-fluxo-de-execução)
- [Configuração do Ambiente Local](#-configuração-do-ambiente-local)
- [Executando os Testes](#-executando-os-testes)
- [Tags e Marcadores](#-tags-e-marcadores)
- [Relatório Allure](#-relatório-allure)
- [Pipeline CI/CD](#-pipeline-cicd)
- [Cenários de Teste](#-cenários-de-teste)

---

## 🎯 Sobre o Projeto

Este projeto automatiza os testes da API [Restful Booker](https://restful-booker.herokuapp.com), uma API pública de gerenciamento de reservas hoteleiras. O objetivo é demonstrar um framework de automação backend robusto e pronto para uso em projetos reais, com:

- ✅ Testes **positivos** e **negativos** em todos os endpoints
- 🔐 Validação de **autenticação** e **autorização**
- 📄 Validação de **contrato JSON** (schema validation)
- 🔄 Testes **E2E** com ciclo de vida completo da reserva
- 📊 **Relatório Allure** gerado automaticamente
- ♻️ **Retry automático** em falhas transitórias (máx. 3 tentativas)
- 🚀 Execução via **GitHub Actions** em todo push/PR

---

## 🛠 Tecnologias Utilizadas

| Tecnologia | Versão | Finalidade |
|---|---|---|
| Python | 3.11+ | Linguagem principal |
| Pytest | 7.4+ | Framework de testes |
| Requests | 2.31+ | Cliente HTTP |
| Allure-Pytest | 2.13+ | Relatórios visuais |
| JSONSchema | 4.21+ | Validação de contrato |
| pytest-rerunfailures | 13.0+ | Retry automático |
| python-dotenv | 1.0+ | Variáveis de ambiente |
| GitHub Actions | — | Pipeline CI/CD |

---

## 🗂 Estrutura do Projeto

```
restful-booker-automation/
│
├── 📁 .github/
│   └── 📁 workflows/
│       └── pipeline-testes.yml       # Pipeline GitHub Actions
│
├── 📁 config/
│   └── configuracoes.py              # Configurações centrais (URL, credenciais, headers)
│
├── 📁 utils/
│   ├── cliente_http.py               # Abstração das chamadas HTTP (GET/POST/PUT/PATCH/DELETE)
│   └── auxiliares.py                 # Funções de validação reutilizáveis
│
├── 📁 schemas/
│   └── schema_reserva.py             # Schemas JSON para validação de contrato
│
├── 📁 tests/
│   ├── conftest.py                   # Fixtures globais (token, clientes, setup/teardown)
│   │
│   ├── 📁 auth/
│   │   └── test_autenticacao.py      # Testes do endpoint POST /auth
│   │
│   ├── 📁 booking/
│   │   ├── test_consulta_reservas.py  # Testes GET /booking e GET /booking/{id}
│   │   ├── test_criacao_reservas.py   # Testes POST /booking
│   │   ├── test_atualizacao_reservas.py # Testes PUT e PATCH /booking/{id}
│   │   └── test_exclusao_reservas.py  # Testes DELETE /booking/{id}
│   │
│   └── 📁 e2e/
│       └── test_fluxo_completo_reserva.py # Testes E2E de ciclo de vida completo
│
├── 📁 reports/                       # Gerado automaticamente pelo Allure
│
├── .env.example                      # Exemplo de variáveis de ambiente
├── .gitignore
├── pytest.ini                        # Configuração do Pytest (marcadores, retry, allure)
├── requirements.txt                  # Dependências do projeto
└── README.md
```

### 🧩 Responsabilidade de cada camada

| Camada | Responsabilidade |
|---|---|
| `config/` | Centraliza todas as configurações: URL base, credenciais, payloads padrão e endpoints |
| `utils/` | Fornece o cliente HTTP reutilizável e funções de validação compartilhadas entre os testes |
| `schemas/` | Define os contratos JSON esperados para cada endpoint — coração da validação de contrato |
| `tests/` | Contém os casos de teste organizados por endpoint e responsabilidade |
| `conftest.py` | Gerencia fixtures globais como token de auth, clientes HTTP e ciclo de vida dos dados |

---

## 🔄 Fluxo de Execução

```
╔══════════════════════════════════════════════════════════════════╗
║                    PIPELINE DE TESTES                            ║
╚══════════════════════════════════════════════════════════════════╝

  Push / PR
      │
      ▼
┌─────────────────┐
│  GitHub Actions │  Instala Python, dependências e configura .env
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Smoke Tests   │  Verifica se a API está viva (ping + auth + GET)
└────────┬────────┘
         │ ✅ OK
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    SUITE COMPLETA DE TESTES                      │
│                                                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐   │
│  │   AUTH   │  │   GET    │  │   POST   │  │  PUT / PATCH │   │
│  │ /auth    │  │/booking  │  │/booking  │  │ /booking/{id}│   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────────┘   │
│                                                                  │
│  ┌──────────┐  ┌─────────────────────────────────────────────┐ │
│  │  DELETE  │  │           E2E FLUXO COMPLETO                │ │
│  │/booking/ │  │  auth → criar → ler → put → patch → delete │ │
│  └──────────┘  └─────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
         │
         │  Em caso de falha → Retry automático (máx. 3x)
         │
         ▼
┌─────────────────┐
│  Allure Report  │  Gerado em reports/allure-results/
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  GitHub Pages   │  Relatório publicado automaticamente (branch main)
└─────────────────┘
```

---

## 💻 Configuração do Ambiente Local

### Pré-requisitos

- 🐍 **Python 3.11+** instalado ([download](https://www.python.org/downloads/))
- 📦 **pip** atualizado
- 🖥 Terminal / linha de comando

### Passo a Passo

**1️⃣ Clone o repositório**
```bash
git clone https://github.com/seu-usuario/restful-booker-automation.git
cd restful-booker-automation
```

**2️⃣ Crie e ative o ambiente virtual**

```bash
# Linux / macOS
python -m venv venv
source venv/bin/activate

# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Windows (CMD)
python -m venv venv
venv\Scripts\activate.bat
```

**3️⃣ Instale as dependências**
```bash
pip install -r requirements.txt
```

**4️⃣ Configure as variáveis de ambiente**
```bash
cp .env.example .env
```

> 📝 O arquivo `.env` já vem com os valores corretos para a API pública. Não é necessário alterar nada para execução local.

**5️⃣ Instale o Allure CLI** (para visualizar o relatório)

```bash
# macOS (Homebrew)
brew install allure

# Linux (Scoop / snap)
sudo apt-get install allure
# ou via npm:
npm install -g allure-commandline

# Windows (Scoop)
scoop install allure
```

---

## ▶️ Executando os Testes

### Executar todos os testes
```bash
pytest
```

### Executar com relatório Allure + retry automático
```bash
pytest --alluredir=reports/allure-results --reruns=3 --reruns-delay=2 -v
```

### Executar testes por marcador (tag)
```bash
# Apenas smoke tests
pytest -m smoke

# Apenas testes E2E
pytest -m e2e

# Apenas autenticação
pytest -m auth

# Apenas testes de GET
pytest -m booking_get

# Apenas testes POST
pytest -m booking_post

# Apenas testes PUT
pytest -m booking_put

# Apenas testes PATCH
pytest -m booking_patch

# Apenas testes DELETE
pytest -m booking_delete

# Apenas cenários negativos
pytest -m negativo

# Apenas cenários positivos
pytest -m positivo

# Apenas validações de contrato
pytest -m contrato

# Combinando marcadores
pytest -m "e2e and positivo"
pytest -m "negativo and not auth"
```

---

## 🏷 Tags e Marcadores

| Marcador | Descrição |
|---|---|
| `@pytest.mark.smoke` | Testes rápidos de sanidade — verificam se a API está disponível |
| `@pytest.mark.e2e` | Fluxo completo de ponta a ponta |
| `@pytest.mark.auth` | Testes do endpoint de autenticação (`/auth`) |
| `@pytest.mark.booking_get` | Testes de consulta (`GET /booking`) |
| `@pytest.mark.booking_post` | Testes de criação (`POST /booking`) |
| `@pytest.mark.booking_put` | Testes de atualização completa (`PUT /booking/{id}`) |
| `@pytest.mark.booking_patch` | Testes de atualização parcial (`PATCH /booking/{id}`) |
| `@pytest.mark.booking_delete` | Testes de exclusão (`DELETE /booking/{id}`) |
| `@pytest.mark.positivo` | Cenários de sucesso |
| `@pytest.mark.negativo` | Cenários de falha esperada |
| `@pytest.mark.contrato` | Validações de schema JSON |

---

## 📊 Relatório Allure

### Gerar e visualizar o relatório localmente

```bash
# 1. Executar os testes gerando os resultados
pytest --alluredir=reports/allure-results

# 2. Abrir o relatório no navegador
allure serve reports/allure-results
```

### O relatório inclui

- 📈 Visão geral com percentual de aprovação/falha
- 🧪 Detalhes de cada teste (steps, anexos, tempo de execução)
- 📎 Body completo das requisições e respostas HTTP
- 🔁 Histórico de execuções anteriores (quando publicado no GitHub Pages)
- 🏷 Filtros por marcador, severidade e status

---

## 🚀 Pipeline CI/CD

O projeto possui pipeline completo via **GitHub Actions** que executa automaticamente em:
- Todo `push` nas branches `main` e `develop`
- Todo `Pull Request` aberto para `main` ou `develop`
- Execução manual com opção de filtrar por marcador

### Execução manual com marcador específico

No GitHub → **Actions** → **Pipeline de Testes** → **Run workflow** → informe o marcador (ex: `smoke`, `e2e`, `auth`)

### Configuração de Secrets (opcional para ambientes customizados)

No repositório: **Settings → Secrets and Variables → Actions**

| Secret | Descrição | Padrão |
|---|---|---|
| `USUARIO_ADMIN` | Usuário da API | `admin` |
| `SENHA_ADMIN` | Senha da API | `password123` |

| Variable | Descrição | Padrão |
|---|---|---|
| `URL_BASE` | URL da API | `https://restful-booker.herokuapp.com` |

---

## 🧪 Cenários de Teste

### 🔐 Autenticação (`/auth`)

| Cenário | Tipo | Status Esperado |
|---|---|---|
| Login com credenciais válidas | ✅ Positivo | 200 + token |
| Login com senha incorreta | ❌ Negativo | 200 + `reason: Bad credentials` |
| Login com usuário inexistente | ❌ Negativo | 200 + `reason: Bad credentials` |
| Login com payload vazio | ❌ Negativo | Sem token na resposta |

### 📋 Consulta de Reservas (`GET /booking`)

| Cenário | Tipo | Status Esperado |
|---|---|---|
| Listar todas as reservas | ✅ Positivo | 200 + lista não vazia |
| Filtrar por firstname | ✅ Positivo | 200 + lista filtrada |
| Filtrar por lastname | ✅ Positivo | 200 + lista filtrada |
| Filtrar por checkin | ✅ Positivo | 200 + lista filtrada |
| Consultar detalhe de reserva existente | ✅ Positivo | 200 + schema completo |
| Consultar reserva com ID inexistente | ❌ Negativo | 404 |
| Consultar reserva com ID inválido | ❌ Negativo | 4xx |

### ➕ Criação de Reservas (`POST /booking`)

| Cenário | Tipo | Status Esperado |
|---|---|---|
| Criar com dados válidos | ✅ Positivo | 200 + bookingid gerado |
| Criar com campo additionalneeds | ✅ Positivo | 200 + campo retornado |
| Criar sem firstname | ❌ Negativo | 4xx / 500 |
| Criar sem bookingdates | ❌ Negativo | 4xx / 500 |
| Criar com totalprice negativo | ❌ Negativo | Documentado |
| Criar com datas invertidas | ❌ Negativo | Documentado |

### ✏️ Atualização Completa (`PUT /booking/{id}`)

| Cenário | Tipo | Status Esperado |
|---|---|---|
| Atualizar todos os campos | ✅ Positivo | 200 + dados atualizados |
| Atualizar sem autenticação | ❌ Negativo | 403 |
| Atualizar ID inexistente | ❌ Negativo | 4xx |

### ✏️ Atualização Parcial (`PATCH /booking/{id}`)

| Cenário | Tipo | Status Esperado |
|---|---|---|
| Atualizar apenas nome | ✅ Positivo | 200 + nome atualizado |
| Atualizar apenas preço | ✅ Positivo | 200 + preço atualizado |
| Atualizar sem autenticação | ❌ Negativo | 403 |

### 🗑 Exclusão de Reservas (`DELETE /booking/{id}`)

| Cenário | Tipo | Status Esperado |
|---|---|---|
| Excluir reserva existente | ✅ Positivo | 201 + confirmação via GET 404 |
| Excluir sem autenticação | ❌ Negativo | 403 |
| Excluir ID inexistente | ❌ Negativo | 4xx |
| Excluir com token inválido | ❌ Negativo | 403 |

### 🔄 Fluxo Completo E2E

| Cenário | Tipo | Cobertura |
|---|---|---|
| CRUD completo de uma reserva | ✅ Positivo | auth → POST → GET → PUT → PATCH → DELETE → GET 404 |
| Saúde da API (ping) | ✅ Smoke | GET /ping → 201 |
| Bloqueio sem autenticação | ❌ Negativo | PUT + PATCH + DELETE → todos retornam 403 |

---

## 🤝 Contribuindo

1. Faça um fork do projeto
2. Crie sua branch (`git checkout -b feature/nova-funcionalidade`)
3. Commit suas mudanças (`git commit -m 'feat: adiciona teste de X'`)
4. Push para a branch (`git push origin feature/nova-funcionalidade`)
5. Abra um Pull Request

---

## 📄 Licença

Distribuído sob a licença MIT. Veja `LICENSE` para mais informações.

---

<p align="center">
  Feito com 💜 para portfólio de automação de testes backend
</p>
