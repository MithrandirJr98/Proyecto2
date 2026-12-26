from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import Categoria
from schemas import CategoriaCreate, CategoriaResponse

router = APIRouter(prefix="/categorias", tags=["Categorias"])


@router.get("/", response_model=list[CategoriaResponse])
def listar_categorias(db: Session = Depends(get_db)):
    return db.scalars(select(Categoria)).all()

@router.post("/", response_model=CategoriaResponse, status_code=201)
def crear_categoria(data: CategoriaCreate, db: Session = Depends(get_db)):
    existente = db.scalars(select(Categoria).where(Categoria.nombre == data.nombre)).first()
    if existente is not None:
        raise HTTPException(status_code=409, detail="Ya existe una categoría con ese nombre")

    categoria = Categoria(**data.model_dump())
    db.add(categoria)
    db.commit()
    db.refresh(categoria)
    return categoria

@router.delete("/{id}", status_code=204)
def eliminar_categoria(id: int, db: Session = Depends(get_db)):
    categoria = db.get(Categoria, id)
    if categoria is None:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    if categoria.productos:
        raise HTTPException(status_code=409, detail="No se puede eliminar: la categoría tiene productos")

    db.delete(categoria)
    db.commit()