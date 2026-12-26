from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class CategoriaBase(BaseModel):
    nombre: str = Field(min_length=1, max_length=50)
    descripcion: str | None = Field(default=None, max_length=100)

class CategoriaCreate(CategoriaBase):
    pass

class CategoriaResponse(CategoriaBase):
    model_config = ConfigDict(from_attributes=True)
    id: int




class MesaBase(BaseModel):
    numero: int = Field(gt=0)
    capacidad: int = Field(gt=0)

class MesaCreate(MesaBase):
    pass

class MesaUpdate(BaseModel):
    numero: int | None = Field(default=None, gt=0)
    capacidad: int | None = Field(default=None, gt=0)

class MesaResponse(MesaBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    estado: str




class ProductoBase(BaseModel):
    nombre: str = Field(min_length=1, max_length=50)
    descripcion: str | None = Field(default=None, max_length=100)
    precio: int = Field(gt=0)
    stock: int = Field(default=0, ge=0)
    categoria_id: int

class ProductoCreate(ProductoBase):
    pass

class ProductoUpdate(BaseModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=50)
    descripcion: str | None = Field(default=None, max_length=100)
    precio: int | None = Field(default=None, gt=0)
    stock: int | None = Field(default=None, ge=0)
    disponible: bool | None = None
    categoria_id: int | None = None

class ProductoResponse(ProductoBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    disponible: bool
    activo: bool

class ItemPedidoCreate(BaseModel):
    producto_id: int
    cantidad: int = Field(gt=0)


class PedidoCreate(BaseModel):
    numero_mesa: int
    notas: str | None = Field(default=None, max_length=250)
    items: list[ItemPedidoCreate] = Field(min_length=1)


class DetallePedidoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    producto_id: int
    cantidad: int
    precio_unitario: int
    subtotal: int


class PedidoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    estado: str
    notas: str | None
    total: int
    fecha_creacion: datetime
    mesa: MesaResponse
    detalles: list[DetallePedidoResponse]


class VentasDiaResponse(BaseModel):
    fecha: date
    cantidad_pedidos: int
    total_ventas: int


class ProductoVendidoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    producto_id: int
    nombre: str
    unidades_vendidas: int


class EstadoMesasResponse(BaseModel):
    libres: int
    ocupadas: int
    mesas: list[MesaResponse]
