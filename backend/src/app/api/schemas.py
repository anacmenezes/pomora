
from pydantic import BaseModel, ConfigDict, Field


class ItemBase(BaseModel):
    nome: str = Field(
        min_length=1,
        max_length=150
    )

    descricao: str | None = Field(
        default=None,
        max_length=500
    )

    ativo: bool = True


class ItemCreate(ItemBase):
    pass


class ItemUpdate(BaseModel):
    nome: str | None = Field(
        default=None,
        min_length=1,
        max_length=150
    )

    descricao: str | None = Field(
        default=None,
        max_length=500
    )

    ativo: bool | None = None


class ItemRead(ItemBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
