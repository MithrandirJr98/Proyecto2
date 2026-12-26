# API de pedidos para restaurante

API REST para gestionar la carta, las mesas y los pedidos de un restaurante.
Hecha con FastAPI, SQLAlchemy, Alembic y PostgreSQL.

## Requisitos

- Linux, uv y PostgreSQL
- Un rol de PostgreSQL con el nombre de tu usuario del sistema. Si no existe:

```bash
sudo su - postgres -c "createuser -s $(whoami)"
```

## Instalación

Desde la carpeta del proyecto:

```bash
uv sync
createdb restaurante
cd app
uv run alembic upgrade head
uv run python cargar_datos.py
```

## Ejecución

Desde la carpeta `app`:

```bash
uv run fastapi dev main.py
```

La documentación para probar la API queda en http://localhost:8000/docs

## Endpoints

**Categorías** (`/categorias`)
- Listar, crear y eliminar
- Solo se elimina si no tiene productos

**Productos** (`/productos`)
- Listar, obtener por id, crear, actualizar y desactivar
- Filtros: `categoria_id` y `disponible`

**Mesas** (`/mesas`)
- Listar, obtener por número, crear y actualizar

**Pedidos** (`/pedidos`)
- Listar, obtener por número, crear y pagar
- Filtros: `estado` y `monto_minimo`

**Reportes** (`/reportes`)
- `/ventas`: ventas de un día
- `/mas-vendidos`: los N productos más vendidos
- `/mesas`: estado de las mesas

## Bitácora

1. secreó el proyecto

2. se agregaron las dependencias

3. se intentó crear la base de datos pero falló porque no existía mi "rol"

4. se creó mi rol para luego crear la BD

5. reemplzao la carpeta src/ por app/ y se crearon los archivos main.py, database.py, models.py y schemas.py
luego se borran los bloques relacionados con src [build-system] porque hacían fallar a uv sync

6. se conectó python con postgreSQL

7. se creo el modelo categoria en models.py con nombre unico y descripcion opcional basandome en el apartado 3.4 del apunte y 1.relaciones.py de os ejercicios

8. se creó el modelo Producto y su relación uno a muchos con Categoria, basandome nuevamente en el apartado 3.4 del apunte y 1.relaciones.py

9. se creó el modelo Mesa con número único y estado "libre" por defecto

10. se creó el modelo Pedido y su relación uno a muchos con Mesa, basandome en lo mismo mas estudiante.py

11. se creó DetallePedido, que une pedidos y productos (muchos a muchos) guardando cantidad y precio, basandome en modelos.py

12. se inicializo alembic y se hicieron las configuraciones descritas en el apunte, apaetado 3.5, esto incluye la configuracion de alembic.ini, se hizo el cambio de URL, se editó env.py siguiendo las instrucciones del apunte y luego para los scripts de migracion usé la version para autogenerar los scipts. Finalmente se comprobó el funcionamiento por terminal

13. se crearon los esquemas de Categoria y el primer endpoint (listar categorías) con APIRouter, basándome en los apartados 4.5 y 4.6

14. se creó el endpoint para crear categorías, validando que el nombre no se repita, basándome en el apartado 4.7

15. se creó el endpoint para eliminar categorías, solo si no tienen productos, basándome en el apartado 4.5

16. se crearon los esquemas de Mesa (crear, actualizar y responder), basándome en el apartado 4.5

17. se crearon los endpoints para listar, obtener por número y crear mesas, basándome en los apartados 4.5 y 4.6

18. se creó el endpoint para actualizar mesas con PATCH, validando que el número no se repita, basándome en el apartado 4.5

19. se crearon los esquemas de Producto (crear, actualizar y responder), basándome en el apartado 4.5

20. se crearon los endpoints para listar (con filtros por categoría y disponibilidad), obtener y crear productos, basándome en los apartados 4.4 y 4.5

21. se crearon los endpoints para actualizar y desactivar productos. Al llegar a stock 0 el producto queda no disponible, basándome en el apartado 4.5

22. se crearon los esquemas de Pedido y el endpoint para crear pedidos: valida mesa y stock, descuenta el stock, calcula el total y ocupa la mesa. Todo se guarda con un solo commit, así que si algo falla no se guarda nada. Basado en los apartados 3.4, 4.3 y 4.5

23. se crearon los endpoints para listar (con filtros por estado y monto mínimo), obtener y pagar pedidos. Al pagar, la mesa queda libre. Basado en los apartados 4.4 y 4.5 y en 5-fastapi/api.py

24. se crearon los reportes: ventas de un día, productos más vendidos y estado de las mesas. Las ventas consideran solo pedidos pagados. Basado en el group_by de estudiantes.py, más join y func.sum

25. se creó el script cargar_datos.py, que llena la base con categorías, productos, mesas y pedidos de ejemplo. No carga nada si ya hay datos. Basado en 1.relaciones.py y el apartado 2.8


Declaración de IA

- se usó el apoyo de IA para descomponer por secciones los pasos que hay que seguir

- del punto 3 al 4 se consultó el error y como resolverlo (sudo su - postgres -c "createuser -s $(whoami)")

- La IA recomendó el cambio de src a app y me ayudó a encontrar el error en el punto 5

- en el punto 7, 8 y 11 la IA ayudo a corregir errores de tipos y valores por defecto

- para la migracion de datos con alembic (y para probar los valores de los modelos) la IA me ayudó con los comandos de la terminal

- en el punto 13 (schemas.py, main.py y routers/categorias.py) la IA me explicó los conceptos y me dio un ejemplo conceptual que yo adapté a categorías. También revisó los esquemas y me hizo notar que los largos máximos no coincidían con los del modelo, lo cual cambié para que coincidan

- En los puntos 16 y 17 la IA me ayudó a entender las diferencias entre los esquemas de creación, actualización y respuesta, además de cómo obtener una mesa por su número en lugar de su ID

- En el punto 18 la IA me explicó cómo realizar actualizaciones parciales con PATCH y cómo utilizar exclude_unset=True para modificar únicamente los atributos ingresados

- En el punto 19 la IA me ayudó a revisar que los tipos de datos y las restricciones de los esquemas coincidieran con los del modelo Producto

- En el punto 20 consulté a la IA cómo implementar más de un filtro opcional en una misma consulta y cómo hacer que funcionen tanto juntos como por separado

- En el punto 21 la IA me ayudó con la lógica para desactivar productos sin eliminarlos de la base de datos y controlar su disponibilidad según el stock

- En el punto 22 la IA me ayudó a ordenar las validaciones necesarias para crear un pedido y me explicó el funcionamiento de flush, commit y rollback, además de cómo realizar todas las operaciones dentro de una misma transacción

- En el punto 23 la IA me ayudó a revisar la lógica del pago de pedidos y cómo actualizar el estado de la mesa asociada mediante las relaciones de SQLAlchemy

- para el punto 25 le pedí a la IA que rellene los datos

- el manual de uso del principio lo hizo la ia