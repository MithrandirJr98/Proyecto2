from database import Base

from sqlalchemy import  Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from datetime import datetime

class Categoria(Base):
    __tablename__ = "categorias"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50), unique=True)
    descripcion: Mapped[str | None] = mapped_column(String(100))

    #relaciones
    productos: Mapped[list["Producto"]] = relationship(back_populates="categoria")

class Producto(Base):
    __tablename__ = "productos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(50))
    descripcion: Mapped[str | None] = mapped_column(String(100))
    precio: Mapped[int] = mapped_column(Integer)
    stock: Mapped[int] = mapped_column(Integer, default= 0)
    disponible: Mapped[bool] = mapped_column(Boolean, default= True)
    activo: Mapped[bool] = mapped_column(Boolean, default= True)

    #relaciones
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id"))
    categoria: Mapped["Categoria"] = relationship(back_populates="productos")

    detalles: Mapped[list["DetallePedido"]] = relationship(back_populates="producto")


class Mesa(Base):
    __tablename__ = "mesas"

    id: Mapped[int] = mapped_column(primary_key=True)
    numero: Mapped[int] = mapped_column(Integer, unique=True)
    capacidad: Mapped[int] = mapped_column(Integer)
    estado: Mapped[str] = mapped_column(String(20), default="libre")

    #relaciones
    pedidos: Mapped[list["Pedido"]] = relationship(back_populates="mesa")

class Pedido(Base):
    __tablename__ = "pedidos"

    id: Mapped[int] = mapped_column(primary_key=True)
    estado: Mapped[str] = mapped_column(String(20), default="abierto")
    notas: Mapped[str | None] = mapped_column(String(250))
    total: Mapped[int] = mapped_column(Integer, default= 0)
    fecha_creacion: Mapped[datetime] = mapped_column(default=datetime.now)

    #relaciones
    mesa_id: Mapped[int] = mapped_column(ForeignKey("mesas.id"))
    mesa: Mapped["Mesa"] = relationship(back_populates="pedidos")

    detalles: Mapped[list["DetallePedido"]] = relationship(back_populates="pedido")

class DetallePedido(Base):
    __tablename__ = "detalles_pedidos"

    id: Mapped[int] = mapped_column(primary_key=True)
    cantidad: Mapped[int] = mapped_column(Integer)
    precio_unitario: Mapped[int] = mapped_column(Integer)
    subtotal: Mapped[int] = mapped_column(Integer)

    #relaciones
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedidos.id"))
    producto_id: Mapped[int] = mapped_column(ForeignKey("productos.id"))

    pedido: Mapped["Pedido"] = relationship(back_populates="detalles")
    producto: Mapped["Producto"] = relationship(back_populates="detalles")
