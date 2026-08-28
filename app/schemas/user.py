from pydantic import BaseModel, ConfigDict, EmailStr, field_validator


# Schema para criação de usuário
class UserCreate(BaseModel):
    name: str
    email: EmailStr

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Nome não pode ser vazio")

        return value


# Schema para atualização de usuário
class UserUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if not value:
            raise ValueError("Nome não pode ser vazio")

        return value


# Schema de resposta de usuário
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


# Schema para listagem de usuários com paginação
class UserListResponse(BaseModel):
    items: list[UserResponse]
    page: int
    limit: int
    total: int
    pages: int