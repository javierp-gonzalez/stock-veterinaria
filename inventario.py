"""Módulo para gestionar el inventario de productos veterinarios en JSON."""

import json
from pathlib import Path


RUTA_ARCHIVO_DEFAULT = Path("data/stock.json")


def cargar_productos(ruta_archivo: Path = RUTA_ARCHIVO_DEFAULT) -> list[dict]:
    """Carga la lista de productos desde un archivo JSON.

    Args:
        ruta_archivo: Ruta del archivo JSON con los datos del stock.

    Returns:
        Lista de diccionarios con los productos cargados o lista vacía si falla.
    """
    try:
        if not ruta_archivo.exists():
            return []
        contenido = ruta_archivo.read_text(encoding="utf-8").strip()
        if not contenido:
            return []
        datos = json.loads(contenido)
        return datos if isinstance(datos, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def guardar_productos(
    productos: list[dict],
    ruta_archivo: Path = RUTA_ARCHIVO_DEFAULT,
) -> bool:
    """Guarda la lista de productos en un archivo JSON.

    Args:
        productos: Lista de diccionarios que representan el stock.
        ruta_archivo: Ruta del archivo JSON de destino.

    Returns:
        True si el guardado fue exitoso, False en caso de error.
    """
    try:
        ruta_archivo.parent.mkdir(parents=True, exist_ok=True)
        texto_json = json.dumps(productos, indent=4, ensure_ascii=False)
        ruta_archivo.write_text(texto_json, encoding="utf-8")
        return True
    except OSError:
        return False


def generar_nuevo_id(productos: list[dict]) -> int:
    """Genera un identificador entero incremental para un nuevo producto.

    Args:
        productos: Lista actual de productos.

    Returns:
        Siguiente ID disponible.
    """
    if not productos:
        return 1
    ids_existentes = [
        item.get("id", 0)
        for item in productos
        if isinstance(item.get("id"), int)
    ]
    return (max(ids_existentes) if ids_existentes else 0) + 1


def crear_producto(
    productos: list[dict],
    nombre: str,
    categoria: str,
    cantidad: int,
    precio: float,
) -> dict:
    """Crea un nuevo producto y lo agrega a la lista de stock en memoria.

    Args:
        productos: Lista actual de productos.
        nombre: Nombre del producto veterinario.
        categoria: Categoría del producto (ej. alimento, antipulgas, higiene).
        cantidad: Unidades iniciales disponibles.
        precio: Precio unitario del producto.

    Returns:
        Diccionario correspondiente al producto creado.
    """
    producto = {
        "id": generar_nuevo_id(productos),
        "nombre": nombre.strip(),
        "categoria": categoria.strip(),
        "cantidad": cantidad,
        "precio": round(precio, 2),
    }
    productos.append(producto)
    return producto


def ajustar_cantidad(productos: list[dict], producto_id: int, delta: int) -> bool:
    """Suma o resta unidades al stock de un producto sin permitir negativos.

    Args:
        productos: Lista actual de productos.
        producto_id: Identificador del producto a modificar.
        delta: Cantidad a sumar (positiva) o restar (negativa).

    Returns:
        True si se actualizó el stock, False si no existe o quedaría negativo.
    """
    for producto in productos:
        if producto.get("id") == producto_id:
            nueva_cantidad = producto.get("cantidad", 0) + delta
            if nueva_cantidad < 0:
                return False
            producto["cantidad"] = nueva_cantidad
            return True
    return False


def eliminar_producto(productos: list[dict], producto_id: int) -> dict | None:
    """Elimina un producto de la lista según su ID.

    Args:
        productos: Lista actual de productos en memoria.
        producto_id: Identificador del producto a eliminar.

    Returns:
        El diccionario del producto eliminado si existía, o None si no se encontró.
    """
    for indice, producto in enumerate(productos):
        if producto.get("id") == producto_id:
            return productos.pop(indice)
    return None