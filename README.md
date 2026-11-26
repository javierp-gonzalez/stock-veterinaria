# Control de Stock para Veterinaria

Sistema de consola desarrollado en **Python** para gestionar el inventario de productos veterinarios con persistencia de datos en formato **JSON**.

## Funcionalidades

- **Ver todo el stock:** muestra los productos en formato de tabla (`ID`, `Producto`, `Categoría`, `Stock`, `Precio`, `Estado`), marcando `DISPONIBLE` cuando hay unidades y `SIN STOCK` cuando la cantidad es `0`.
- **Agregar producto:** registra nuevos ítems con validación de datos y asigna un `ID` incremental automático.
- **Ajustar stock (ingreso / egreso):** suma o resta unidades a un producto existente sin modificar su precio unitario ni permitir valores negativos.
- **Eliminar producto:** quita un producto del inventario previa confirmación (`s/n`) para evitar borrados accidentales.
- **Persistencia en JSON:** guarda y carga automáticamente los datos desde `data/stock.json`.

## Estructura del proyecto

```text
stock_veterinaria/
├── data/
│   └── stock.json       # Base de datos local en formato JSON
├── inventario.py        # Lógica de negocio y lectura/escritura JSON
├── main.py              # Menú interactivo de consola y validación de entradas
├── requirements.txt     # Dependencias externas del proyecto
├── .gitignore           # Archivos y carpetas ignorados por Git
└── README.md            # Documentación del proyecto