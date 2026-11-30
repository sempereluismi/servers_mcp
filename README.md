# Biblioteca personal de juegos MCP

Servidor MCP local de solo lectura que simula una biblioteca personal de
videojuegos repartidos entre tiendas y plataformas. Los datos son ficticios,
están en `juegos.json` y no requieren cuentas, APIs ni acceso a Internet. El
cliente inicia el servidor localmente y se comunica con él por stdio.

## Preparación

Necesitas [uv](https://docs.astral.sh/uv/getting-started/installation/),
Python 3.13 o superior y, para MCP Inspector, Node.js y npm compatibles con la
[versión actual del Inspector](https://modelcontextprotocol.io/docs/tools/inspector).
Abre esta carpeta en VS Code y ejecuta en la terminal integrada:

```bash
uv --version
uv sync
uv run python --version
```

La última línea debe mostrar Python 3.13 o superior. `uv sync` crea `.venv`
e instala las dependencias; no es necesario activar el entorno.

## Probar con MCP Inspector

Desde esta carpeta ejecuta:

```bash
npx @modelcontextprotocol/inspector uv run python servidor_juegos.py
```

Deja la terminal abierta y abre la URL completa que muestra, incluido el token;
no la compartas. En **Servers**, conecta `Biblioteca de juegos` si hace falta.
En **Tools**, prueba:

1. `listar_juegos`: pulsa **Execute Tool** para ver el catálogo con plataformas,
   géneros, estado y horas jugadas.
2. `buscar_juegos`: escribe `witcher` en `titulo`; debe aparecer
   «The Witcher 3: Wild Hunt».
3. `filtrar_juegos`: escribe `Steam` en `plataforma` y `RPG` en `genero`.
   Puedes añadir `pendiente` en `estado` para combinar los tres filtros.
4. `resumir_biblioteca`: muestra el número de juegos por estado y por
   plataforma y estado, junto con el total de juegos y horas jugadas.

En el resumen, un juego presente en varias plataformas cuenta una vez en cada
una, pero sus horas solo se suman una vez al total.

Los filtros de plataforma, género y título ignoran mayúsculas y tildes. Las
coincidencias de plataforma y género son exactas; la búsqueda de título admite
texto parcial. Cuando se combinan filtros, todos deben coincidir. Las
plataformas son datos informativos del catálogo ficticio: no hay conexión con
Steam, Epic, PlayStation, Xbox, Nintendo ni GOG, y no se consulta ni modifica
ninguna cuenta real.

En **Protocol** puedes mostrar el intercambio MCP. Para terminar, pulsa
`Ctrl+C` en la terminal. Los cambios en `juegos.json` se leen en la siguiente
llamada; si modificas el código, reinicia y vuelve a conectar el servidor.

## Usar con Copilot en VS Code

Abre esta carpeta en VS Code y ejecuta `uv sync`. El archivo `.mcp.json`
registra el servidor `biblioteca_juegos`. Comprueba que aparezca en
**Chat: Open Customizations > MCP Servers** y acepta la solicitud de confianza
si aparece. Si no arranca, cambia el argumento `--directory` de `.` a la ruta
absoluta de esta carpeta y comprueba que VS Code encuentra `uv`.

En un chat de agente, prueba:

> Usa el MCP biblioteca_juegos para buscar en mi catálogo juegos RPG pendientes
> que tenga en Steam. Dime el título, las plataformas y las horas jugadas.

También puedes pedir: «Usa `resumir_biblioteca` para decirme en qué plataforma
tengo más juegos pendientes y cuántas horas llevo jugadas en total».

Aprueba la llamada si se solicita y despliega el resultado para confirmar que
se ha usado el MCP. Los modelos gratuitos pueden tener límites de uso; las
políticas de la organización pueden restringir servidores MCP. El contenido
consultado se envía al proveedor del modelo. Usa solo datos ficticios para la
demostración.

## Datos del catálogo

Cada juego de `juegos.json` tiene:

- `titulo`: nombre del juego.
- `plataformas`: una o más tiendas o plataformas.
- `generos`: géneros asociados.
- `estado`: `pendiente`, `jugando` o `completado`.
- `horas_jugadas`: horas de juego simuladas.

Puedes editar el JSON para personalizar la biblioteca. Los cambios se reflejan
sin reiniciar el servidor, siempre que el JSON siga siendo válido y cada juego
incluya esos campos con valores compatibles.

## Pruebas automatizadas

```bash
uv run python -m unittest -v
```
