import os

from sqlalchemy import text
from app.crud.user import create_user, get_user, get_users, update_user, delete_user
from app.schemas.user import UserCreate, UserUpdate
from app.main import app


# Teste para checar se a instância do aplicativo FastAPI existe
def test_app_exists():
    assert app is not None

# Teste para checar se a variável de ambiente DATABASE_URL está configurada corretamente para o banco de dados de teste
def test_database_url_is_test_database():
    database_url = os.getenv("DATABASE_URL")

    assert database_url is not None
    assert "fastapi_test_db" in database_url

# Teste para checar se a conexão com o banco de dados de teste está funcionando corretamente
def test_database_connection(db):
    result = db.execute(text("SELECT 1"))

    assert result.scalar() == 1

# Teste para checar se a tabela 'users' existe no banco de dados de teste
def test_users_table_exists(db):
    result = db.execute(
        text(
            """
            SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_name = 'users'
            )
            """
        )
    )

    assert result.scalar() is True

# Teste para checar se é possível criar um usuário no banco de dados de teste
def test_create_user(db):
    user_data = UserCreate(
        name="Teste Pytest",
        email="teste.pytest@example.com"
    )

    user = create_user(db, user_data)

    assert user.id is not None
    assert user.name == "Teste Pytest"
    assert user.email == "teste.pytest@example.com"

# Teste para checar se é possível buscar um usuário pelo ID no banco de dados de teste
def test_get_user(db):
    user_data = UserCreate(
        name="Usuário Busca",
        email="busca@example.com"
    )

    created_user = create_user(db, user_data)

    user = get_user(db, created_user.id)

    assert user is not None
    assert user.id == created_user.id
    assert user.name == "Usuário Busca"
    assert user.email == "busca@example.com"

# Teste para checar se a função get_user retorna None quando o usuário não é encontrado (404)
def test_get_user_not_found(db):
    user = get_user(db, 999999)

    assert user is None

# Teste para checar se é possível buscar múltiplos usuários no banco de dados de teste
def test_get_users(db):
    user_1 = create_user(
        db,
        UserCreate(
            name="Alice Teste",
            email="alice@example.com"
        )
    )

    user_2 = create_user(
        db,
        UserCreate(
            name="Bruno Teste",
            email="bruno@example.com"
        )
    )

    users, total = get_users(
        db,
        skip=0,
        limit=10
    )

    assert total == 2
    assert len(users) == 2

    assert users[0].id == user_1.id
    assert users[1].id == user_2.id

def test_get_users_pagination(db):
    create_user(
        db,
        UserCreate(
            name="Usuario 1",
            email="usuario1@example.com"
        )
    )

    create_user(
        db,
        UserCreate(
            name="Usuario 2",
            email="usuario2@example.com"
        )
    )

    create_user(
        db,
        UserCreate(
            name="Usuario 3",
            email="usuario3@example.com"
        )
    )

    users, total = get_users(
        db,
        skip=1,
        limit=1
    )

    assert total == 3
    assert len(users) == 1
    assert users[0].name == "Usuario 2"

# Teste para checar se é possível atualizar o nome de um usuário no banco de dados de teste
def test_update_user_name(db):
    user = create_user(
        db,
        UserCreate(
            name="Nome Original",
            email="original@example.com"
        )
    )

    updated_user = update_user(
        db,
        user.id,
        UserUpdate(name="Nome Atualizado")
    )

    assert updated_user is not None
    assert updated_user.id == user.id
    assert updated_user.name == "Nome Atualizado"
    assert updated_user.email == "original@example.com"

# Teste para checar se é possível atualizar o email de um usuário no banco de dados de teste
def test_update_user_email(db):
    user = create_user(
        db,
        UserCreate(
            name="Maria Original",
            email="maria.original@example.com"
        )
    )

    updated_user = update_user(
        db,
        user.id,
        UserUpdate(email="maria.novo@example.com")
    )

    assert updated_user is not None
    assert updated_user.id == user.id
    assert updated_user.name == "Maria Original"
    assert updated_user.email == "maria.novo@example.com"

# Teste para checar se é possível atualizar tanto o nome quanto o email de um usuário no banco de dados de teste
def test_update_user_name_and_email(db):
    user = create_user(
        db,
        UserCreate(
            name="João Original",
            email="joao.original@example.com"
        )
    )

    updated_user = update_user(
        db,
        user.id,
        UserUpdate(
            name="João Atualizado",
            email="joao.atualizado@example.com"
        )
    )

    assert updated_user is not None
    assert updated_user.id == user.id
    assert updated_user.name == "João Atualizado"
    assert updated_user.email == "joao.atualizado@example.com"

