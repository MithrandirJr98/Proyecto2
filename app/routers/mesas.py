from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import Mesa

from schemas import MesaCreate, MesaResponse, MesaUpdate

router = APIRouter(prefix="/mesas", tags=["Mesas"])


def buscar_mesa(numero: int, db: Session):
    return db.scalars(select(Mesa).where(Mesa.numero == numero)).first()


@router.get("/", response_model=list[MesaResponse])
def listar_mesas(db: Session = Depends(get_db)):
    return db.scalars(select(Mesa).order_by(Mesa.numero)).all()


@router.get("/{numero}", response_model=MesaResponse)
def obtener_mesa(numero: int, db: Session = Depends(get_db)):
    mesa = buscar_mesa(numero, db)
    if mesa is None:
        raise HTTPException(status_code=404, detail="Mesa no encontrada")
    return mesa


@router.post("/", response_model=MesaResponse, status_code=201)
def crear_mesa(data: MesaCreate, db: Session = Depends(get_db)):
    if buscar_mesa(data.numero, db) is not None:
        raise HTTPException(status_code=409, detail="Ya existe una mesa con ese número")

    mesa = Mesa(**data.model_dump())
    db.add(mesa)
    db.commit()
    db.refresh(mesa)
    return mesa

@router.patch("/{numero}", response_model=MesaResponse)
def actualizar_mesa(numero: int, data: MesaUpdate, db: Session = Depends(get_db)):
    mesa = buscar_mesa(numero, db)
    if mesa is None:
        raise HTTPException(status_code=404, detail="Mesa no encontrada")

    cambios = data.model_dump(exclude_none=True)
    if "numero" in cambios and cambios["numero"] != numero:
        if buscar_mesa(cambios["numero"], db) is not None:
            raise HTTPException(status_code=409, detail="Ya existe una mesa con ese número")

    for campo, valor in cambios.items():
        setattr(mesa, campo, valor)
    db.commit()
    db.refresh(mesa)
    return mesa