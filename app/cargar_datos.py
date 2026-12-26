from datetime import timedelta

from sqlalchemy import select

from database import SessionLocal
from models import Categoria, Mesa, Producto
from routers.pedidos import crear_pedido, pagar_pedido
from schemas import ItemPedidoCreate, PedidoCreate


def main():
    with SessionLocal() as db:
        if db.scalars(select(Categoria)).first() or db.scalars(select(Mesa)).first():
            print("La base ya tiene datos, no se cargó nada. Para vaciarla:")
            print("uv run alembic downgrade base && uv run alembic upgrade head")
            return

        entradas = Categoria(nombre="Entradas", descripcion="Para compartir")
        fondos = Categoria(nombre="Platos de fondo")
        postres = Categoria(nombre="Postres")
        bebidas = Categoria(nombre="Bebidas", descripcion="Frías y calientes")

        empanadas = Producto(nombre="Empanadas de queso", precio=4500, stock=30, categoria=entradas)
        ceviche = Producto(nombre="Ceviche", precio=7900, stock=15, categoria=entradas)
        lasana = Producto(nombre="Lasaña", precio=8500, stock=12, categoria=fondos)
        cordero = Producto(nombre="Cordero magallánico", precio=16900, stock=8, categoria=fondos)
        flan = Producto(nombre="Flan", precio=3200, stock=20, categoria=postres)
        torta = Producto(nombre="Torta de calafate", precio=4200, stock=0, disponible=False, categoria=postres)
        jugo = Producto(nombre="Jugo natural", precio=2500, stock=40, categoria=bebidas)
        te = Producto(nombre="Té", precio=1500, stock=50, activo=False, categoria=bebidas)

        db.add_all([entradas, fondos, postres, bebidas])
        db.add_all([empanadas, ceviche, lasana, cordero, flan, torta, jugo, te])
        db.add_all([
            Mesa(numero=1, capacidad=2),
            Mesa(numero=2, capacidad=4),
            Mesa(numero=3, capacidad=4),
            Mesa(numero=4, capacidad=6),
            Mesa(numero=5, capacidad=8),
        ])
        db.commit()

        def pedir(numero_mesa, *lineas, notas=None):
            items = [ItemPedidoCreate(producto_id=p.id, cantidad=c) for p, c in lineas]
            return crear_pedido(PedidoCreate(numero_mesa=numero_mesa, notas=notas, items=items), db)

        pedido_ayer = pedir(1, (lasana, 2), (jugo, 2))
        pedido_ayer.fecha_creacion -= timedelta(days=1)
        pagar_pedido(pedido_ayer.id, db)

        pagar_pedido(pedir(2, (empanadas, 2), (cordero, 1), (jugo, 3)).id, db)
        pagar_pedido(pedir(1, (ceviche, 1), (flan, 2)).id, db)
        pedir(3, (cordero, 2), (jugo, 4), notas="Una persona es celíaca")
        pedir(5, (empanadas, 3), (lasana, 4))

        print("Datos cargados: 4 categorías, 8 productos, 5 mesas y 5 pedidos")


if __name__ == "__main__":
    main()