# Teste para checar se a função update_user retorna None quando o usuário não é encontrado (404)
def test_update_user_not_found(db):
    updated_user = update_user(
        db,
        999999,
        UserUpdate(name="Não Existe")
    )

    assert updated_user is None

# Teste para checar se é possível deletar um usuário no banco de dados de teste
def test_delete_user(db):
    user = create_user(
        db,
        UserCreate(
            name="Usuário Para Deletar",
            email="deletar@example.com"
        )
    )

    result = delete_user(db, user.id)

    assert result is True

    deleted_user = get_user(db, user.id)

    assert deleted_user is None

# Teste para checar se a função delete_user retorna False quando o usuário não é encontrado (404)
def test_delete_user_not_found(db):
    result = delete_user(db, 999999)

    assert result is False

# Teste para checar se o endpoint de criação de usuário funciona corretamente
def test_create_user_endpoint(client):
    response = client.post(
        "/users/",
        json={
            "name": "Usuário API",
            "email": "usuario.api@example.com"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["id"] is not None
    assert data["name"] == "Usuário API"
    assert data["email"] == "usuario.api@example.com"

# Teste para checar se o endpoint de busca de usuário funciona corretamente
def test_get_user_endpoint(client):
    create_response = client.post(
        "/users/",
        json={
            "name": "Usuário GET",
            "email": "usuario.get@example.com"
        }
    )

    assert create_response.status_code == 201

    created_user = create_response.json()
    user_id = created_user["id"]

    response = client.get(f"/users/{user_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == user_id
    assert data["name"] == "Usuário GET"
    assert data["email"] == "usuario.get@example.com"

# Teste para checar se o endpoint de busca de usuário retorna 404 quando o usuário não é encontrado
def test_get_user_endpoint_not_found(client):
    response = client.get("/users/999999")

    assert response.status_code == 404

    data = response.json()

    assert data["detail"] == "Usuário não encontrado"

# Teste para checar se o endpoint de listagem de usuários com paginação funciona corretamente
def test_get_users_endpoint_pagination(client):
    for i in range(1, 6):
        response = client.post(
            "/users/",
            json={
                "name": f"Usuário Página {i}",
                "email": f"pagina{i}@example.com"
            }
        )

        assert response.status_code == 201

    response = client.get(
        "/users/",
        params={
            "page": 2,
            "limit": 2
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["page"] == 2
    assert data["limit"] == 2
    assert data["total"] == 5
    assert data["pages"] == 3
    assert len(data["items"]) == 2

# Teste para checar se o endpoint PUT atualiza o nome do usuário
def test_update_user_endpoint_name(client):
    create_response = client.post(
        "/users/",
        json={
            "name": "Nome Original API",
            "email": "original.api@example.com"
        }
    )

    assert create_response.status_code == 201

    user_id = create_response.json()["id"]

    response = client.put(
        f"/users/{user_id}",
        json={
            "name": "Nome Atualizado API"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == user_id
    assert data["name"] == "Nome Atualizado API"
    assert data["email"] == "original.api@example.com"

# Teste para checar se o endpoint PUT atualiza o e-mail
def test_update_user_endpoint_email(client):
    create_response = client.post(
        "/users/",
        json={
            "name": "Maria API",
            "email": "maria.original@example.com"
        }
    )

    assert create_response.status_code == 201

    user_id = create_response.json()["id"]

    response = client.put(
        f"/users/{user_id}",
        json={
            "email": "maria.atualizado@example.com"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == user_id
    assert data["name"] == "Maria API"
    assert data["email"] == "maria.atualizado@example.com"


# Teste para checar se o endpoint PUT atualiza nome e e-mail
def test_update_user_endpoint_name_and_email(client):
    create_response = client.post(
        "/users/",
        json={
            "name": "João Original API",
            "email": "joao.original@example.com"
        }
    )

    assert create_response.status_code == 201

    user_id = create_response.json()["id"]

    response = client.put(
        f"/users/{user_id}",
        json={
            "name": "João Atualizado API",
            "email": "joao.atualizado@example.com"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == user_id
    assert data["name"] == "João Atualizado API"
    assert data["email"] == "joao.atualizado@example.com"

# Teste para checar se o endpoint PUT retorna 404 para usuário inexistente
def test_update_user_endpoint_not_found(client):
    response = client.put(
        "/users/999999",
        json={
            "name": "Usuário Inexistente"
        }
    )

    assert response.status_code == 404

    data = response.json()

    assert data["detail"] == "Usuário não encontrado"

# Teste para checar se o endpoint DELETE remove um usuário corretamente
def test_delete_user_endpoint(client):
    create_response = client.post(
        "/users/",
        json={
            "name": "Usuário Para Deletar API",
            "email": "deletar.api@example.com"
        }
    )

    assert create_response.status_code == 201

    user_id = create_response.json()["id"]

    response = client.delete(f"/users/{user_id}")

    assert response.status_code == 204

    get_response = client.get(f"/users/{user_id}")

    assert get_response.status_code == 404

# Teste para checar se o endpoint DELETE retorna 404 para usuário inexistente
def test_delete_user_endpoint_not_found(client):
    response = client.delete("/users/999999")

    assert response.status_code == 404

    data = response.json()

    assert data["detail"] == "Usuário não encontrado"

# Teste para checar se o endpoint rejeita e-mail inválido
def test_create_user_endpoint_invalid_email(client):
    response = client.post(
        "/users/",
        json={
            "name": "Usuário Inválido",
            "email": "email-invalido"
        }
    )

    assert response.status_code == 422

# Teste para checar se o endpoint rejeita usuário sem nome
def test_create_user_endpoint_missing_name(client):
    response = client.post(
        "/users/",
        json={
            "email": "sem.nome@example.com"
        }
    )

    assert response.status_code == 422

# Teste para checar se o endpoint rejeita usuário sem e-mail
def test_create_user_endpoint_missing_email(client):
    response = client.post(
        "/users/",
        json={
            "name": "Sem Email"
        }
    )

    assert response.status_code == 422

# Teste para checar se o endpoint rejeita uma requisição sem corpo
def test_create_user_endpoint_empty_body(client):
    response = client.post(
        "/users/",
        json={}
    )

    assert response.status_code == 422

# Teste para checar se a API rejeita e-mail duplicado
def test_create_user_endpoint_duplicate_email(client):
    first_response = client.post(
        "/users/",
        json={
            "name": "Primeiro Usuário",
            "email": "duplicado@example.com"
        }
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/users/",
        json={
            "name": "Segundo Usuário",
            "email": "duplicado@example.com"
        }
    )

    assert second_response.status_code == 409

    data = second_response.json()

    assert data["detail"] == "Email já cadastrado"

# Teste para checar se a API rejeita nome vazio
def test_create_user_endpoint_empty_name(client):
    response = client.post(
        "/users/",
        json={
            "name": "",
            "email": "nome.vazio@example.com"
        }
    )

    assert response.status_code == 422

# Teste para checar se a API rejeita nome contendo apenas espaços
def test_create_user_endpoint_whitespace_name(client):
    response = client.post(
        "/users/",
        json={
            "name": "   ",
            "email": "nome.espacos@example.com"
        }
    )

    assert response.status_code == 422

# Teste para checar se o PUT rejeita nome vazio
def test_update_user_endpoint_empty_name(client):
    create_response = client.post(
        "/users/",
        json={
            "name": "Nome Original",
            "email": "nome.original@example.com"
        }
    )

    assert create_response.status_code == 201

    user_id = create_response.json()["id"]

    response = client.put(
        f"/users/{user_id}",
        json={
            "name": ""
        }
    )

    assert response.status_code == 422

# Teste para checar se o PUT rejeita nome contendo apenas espaços
def test_update_user_endpoint_whitespace_name(client):
    create_response = client.post(
        "/users/",
        json={
            "name": "Nome Original",
            "email": "nome.espacos@example.com"
        }
    )

    assert create_response.status_code == 201

    user_id = create_response.json()["id"]

    response = client.put(
        f"/users/{user_id}",
        json={
            "name": "   "
        }
    )

    assert response.status_code == 422


# Teste para checar se o PUT rejeita e-mail que já pertence a outro usuário
def test_update_user_endpoint_duplicate_email(client):
    first_response = client.post(
        "/users/",
        json={
            "name": "Primeiro Usuário",
            "email": "primeiro@example.com"
        }
    )

    second_response = client.post(
        "/users/",
        json={
            "name": "Segundo Usuário",
            "email": "segundo@example.com"
        }
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201

    second_user_id = second_response.json()["id"]

    response = client.put(
        f"/users/{second_user_id}",
        json={
            "email": "primeiro@example.com"
        }
    )

    assert response.status_code == 409

    data = response.json()

    assert data["detail"] == "Email já cadastrado"