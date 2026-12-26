from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from database import get_db
from models import DetallePedido, Mesa, Pedido, Producto
from schemas import EstadoMesasResponse, ProductoVendidoResponse, VentasDiaResponse

router = APIRouter(prefix="/reportes", tags=["Reportes"])


@router.get("/ventas", response_model=VentasDiaResponse)
def ventas_del_dia(fecha: date | None = None, db: Session = Depends(get_db)):
    if fecha is None:
        fecha = date.today()

    stmt = select(func.count(Pedido.id), func.sum(Pedido.total)).where(
        Pedido.estado == "pagado",
        func.date(Pedido.fecha_creacion) == fecha,
    )
    cantidad, total = db.execute(stmt).one()
    return {"fecha": fecha, "cantidad_pedidos": cantidad, "total_ventas": total or 0}


@router.get("/mas-vendidos", response_model=list[ProductoVendidoResponse])
def productos_mas_vendidos(n: int = 5, db: Session = Depends(get_db)):
    if n < 1:
        raise HTTPException(status_code=400, detail="n debe ser mayor que 0")

    unidades = func.sum(DetallePedido.cantidad)
    stmt = (
        select(Producto.id.label("producto_id"), Producto.nombre, unidades.label("unidades_vendidas"))
        .join(DetallePedido, DetallePedido.producto_id == Producto.id)
        .join(Pedido, DetallePedido.pedido_id == Pedido.id)
        .where(Pedido.estado == "pagado")
        .group_by(Producto.id, Producto.nombre)
        .order_by(unidades.desc(), Producto.nombre)
        .limit(n)
    )
    return db.execute(stmt).all()


@router.get("/mesas", response_model=EstadoMesasResponse)
def estado_de_mesas(db: Session = Depends(get_db)):
    mesas = db.scalars(select(Mesa).order_by(Mesa.numero)).all()
    ocupadas = len([mesa for mesa in mesas if mesa.estado == "ocupada"])
    return {"libres": len(mesas) - ocupadas, "ocupadas": ocupadas, "mesas": mesas}
