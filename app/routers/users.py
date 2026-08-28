from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Literal

from app.crud.user import create_user, get_user, get_users, update_user, delete_user
from app.database.session import get_db
from app.schemas.user import UserCreate, UserListResponse, UserResponse, UserUpdate

# Cria um roteador para os endpoints de usuários
router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


# Endpoint para criar um novo usuário
@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)

def create_user_endpoint(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    try:
        return create_user(db, user)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email já cadastrado"
        )


# Endpoint para obter um usuário pelo ID
@router.get(
    "/{user_id}",
    response_model=UserResponse
)

# Função para obter um usuário pelo ID
def get_user_endpoint(
    user_id: int,
    db: Session = Depends(get_db)
):
    user = get_user(db, user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário não encontrado"
        )

    return user


# Endpoint para obter todos os usuários com paginação
@router.get(
    "/",
    response_model=UserListResponse
)

# Função para obter todos os usuários com paginação
def get_users_endpoint(
    page: int = Query(
        default=1,
        ge=1,
        description="Número da página"
    ),
    limit: int = Query(
        default=10,
        ge=1,
        le=100,
        description="Quantidade de usuários por página"
    ),
    name: str | None = Query(
        default=None,
        description="Filtra usuários pelo nome"
    ),
    email: str | None = Query(
        default=None,
        description="Filtra usuários pelo email"
    ),
    sort_by: Literal["id", "name", "email"] = Query(
        default="id",
        description="Campo utilizado para ordenação"
    ),
    order: Literal["asc", "desc"] = Query(
        default="asc",
        description="Direção da ordenação"
    ),
    db: Session = Depends(get_db)
):
    skip = (page - 1) * limit

    users, total = get_users(
        db,
        skip=skip,
        limit=limit,
        name=name,
        email=email,
        sort_by=sort_by,
        order=order
    )

    pages = (total + limit - 1) // limit

    return {
        "items": users,
        "page": page,
        "limit": limit,
        "total": total,
        "pages": pages
    }


# Endpoint para atualizar um usuário existente
@router.put(
    "/{user_id}",
    response_model=UserResponse
)

# Função para atualizar um usuário existente
def update_user_endpoint(
    user_id: int,
    user: UserUpdate,
    db: Session = Depends(get_db)
):
    try:
        updated_user = update_user(db, user_id, user)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )

    if updated_user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário não encontrado"
        )

    return updated_user


# Endpoint para deletar um usuário
@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT
)

# Função para deletar um usuário
def delete_user_endpoint(
    user_id: int,
    db: Session = Depends(get_db)
):
    deleted = delete_user(db, user_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário não encontrado"
        )