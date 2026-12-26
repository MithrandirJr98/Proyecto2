from fastapi import FastAPI

from routers import categorias, mesas, pedidos, productos, reportes

app = FastAPI(title="API Restaurante")

app.include_router(categorias.router)
app.include_router(mesas.router)
app.include_router(productos.router)
app.include_router(pedidos.router)
app.include_router(reportes.router)
