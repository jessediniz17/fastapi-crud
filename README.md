# FastAPI CRUD — User Management API

API REST para gerenciamento de usuários, desenvolvida com **FastAPI**, **PostgreSQL**, **SQLAlchemy**, **Pydantic**, **Alembic** e **Docker**.

O projeto foi desenvolvido com foco em boas práticas de desenvolvimento de APIs, validação de dados, persistência relacional, migrations, testes automatizados e containerização.

---

## 🚀 Tecnologias

* **Python 3.12**
* **FastAPI**
* **Uvicorn**
* **PostgreSQL 16**
* **SQLAlchemy 2**
* **Pydantic 2**
* **Alembic**
* **Psycopg 3**
* **Pytest**
* **Docker**
* **Docker Compose**

---

## 🏗️ Arquitetura

```text
                    ┌─────────────────────┐
                    │      Cliente        │
                    │ Swagger / HTTP      │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │      FastAPI        │
                    │                     │
                    │  Routes / Schemas   │
                    │  CRUD / Validation  │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │     SQLAlchemy      │
                    │        ORM          │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │     PostgreSQL      │
                    │                     │
                    │       users         │
                    └─────────────────────┘
```

A aplicação e o banco de dados são executados em containers separados através do Docker Compose.

---

## 📁 Estrutura do projeto

```text
fastapi-crud/
│
├── app/
│   ├── crud/
│   │   └── user.py
│   │
│   ├── database/
│   │   ├── connection.py
│   │   └── session.py
│   │
│   ├── models/
│   │   └── user.py
│   │
│   ├── routers/
│   │   └── users.py
│   │
│   ├── schemas/
│   │   └── user.py
│   │
│   └── main.py
│
├── alembic/
│   ├── versions/
│   │   └── e81d74b9efea_create_users_table.py
│   └── env.py
│
├── tests/
│   ├── conftest.py
│   └── test_users.py
│
├── .dockerignore
├── .env
├── .env.test
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## ⚙️ Funcionalidades

### Gerenciamento de usuários

A API permite:

* Criar usuários
* Buscar usuário por ID
* Listar usuários
* Atualizar usuários
* Excluir usuários
* Paginar resultados
* Validar nome
* Validar e-mail
* Impedir e-mails duplicados
* Retornar erros HTTP apropriados

---

## 📡 Endpoints

| Método   | Endpoint      | Descrição         |
| -------- | ------------- | ----------------- |
| `POST`   | `/users/`     | Criar usuário     |
| `GET`    | `/users/`     | Listar usuários   |
| `GET`    | `/users/{id}` | Buscar usuário    |
| `PUT`    | `/users/{id}` | Atualizar usuário |
| `DELETE` | `/users/{id}` | Excluir usuário   |

---

## 📝 Criar usuário

### Request

```http
POST /users/
```

```json
{
  "name": "João Silva",
  "email": "joao@example.com"
}
```

### Response

```json
{
  "id": 1,
  "name": "João Silva",
  "email": "joao@example.com"
}
```

Status:

```text
201 Created
```

---

## 📄 Paginação

A listagem de usuários suporta paginação através dos parâmetros:

```text
?page=1&limit=10
```

Exemplo:

```http
GET /users/?page=2&limit=5
```

Resposta:

```json
{
  "items": [],
  "total": 20,
  "page": 2,
  "limit": 5,
  "pages": 4
}
```

---

## ✅ Validações

A API valida:

* Nome obrigatório
* Nome não pode ser vazio
* Nome não pode conter apenas espaços
* E-mail obrigatório
* Formato válido de e-mail
* E-mail único

Exemplo de erro:

```json
{
  "detail": "Email já cadastrado"
}
```

Status:

```text
409 Conflict
```

---

## 🗄️ Banco de dados

O projeto utiliza:

```text
PostgreSQL 16
```

A persistência é realizada através do SQLAlchemy.

As alterações do schema são controladas pelo Alembic.

### Migration atual

```text
e81d74b9efea — create users table
```

Para verificar a migration atual:

```bash
docker compose exec api alembic current
```

Para visualizar o histórico:

```bash
docker compose exec api alembic history
```

---

## 🐳 Docker

A aplicação utiliza dois containers:

```text
fastapi_api
fastapi_postgres
```

Para iniciar o projeto:

```bash
docker compose up -d
```

Para verificar os containers:

```bash
docker compose ps
```

Para visualizar os logs da API:

```bash
docker compose logs api
```

Para parar os containers:

```bash
docker compose down
```

---

## 🔄 Migrations

Para aplicar as migrations:

```bash
docker compose exec api alembic upgrade head
```

Para criar uma nova migration:

```bash
docker compose exec api alembic revision --autogenerate -m "descrição da alteração"
```

---

## 🧪 Testes

O projeto possui testes automatizados utilizando **Pytest**.

Os testes utilizam um banco PostgreSQL separado:

```text
fastapi_test_db
```

Para executar:

```bash
pytest
```

Os testes cobrem:

* Inicialização da aplicação
* Conexão com banco
* Existência da tabela `users`
* Criação de usuários
* Busca por ID
* Usuário inexistente
* Listagem
* Paginação
* Atualização de nome
* Atualização de e-mail
* Atualização de nome e e-mail
* Exclusão
* E-mail duplicado
* Validação de e-mail
* Campos obrigatórios
* Nome vazio
* Nome contendo apenas espaços
* Endpoints HTTP

---

## 📚 Documentação da API

Com a aplicação executando, a documentação interativa pode ser acessada em:

```text
http://localhost:8000/docs
```

Documentação alternativa:

```text
http://localhost:8000/redoc
```

---

## 🔐 Variáveis de ambiente

O projeto utiliza variáveis de ambiente para configuração do PostgreSQL.

Exemplo:

```env
POSTGRES_USER=fastapi_user
POSTGRES_PASSWORD=your_password
POSTGRES_DB=fastapi_db
POSTGRES_HOST=localhost
POSTGRES_PORT=5433
```

Durante a execução da API dentro do Docker, o Docker Compose utiliza:

```text
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
```

O arquivo `.env` não deve ser versionado no Git.

---

## 🎯 Objetivo do projeto

Este projeto faz parte de um portfólio voltado para **Engenharia de IA**, com o objetivo de consolidar fundamentos de desenvolvimento backend e infraestrutura necessários para aplicações modernas de inteligência artificial.

A arquitetura e as tecnologias utilizadas fornecem uma base para projetos futuros envolvendo:

* Machine Learning APIs
* LLMs
* RAG
* Agentes de IA
* LangChain
* LangGraph
* Vector Databases
* Pipelines de dados

---

## 👨‍💻 Projeto

Desenvolvido como projeto de portfólio para prática de desenvolvimento de APIs, engenharia de software e infraestrutura para aplicações de IA.
