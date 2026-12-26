from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from database import get_db
from models import DetallePedido, Pedido
from routers.mesas import buscar_mesa
from routers.productos import buscar_producto
from schemas import PedidoCreate, PedidoResponse

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


def buscar_pedido(id: int, db: Session):
    pedido = db.get(Pedido, id)
    if pedido is None:
        raise HTTPException(status_code=404, detail="Pedido no encontrado")
    return pedido


@router.get("/", response_model=list[PedidoResponse])
def listar_pedidos(
    estado: str | None = None,
    monto_minimo: int | None = None,
    db: Session = Depends(get_db),
):
    if estado is not None and estado not in ("abierto", "pagado"):
        raise HTTPException(status_code=400, detail="El estado debe ser 'abierto' o 'pagado'")

    stmt = (
        select(Pedido)
        .options(selectinload(Pedido.detalles), selectinload(Pedido.mesa))
        .order_by(Pedido.id)
    )
    if estado is not None:
        stmt = stmt.where(Pedido.estado == estado)
    if monto_minimo is not None:
        stmt = stmt.where(Pedido.total >= monto_minimo)
    return db.scalars(stmt).all()


@router.get("/{id}", response_model=PedidoResponse)
def obtener_pedido(id: int, db: Session = Depends(get_db)):
    return buscar_pedido(id, db)


@router.post("/", response_model=PedidoResponse, status_code=201)
def crear_pedido(data: PedidoCreate, db: Session = Depends(get_db)):
    # 1. Revisar la mesa
    mesa = buscar_mesa(data.numero_mesa, db)
    if mesa is None:
        raise HTTPException(status_code=404, detail="Mesa no encontrada")

    stmt = select(Pedido).where(Pedido.mesa_id == mesa.id, Pedido.estado == "abierto")
    if db.scalars(stmt).first() is not None:
        raise HTTPException(status_code=409, detail="La mesa ya tiene un pedido abierto")

    # 2. Armar el pedido línea por línea
    pedido = Pedido(mesa=mesa, notas=data.notas, total=0)
    for item in data.items:
        producto = buscar_producto(item.producto_id, db)
        if not producto.activo or not producto.disponible:
            raise HTTPException(status_code=409, detail=f"{producto.nombre} no está disponible")
        if producto.stock < item.cantidad:
            raise HTTPException(
                status_code=409,
                detail=f"Stock insuficiente de {producto.nombre}: quedan {producto.stock}",
            )

        producto.stock -= item.cantidad
        if producto.stock == 0:
            producto.disponible = False

        subtotal = producto.precio * item.cantidad
        detalle = DetallePedido(
            producto=producto,
            cantidad=item.cantidad,
            precio_unitario=producto.precio,
            subtotal=subtotal,
        )
        pedido.detalles.append(detalle)
        pedido.total += subtotal

    # 3. Ocupar la mesa y guardar todo junto
    mesa.estado = "ocupada"
    db.add(pedido)
    db.commit()
    db.refresh(pedido)
    return pedido


@router.patch("/{id}/pagar", response_model=PedidoResponse)
def pagar_pedido(id: int, db: Session = Depends(get_db)):
    pedido = buscar_pedido(id, db)
    if pedido.estado != "abierto":
        raise HTTPException(status_code=409, detail="El pedido ya está pagado")

    pedido.estado = "pagado"
    pedido.mesa.estado = "libre"
    db.commit()
    db.refresh(pedido)
    return pedido
