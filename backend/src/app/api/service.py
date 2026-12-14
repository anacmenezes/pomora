
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.models import Item
from app.api.schemas import ItemCreate, ItemUpdate


def criar_item(db: Session, dados: ItemCreate) -> Item:
    item = Item(**dados.model_dump())

    db.add(item)
    db.commit()
    db.refresh(item)

    return item


def listar_itens(db: Session) -> list[Item]:
    return db.scalars(select(Item)).all()


def buscar_item(db: Session, item_id: int) -> Item | None:
    return db.get(Item, item_id)


def atualizar_item(
    db: Session,
    item: Item,
    dados: ItemUpdate
) -> Item:
    atualizacoes = dados.model_dump(exclude_unset=True)

    for campo, valor in atualizacoes.items():
        setattr(item, campo, valor)

    db.commit()
    db.refresh(item)

    return item


def excluir_item(db: Session, item: Item) -> None:
    db.delete(item)
    db.commit()
