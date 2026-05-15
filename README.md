# VidaPlus — Plataforma de Gerenciamento de Saúde Pessoal

Projeto da **Sprint 1 — Entrega 15/05**.

## Escopo do projeto

O **VidaPlus** é uma plataforma web para gerenciamento de saúde pessoal. O usuário poderá cadastrar consultas, medicamentos, exames e métricas de saúde, acompanhar alertas e gerar análises de bem-estar com apoio de uma API externa de IA.

### Funcionalidades previstas

- Cadastro, login local e login social com Google.
- Perfil de saúde do usuário.
- Registro de consultas médicas.
- Controle de medicamentos e doses.
- Registro de métricas como pressão, peso, glicemia, frequência cardíaca, saturação e temperatura.
- Gerenciamento de exames.
- Dashboard com visão geral da saúde.
- Alertas de consultas, medicamentos e métricas fora da faixa.
- Relatórios de histórico de saúde.
- Análise de saúde com IA via OpenAI.

## Stack tecnológica e justificativa

| Camada | Tecnologia | Justificativa |
|---|---|---|
| Back-end | Python 3.12 + FastAPI | Desenvolvimento rápido, tipagem, documentação automática em `/docs` e bom suporte para APIs REST. |
| Banco de Dados | PostgreSQL 16 | Banco relacional robusto para dados estruturados de usuários, consultas, exames e métricas. |
| ORM/Migrações | SQLAlchemy 2.0 + Alembic | Mapeamento objeto-relacional maduro e migrações versionadas. |
| Front-end | React + Vite | Criação rápida de SPA e protótipo navegável. |
| Autenticação | JWT + OAuth2 Google | Login sem estado e possibilidade de autenticação social. |
| API externa | OpenAI | Geração de análises resumidas, pontos de atenção e recomendações gerais de bem-estar. |
| Testes | Pytest | Testes unitários para regras de validação. |
| DevOps | Docker + Docker Compose | Ambiente reproduzível para API, banco e front-end. |

## API externa escolhida

A integração externa definida é a **OpenAI API**. Ela será usada no módulo de análise inteligente para transformar os dados registrados pelo usuário em um resumo textual com tendências, pontos de atenção e recomendações gerais de hábitos saudáveis.

> Observação: as respostas da IA serão apresentadas como apoio informativo e não substituem diagnóstico ou orientação médica profissional.

Endpoint identificado no esqueleto funcional:

```http
POST /api/v1/ai/analysis
```

## Estrutura do repositório

```text
vidaplus/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/      # Rotas FastAPI por módulo
│   │   ├── core/                  # Configurações
│   │   ├── models/                # Modelos SQLAlchemy documentais
│   │   └── main.py                # Entrada da API
│   ├── tests/unit/                # Testes unitários
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/                       # Protótipo React/Vite
│   ├── vidaplus-prototipo.html    # Protótipo navegável completo em HTML
│   ├── Dockerfile
│   └── package.json
├── docs/
│   ├── casos-de-uso.md            # 15 casos de uso documentados
│   ├── casos-de-teste.md
│   ├── modelagem-banco.md
│   └── sprint1-checklist.md
├── docker-compose.yml
├── .env.example
└── README.md
```

## Instalação e execução

### Pré-requisitos

- Docker 24+
- Docker Compose 2.20+
- Chave da OpenAI, caso queira testar a integração real futuramente

### 1. Configure o ambiente

```bash
cp .env.example .env
```

Edite o `.env` e preencha as credenciais necessárias.

### 2. Suba o projeto

```bash
docker compose up --build
```

Serviços previstos:

- API FastAPI: `http://localhost:8000`
- Swagger/OpenAPI: `http://localhost:8000/docs`
- Front-end Vite: `http://localhost:5173`
- PostgreSQL: `localhost:5432`

### 3. Teste a API

```bash
curl http://localhost:8000/health
```

### 4. Rodar testes unitários

```bash
cd backend
pytest tests/unit -v
```

## Documentação da Sprint 1

- [Casos de uso](docs/casos-de-uso.md)
- [Casos de teste](docs/casos-de-teste.md)
- [Modelagem do banco](docs/modelagem-banco.md)
- [Checklist da Sprint 1](docs/sprint1-checklist.md)

## Status da entrega

A entrega contém escopo, stack justificada, 15 casos de uso, modelagem de banco, README com instalação, esqueleto funcional de back-end, protótipo de front-end e identificação da API externa.
