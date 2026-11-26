"""Punto de entrada y menú de consola para el control de stock veterinario."""

from colorama import Fore, Style, init
from tabulate import tabulate

from inventario import (
    ajustar_cantidad,
    cargar_productos,
    crear_producto,
    eliminar_producto,
    guardar_productos,
)


init(autoreset=True)


def leer_entero(mensaje: str, permitir_negativo: bool = False) -> int | None:
    """Lee un número entero por consola de forma segura.

    Args:
        mensaje: Texto que se muestra al pedir el dato.
        permitir_negativo: Si True acepta enteros negativos; si False exige >= 0.

    Returns:
        El entero ingresado o None si el formato es inválido.
    """
    try:
        valor = int(input(mensaje).strip())
        if not permitir_negativo and valor < 0:
            print(f"{Fore.RED}El valor no puede ser negativo.{Style.RESET_ALL}")
            return None
        return valor
    except ValueError:
        print(f"{Fore.RED}Ingresá un número entero válido.{Style.RESET_ALL}")
        return None


def leer_precio(mensaje: str) -> float | None:
    """Lee un precio decimal positivo por consola de forma segura.

    Args:
        mensaje: Texto que se muestra al pedir el precio.

    Returns:
        Precio como float mayor a 0, o None si es inválido.
    """
    try:
        texto = input(mensaje).strip().replace(",", ".")
        precio = float(texto)
        if precio <= 0:
            print(f"{Fore.RED}El precio debe ser mayor a cero.{Style.RESET_ALL}")
            return None
        return precio
    except ValueError:
        print(f"{Fore.RED}Ingresá un precio numérico válido.{Style.RESET_ALL}")
        return None


def mostrar_tabla(productos: list[dict]) -> None:
    """Muestra la lista de productos formateada como tabla con tabulate.

    Args:
        productos: Lista de diccionarios con los productos del stock.
    """
    if not productos:
        print(f"{Fore.YELLOW}No hay productos cargados en el stock.{Style.RESET_ALL}")
        return

    filas = []
    for prod in productos:
        cantidad = prod.get("cantidad", 0)
        estado = (
            f"{Fore.RED}SIN STOCK{Style.RESET_ALL}"
            if cantidad == 0
            else f"{Fore.GREEN}DISPONIBLE{Style.RESET_ALL}"
        )
        filas.append([
            prod.get("id"),
            prod.get("nombre"),
            prod.get("categoria"),
            cantidad,
            f"${prod.get('precio', 0):.2f}",
            estado,
        ])

    encabezados = ["ID", "Producto", "Categoría", "Stock", "Precio", "Estado"]
    print(tabulate(filas, headers=encabezados, tablefmt="grid"))


def opcion_agregar_producto(productos: list[dict]) -> None:
    """Gestiona el alta de un producto nuevo y persiste el cambio en JSON.

    Args:
        productos: Lista actual de productos en memoria.
    """
    nombre = input("Nombre del producto: ").strip()
    if not nombre:
        print(f"{Fore.RED}El nombre no puede estar vacío.{Style.RESET_ALL}")
        return

    categoria = input("Categoría (ej. alimento, antipulgas, higiene): ").strip()
    if not categoria:
        print(f"{Fore.RED}La categoría no puede estar vacía.{Style.RESET_ALL}")
        return

    cantidad = leer_entero("Cantidad inicial: ", permitir_negativo=False)
    if cantidad is None:
        return

    precio = leer_precio("Precio unitario: ")
    if precio is None:
        return

    nuevo = crear_producto(productos, nombre, categoria, cantidad, precio)
    if guardar_productos(productos):
        print(
            f"{Fore.GREEN}Producto '{nuevo['nombre']}' agregado con ID "
            f"{nuevo['id']}.{Style.RESET_ALL}"
        )
    else:
        print(f"{Fore.RED}No se pudo guardar el archivo de stock.{Style.RESET_ALL}")


