#!/usr/bin/env python3
"""Pruebas de la historia de venta. No publican ni tocan la red."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import render

EJEMPLO = Path(__file__).resolve().parent / "ejemplo" / "pieza.yaml"
RAIZ = render.raiz_repo()


class Validacion(unittest.TestCase):
    def setUp(self):
        self.marca, _raiz = render.cargar_marca(RAIZ)

    def pieza(self, **cambios):
        spec, base, _ruta = render.cargar_pieza(EJEMPLO)
        spec.update(cambios)
        return spec, base

    def errores(self, spec, base, variante="punk"):
        return render.validar_pieza(spec, base, self.marca, variante)

    def test_ejemplo_valido(self):
        spec, base, _ruta = render.cargar_pieza(EJEMPLO)
        self.assertEqual(self.errores(spec, base), [])

    def test_vendido_se_rechaza(self):
        spec, base = self.pieza(titulo="Bajo vendido")
        texto = " ".join(self.errores(spec, base))
        self.assertIn("vendido", texto)

    def test_segunda_mayuscula(self):
        spec, base = self.pieza(titulo="Bajo Ibanez")
        texto = " ".join(self.errores(spec, base))
        self.assertIn("mayúscula", texto)

    def test_apertura(self):
        spec, base = self.pieza(gancho="¡En venta")
        texto = " ".join(self.errores(spec, base))
        self.assertIn("apertura", texto)

    def test_cierre_si(self):
        spec, base = self.pieza(titulo="Bajo ibanez 5 cuerdas!")
        self.assertEqual(self.errores(spec, base), [])

    def test_nota_un_solo_bloque(self):
        spec, base = self.pieza(nota="Lo vende gustavo\nLo checamos")
        texto = " ".join(self.errores(spec, base))
        self.assertIn("nota", texto)
        self.assertIn("mayúscula", texto)

    def test_sin_precio(self):
        spec, base = self.pieza(precio="")
        texto = " ".join(self.errores(spec, base))
        self.assertIn("precio", texto)

    def test_limpia_sin_detalle(self):
        spec, base = self.pieza()
        del spec["foto_detalle"]
        self.assertTrue(self.errores(spec, base, "punk"))
        self.assertEqual(self.errores(spec, base, "limpia"), [])


class Render(unittest.TestCase):
    def test_punk_y_limpia(self):
        spec, base, _ruta = render.cargar_pieza(EJEMPLO)
        marca, raiz = render.cargar_marca(RAIZ)
        for variante in ("punk", "limpia"):
            im, y, escala, link = render.componer(spec, base, marca, raiz, variante)
            self.assertEqual(im.size, (1080, 1920), variante)
            self.assertEqual(im.mode, "RGB", variante)
            self.assertLessEqual(y, render.STICKER_TOP, variante)
            self.assertEqual(escala, 1.0, variante)
            self.assertTrue(link.startswith("https://"), variante)
            # El gancho amarillo sigue siendo amarillo después del grano.
            amarillos = 0
            crop = im.crop((180, 340, 900, 520))
            for px in crop.get_flattened_data():
                if px[0] > 180 and px[1] > 120 and px[2] < 90:
                    amarillos += 1
            self.assertGreater(amarillos, 200, variante)
            # Debajo de la banda el fondo queda oscuro, libre para el sticker.
            r, g, b = im.getpixel((20, 1800))
            self.assertLess(r + g + b, 80, variante)

    def test_cli_validar(self):
        self.assertEqual(render.main([str(EJEMPLO), "--validar"]), 0)
        with tempfile.TemporaryDirectory() as tmp:
            codigo = render.main([str(EJEMPLO), "-o", tmp])
        self.assertEqual(codigo, 0)


if __name__ == "__main__":
    unittest.main()
