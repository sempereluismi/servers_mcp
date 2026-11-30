import json
import unicodedata
from pathlib import Path
from typing import Literal, TypedDict

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel, Field, TypeAdapter, ValidationError

mcp = MCPServer("Biblioteca de juegos")
ARCHIVO_JUEGOS = Path(__file__).resolve().parent / "juegos.json"


class Juego(BaseModel):
    titulo: str = Field(min_length=1)
    plataformas: list[str] = Field(min_length=1)
    generos: list[str] = Field(min_length=1)
    estado: Literal["pendiente", "jugando", "completado"]
    horas_jugadas: float = Field(ge=0)


class ResumenBiblioteca(TypedDict):
    total_juegos: int
    horas_jugadas: float
    por_estado: dict[str, int]
    por_plataforma: dict[str, dict[str, int]]


def cargar_juegos() -> list[Juego]:
    try:
        with ARCHIVO_JUEGOS.open(encoding="utf-8") as archivo:
            datos = json.load(archivo)
        return TypeAdapter(list[Juego]).validate_python(datos)
    except (
        OSError,
        UnicodeDecodeError,
        json.JSONDecodeError,
        ValidationError,
    ) as error:
        raise ToolError(f"No se pudo cargar el catálogo de juegos: {error}") from error


def normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.strip().casefold())
    return "".join(letra for letra in texto if not unicodedata.combining(letra))


@mcp.tool()
def listar_juegos() -> list[Juego]:
    """Lista todos los juegos de la biblioteca con plataformas y estado."""
    return cargar_juegos()


@mcp.tool()
def buscar_juegos(titulo: str) -> list[Juego]:
    """Busca juegos cuyo título contiene el texto indicado.

    Args:
        titulo: Texto que aparece en el título, por ejemplo aventura.
    """
    buscado = normalizar(titulo)
    if not buscado:
        raise ToolError("El texto de búsqueda no puede estar vacío.")
    return [juego for juego in cargar_juegos() if buscado in normalizar(juego.titulo)]


@mcp.tool()
def filtrar_juegos(
    plataforma: str | None = None,
    genero: str | None = None,
    estado: Literal["pendiente", "jugando", "completado"] | None = None,
) -> list[Juego]:
    """Filtra la biblioteca por plataforma, género, estado o una combinación.

    Args:
        plataforma: Plataforma, por ejemplo Steam, Epic Games o PlayStation 5.
        genero: Género, por ejemplo aventura, RPG o estrategia.
        estado: Estado del juego: pendiente, jugando o completado.
    """
    if plataforma is not None and not normalizar(plataforma):
        raise ToolError("La plataforma no puede estar vacía.")
    if genero is not None and not normalizar(genero):
        raise ToolError("El género no puede estar vacío.")

    plataforma_buscada = normalizar(plataforma) if plataforma is not None else None
    genero_buscado = normalizar(genero) if genero is not None else None

    return [
        juego
        for juego in cargar_juegos()
        if (
            plataforma_buscada is None
            or any(plataforma_buscada == normalizar(item) for item in juego.plataformas)
        )
        and (
            genero_buscado is None
            or any(genero_buscado == normalizar(item) for item in juego.generos)
        )
        and (estado is None or juego.estado == estado)
    ]


@mcp.tool()
def resumir_biblioteca() -> ResumenBiblioteca:
    """Resume juegos por plataforma y estado, y suma sus horas jugadas."""
    juegos = cargar_juegos()
    por_estado = {"pendiente": 0, "jugando": 0, "completado": 0}
    por_plataforma: dict[str, dict[str, int]] = {}
    nombres_plataformas: dict[str, str] = {}

    for juego in juegos:
        por_estado[juego.estado] += 1
        plataformas_juego = set()
        for plataforma in juego.plataformas:
            clave = normalizar(plataforma)
            if clave in plataformas_juego:
                continue
            plataformas_juego.add(clave)
            nombre = nombres_plataformas.setdefault(clave, plataforma.strip())
            if nombre not in por_plataforma:
                por_plataforma[nombre] = {"pendiente": 0, "jugando": 0, "completado": 0}
            por_plataforma[nombre][juego.estado] += 1

    return {
        "total_juegos": len(juegos),
        "horas_jugadas": sum(juego.horas_jugadas for juego in juegos),
        "por_estado": por_estado,
        "por_plataforma": por_plataforma,
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