def opcion_ajustar_stock(productos: list[dict]) -> None:
    """Suma o resta unidades a un producto existente y guarda en JSON.

    Args:
        productos: Lista actual de productos en memoria.
    """
    if not productos:
        print(f"{Fore.YELLOW}Primero cargá algún producto.{Style.RESET_ALL}")
        return

    mostrar_tabla(productos)
    producto_id = leer_entero("ID del producto a ajustar: ", permitir_negativo=False)
    if producto_id is None:
        return

    delta = leer_entero(
        "Cantidad a sumar (ej. 10) o restar (ej. -3): ",
        permitir_negativo=True,
    )
    if delta is None or delta == 0:
        print(f"{Fore.YELLOW}Ingresá una cantidad distinta de cero.{Style.RESET_ALL}")
        return

    if ajustar_cantidad(productos, producto_id, delta):
        if guardar_productos(productos):
            print(f"{Fore.GREEN}Stock actualizado correctamente.{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}Error al guardar los cambios en JSON.{Style.RESET_ALL}")
    else:
        print(
            f"{Fore.RED}No se pudo ajustar: revisá el ID o que el stock "
            f"no quede negativo.{Style.RESET_ALL}"
        )


def opcion_eliminar_producto(productos: list[dict]) -> None:
    """Elimina un producto previo pedido de confirmación y guarda en JSON.

    Args:
        productos: Lista actual de productos en memoria.
    """
    if not productos:
        print(f"{Fore.YELLOW}No hay productos cargados para eliminar.{Style.RESET_ALL}")
        return

    mostrar_tabla(productos)
    producto_id = leer_entero("ID del producto a eliminar: ", permitir_negativo=False)
    if producto_id is None:
        return

    objetivo = next(
        (prod for prod in productos if prod.get("id") == producto_id),
        None,
    )
    if objetivo is None:
        print(f"{Fore.RED}No se encontró un producto con ese ID.{Style.RESET_ALL}")
        return

    confirmacion = (
        input(
            f"¿Seguro que querés eliminar '{objetivo.get('nombre')}' "
            f"(ID {producto_id})? (s/n): "
        )
        .strip()
        .lower()
    )
    if confirmacion != "s":
        print(f"{Fore.YELLOW}Eliminación cancelada.{Style.RESET_ALL}")
        return

    eliminado = eliminar_producto(productos, producto_id)
    if eliminado is not None and guardar_productos(productos):
        print(
            f"{Fore.GREEN}Producto '{eliminado.get('nombre')}' eliminado."
            f"{Style.RESET_ALL}"
        )
    else:
        print(f"{Fore.RED}No se pudo guardar el cambio en JSON.{Style.RESET_ALL}")


def mostrar_menu() -> None:
    """Imprime el menú principal del sistema."""
    print(f"\n{Fore.CYAN}=== CONTROL DE STOCK VETERINARIA ==={Style.RESET_ALL}")
    print("1. Ver todo el stock")
    print("2. Agregar producto")
    print("3. Ajustar stock (ingreso / egreso)")
    print("4. Eliminar producto")
    print("5. Salir")


def main() -> None:
    """Ejecuta el ciclo principal de la aplicación."""
    productos = cargar_productos()

    while True:
        mostrar_menu()
        opcion = input("Elegí una opción (1-5): ").strip()

        if opcion == "1":
            mostrar_tabla(productos)
        elif opcion == "2":
            opcion_agregar_producto(productos)
        elif opcion == "3":
            opcion_ajustar_stock(productos)
        elif opcion == "4":
            opcion_eliminar_producto(productos)
        elif opcion == "5":
            print(f"{Fore.GREEN}¡Hasta luego!{Style.RESET_ALL}")
            break
        else:
            print(f"{Fore.RED}Opción inválida. Elegí del 1 al 5.{Style.RESET_ALL}")


if __name__ == "__main__":
    main()