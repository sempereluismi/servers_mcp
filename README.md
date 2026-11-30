# Recetario MCP

Servidor MCP local de solo lectura para explorar y sugerir recetas. MCP
Inspector permite probarlo sin un LLM; VS Code con Copilot permite usarlo
desde un chat. El cliente inicia el servidor y se comunica con él por stdio.

## Preparación

Necesitas [uv](https://docs.astral.sh/uv/getting-started/installation/),
Python 3.13 o superior y, para Inspector, Node.js y npm compatibles con la
[versión actual de Inspector](https://modelcontextprotocol.io/docs/tools/inspector).
Desde la carpeta del proyecto:

```bash
uv --version
uv sync
uv run python --version
```

La última línea debe mostrar Python 3.13 o superior. `uv sync` crea `.venv`
e instala las dependencias; no es necesario activar el entorno. La primera
instalación puede necesitar conexión a internet.

Los datos están en `recetas.json`: cada receta tiene nombre, ingredientes y
pasos. Se leen de nuevo en cada llamada, por lo que puedes editar el archivo
sin reiniciar el servidor. Son datos de ejemplo, no recomendaciones médicas ni
indicaciones de seguridad alimentaria.

## Probar con Inspector

Desde esta carpeta ejecuta:

```bash
npx @modelcontextprotocol/inspector uv run python servidor_recetas.py
```

La primera vez `npx` puede solicitar confirmación para descargar Inspector.
Deja la terminal abierta y abre la URL completa que muestra, incluido el token;
no la compartas. En **Servers**, conecta el servidor si es necesario. Abre
**Tools** y prueba:

1. `listar_recetas`: pulsa **Execute Tool** para ver nombres, ingredientes y
   pasos.
2. `buscar_por_ingrediente`: escribe `tomate` en `ingrediente` y ejecuta la
   herramienta. Entre los resultados aparecen «Ensalada de tomate» y «Pasta
   con tomate».
3. `sugerir_recetas`: introduce en `ingredientes` la lista
   `["patata", "huevo", "cebolla", "aceite"]` y ejecuta la herramienta.
   La tortilla aparece con `se_puede_preparar: true` y sin ingredientes
   faltantes; otras recetas indican lo que falta.

Los nombres se comparan completos, sin distinguir mayúsculas ni tildes; no se
infieren sinónimos ni plurales. Las sugerencias solo incluyen recetas con al
menos un ingrediente disponible y se ordenan por cantidad de ingredientes
faltantes. Una búsqueda sin coincidencias devuelve una lista vacía. Una lista
de ingredientes vacía o con nombres vacíos produce un error.

En **Protocol** puedes mostrar el intercambio MCP. Para terminar, pulsa
`Ctrl+C` en la terminal. Si modificas código de las herramientas, reinicia y
vuelve a conectar el servidor.

## Usar con Copilot en VS Code

Abre esta carpeta en VS Code, ejecuta `uv sync` y selecciona Copilot como
destino de la sesión. `.mcp.json` registra el servidor `recetas`; comprueba
su disponibilidad en **Chat: Open Customizations > MCP Servers** y acepta la
solicitud de confianza. Si no arranca, cambia el argumento `--directory` de
`.` a la ruta absoluta de esta carpeta y comprueba que VS Code encuentra `uv`.

En un chat de agente, prueba:

> Usa la herramienta `sugerir_recetas` del MCP recetas. Tengo patata, huevo,
> cebolla y aceite. Dime qué puedo cocinar y qué ingredientes me faltan.

Aprueba la llamada si se solicita y despliega su resultado para confirmar que
se ha usado el MCP. Copilot Free tiene límites de uso; las políticas de la
organización pueden restringir los servidores MCP. Los resultados enviados al
chat pueden llegar al proveedor del modelo.

## Si algo falla

- **El servidor no arranca:** comprueba `uv --version`, `uv run python
  --version` y `uv sync`. En VS Code, si no encuentra `uv`, usa su ruta
  absoluta como `command` en `.mcp.json`.
- **Inspector no abre o no conecta:** comprueba la versión de Node.js y usa la
  URL completa que aparece en la terminal. Revisa **Console** para los errores
  del servidor.
- **No aparece en VS Code:** comprueba que abriste la carpeta correcta y que
  Copilot permite MCP en tu cuenta y organización. Consulta
  [cómo gestionar servidores MCP](https://code.visualstudio.com/docs/agents/run/manage-mcp-servers).
- **La herramienta devuelve un error:** revisa que `recetas.json` exista y
  contenga JSON válido con los campos necesarios.

El servidor usa stdout para el protocolo MCP. Al modificarlo, no uses `print`
para mensajes de diagnóstico: usa `logging`, que escribe en stderr.

## Pruebas automatizadas

```bash
uv run python -m unittest -v
```
