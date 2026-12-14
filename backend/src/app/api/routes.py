
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.database import get_db
from app.api import service
from app.api.schemas import ItemCreate, ItemRead, ItemUpdate

router = APIRouter(
    prefix="/items",
    tags=["Items"]
)


@router.post(
    "/",
    response_model=ItemRead,
    status_code=status.HTTP_201_CREATED
)
def criar_item(dados: ItemCreate, db: Session = Depends(get_db)):
    return service.criar_item(db, dados)


@router.get(
    "/",
    response_model=list[ItemRead]
)
def listar_itens(db: Session = Depends(get_db)):
    return service.listar_itens(db)


@router.get(
    "/{item_id}",
    response_model=ItemRead
)
def buscar_item(item_id: int, db: Session = Depends(get_db)):
    item = service.buscar_item(db, item_id)

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item não encontrado."
        )

    return item


@router.patch(
    "/{item_id}",
    response_model=ItemRead
)
def atualizar_item(
    item_id: int,
    dados: ItemUpdate,
    db: Session = Depends(get_db)
):
    item = service.buscar_item(db, item_id)

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item não encontrado."
        )

    return service.atualizar_item(db, item, dados)


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def excluir_item(item_id: int, db: Session = Depends(get_db)):
    item = service.buscar_item(db, item_id)

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item não encontrado."
        )

    service.excluir_item(db, item)
