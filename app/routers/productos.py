from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import Categoria, Producto
from schemas import ProductoCreate, ProductoResponse, ProductoUpdate

router = APIRouter(prefix="/productos", tags=["Productos"])


def buscar_producto(id: int, db: Session):
    producto = db.get(Producto, id)
    if producto is None:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return producto


def verificar_categoria(categoria_id: int, db: Session):
    if db.get(Categoria, categoria_id) is None:
        raise HTTPException(status_code=400, detail="La categoría no existe")


@router.get("/", response_model=list[ProductoResponse])
def listar_productos(
    categoria_id: int | None = None,
    disponible: bool | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(Producto).where(Producto.activo == True).order_by(Producto.nombre)
    if categoria_id is not None:
        stmt = stmt.where(Producto.categoria_id == categoria_id)
    if disponible is not None:
        stmt = stmt.where(Producto.disponible == disponible)
    return db.scalars(stmt).all()


@router.get("/{id}", response_model=ProductoResponse)
def obtener_producto(id: int, db: Session = Depends(get_db)):
    return buscar_producto(id, db)


@router.post("/", response_model=ProductoResponse, status_code=201)
def crear_producto(data: ProductoCreate, db: Session = Depends(get_db)):
    verificar_categoria(data.categoria_id, db)

    producto = Producto(**data.model_dump())
    producto.disponible = producto.stock > 0
    db.add(producto)
    db.commit()
    db.refresh(producto)
    return producto

@router.patch("/{id}", response_model=ProductoResponse)
def actualizar_producto(id: int, data: ProductoUpdate, db: Session = Depends(get_db)):
    producto = buscar_producto(id, db)
    cambios = data.model_dump(exclude_none=True)
    if "categoria_id" in cambios:
        verificar_categoria(cambios["categoria_id"], db)

    estaba_agotado = producto.stock == 0
    for campo, valor in cambios.items():
        setattr(producto, campo, valor)

    if producto.stock == 0:
        producto.disponible = False
    elif estaba_agotado and "disponible" not in cambios:
        producto.disponible = True

    db.commit()
    db.refresh(producto)
    return producto


@router.patch("/{id}/desactivar", response_model=ProductoResponse)
def desactivar_producto(id: int, db: Session = Depends(get_db)):
    producto = buscar_producto(id, db)
    if not producto.activo:
        raise HTTPException(status_code=409, detail="El producto ya está desactivado")

    producto.activo = False
    db.commit()
    db.refresh(producto)
    return producto
