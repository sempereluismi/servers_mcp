import json
import unicodedata
from pathlib import Path
from typing import TypedDict

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel, Field, TypeAdapter, ValidationError

mcp = MCPServer("Recetas de cocina")
ARCHIVO_RECETAS = Path(__file__).resolve().parent / "recetas.json"


class Receta(BaseModel):
    nombre: str = Field(min_length=1)
    ingredientes: list[str] = Field(min_length=1)
    pasos: list[str] = Field(min_length=1)


class Sugerencia(TypedDict):
    receta: Receta
    ingredientes_faltantes: list[str]
    se_puede_preparar: bool


def cargar_recetas() -> list[Receta]:
    try:
        with ARCHIVO_RECETAS.open(encoding="utf-8") as archivo:
            datos = json.load(archivo)
        return TypeAdapter(list[Receta]).validate_python(datos)
    except (
        OSError,
        UnicodeDecodeError,
        json.JSONDecodeError,
        ValidationError,
    ) as error:
        raise ToolError(f"No se pudieron cargar las recetas: {error}") from error


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.strip().casefold())
    return "".join(letra for letra in texto if not unicodedata.combining(letra))


@mcp.tool()
def listar_recetas() -> list[Receta]:
    """Lista las recetas disponibles con sus ingredientes y pasos."""
    return cargar_recetas()


@mcp.tool()
def buscar_por_ingrediente(ingrediente: str) -> list[Receta]:
    """Busca recetas que incluyan el ingrediente indicado.

    Args:
        ingrediente: Nombre completo de un ingrediente, por ejemplo tomate.
    """
    buscado = normalizar(ingrediente)
    if not buscado:
        raise ToolError("El ingrediente no puede estar vacío.")
    return [
        receta
        for receta in cargar_recetas()
        if any(normalizar(item) == buscado for item in receta.ingredientes)
    ]


@mcp.tool()
def sugerir_recetas(ingredientes: list[str]) -> list[Sugerencia]:
    """Sugiere recetas que comparten ingredientes y muestra cuáles faltan.

    Args:
        ingredientes: Nombres completos de los ingredientes disponibles.
    """
    disponibles = {normalizar(ingrediente) for ingrediente in ingredientes}
    if not disponibles or "" in disponibles:
        raise ToolError("Indica al menos un ingrediente y evita nombres vacíos.")

    sugerencias: list[Sugerencia] = []
    for receta in cargar_recetas():
        necesarios = {normalizar(ingrediente) for ingrediente in receta.ingredientes}
        if not necesarios & disponibles:
            continue
        faltantes = [
            ingrediente
            for ingrediente in receta.ingredientes
            if normalizar(ingrediente) not in disponibles
        ]
        sugerencias.append(
            {
                "receta": receta,
                "ingredientes_faltantes": faltantes,
                "se_puede_preparar": not faltantes,
            }
        )
    return sorted(
        sugerencias, key=lambda sugerencia: len(sugerencia["ingredientes_faltantes"])
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
