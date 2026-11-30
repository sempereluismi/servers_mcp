import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mcp.server.mcpserver.exceptions import ToolError

import servidor_recetas


class RecetasTests(unittest.TestCase):
    def test_busqueda_ignora_mayusculas_y_acentos(self) -> None:
        recetas = servidor_recetas.buscar_por_ingrediente(" CEBOLLA ")
        self.assertIn("Tortilla de patatas", [receta.nombre for receta in recetas])
        self.assertEqual(servidor_recetas.buscar_por_ingrediente("desconocido"), [])
        self.assertEqual(servidor_recetas.normalizar("  LIMÓN "), "limon")
        with self.assertRaises(ToolError):
            servidor_recetas.buscar_por_ingrediente(" ")

    def test_sugerencias_completas_y_parciales(self) -> None:
        resultado = servidor_recetas.sugerir_recetas(["PATATA", "huevo", "cebolla", "aceite"])
        primera = resultado[0]
        self.assertEqual(primera["receta"].nombre, "Tortilla de patatas")
        self.assertTrue(primera["se_puede_preparar"])
        self.assertEqual(primera["ingredientes_faltantes"], [])
        ensalada = next(item for item in resultado if item["receta"].nombre == "Ensalada de tomate")
        self.assertEqual(ensalada["ingredientes_faltantes"], ["tomate", "lechuga"])
        self.assertFalse(ensalada["se_puede_preparar"])
        self.assertEqual(servidor_recetas.sugerir_recetas(["desconocido"]), [])
        for ingredientes in ([], ["huevo", " "]):
            with self.subTest(ingredientes=ingredientes), self.assertRaises(ToolError):
                servidor_recetas.sugerir_recetas(ingredientes)

    def test_datos_invalidos_producen_error(self) -> None:
        with tempfile.TemporaryDirectory() as temporal:
            ruta = Path(temporal) / "recetas.json"
            with patch.object(servidor_recetas, "ARCHIVO_RECETAS", ruta):
                for datos in ("{", '[{"nombre": "Incompleta"}]'):
                    ruta.write_text(datos, encoding="utf-8")
                    with self.subTest(datos=datos), self.assertRaises(ToolError):
                        servidor_recetas.listar_recetas()
                ruta.unlink()
                with self.assertRaises(ToolError):
                    servidor_recetas.listar_recetas()


if __name__ == "__main__":
    unittest.main()
