from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


# Cria um novo usuário
def create_user(db: Session, user: UserCreate) -> User:
    db_user = User(
        name=user.name,
        email=user.email,
    )
    # Adiciona o usuário ao banco de dados
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user


# Recupera um usuário pelo ID
def get_user(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


# Recupera todos os usuários
def get_users(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    name: str | None = None,
    email: str | None = None,
    sort_by: str = "id",
    order: str = "asc"
) -> tuple[list[User], int]:

    query = db.query(User)

    # Aplica filtros de nome e email, se fornecidos
    if name:
        query = query.filter(
            User.name.ilike(f"%{name}%")
        )

    if email:
        query = query.filter(
            User.email.ilike(f"%{email}%")
        )

    total = query.count()

    # Define a coluna de ordenação com base no parâmetro sort_by
    if sort_by == "name":
        sort_column = User.name
    elif sort_by == "email":
        sort_column = User.email
    else:
        sort_column = User.id

    if order == "desc":
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    users = (
        query
        .offset(skip)
        .limit(limit)
        .all()
    )

    return users, total

# Atualiza um usuário existente
def update_user(db, user_id, user):
    db_user = get_user(db, user_id)

    if db_user is None:
        return None

    if user.name is not None:
        db_user.name = user.name

    if user.email is not None:
        db_user.email = user.email

    try:
        db.commit()
        db.refresh(db_user)

    except IntegrityError:
        db.rollback()
        raise ValueError("Email já cadastrado")

    return db_user


# Deleta um usuário
def delete_user(db: Session, user_id: int) -> bool:
    user = db.get(User, user_id)

    if not user:
        return False

    db.delete(user)
    db.commit()

    return True