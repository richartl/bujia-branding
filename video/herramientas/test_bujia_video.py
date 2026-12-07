"""Pruebas de bujia_video.py con clips sintéticos generados con ffmpeg.

Se corren desde la raíz del repo:
    python3 -m unittest video/herramientas/test_bujia_video.py
"""

import contextlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

RUTA_MODULO = Path(__file__).resolve().parent / "bujia_video.py"
spec = importlib.util.spec_from_file_location("bujia_video", RUTA_MODULO)
bv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bv)

MOVIMIENTO = "testsrc=s=540x960:r=30:d=3,rotate=a=t*2:fillcolor=black:ow=iw:oh=ih"


def generar(args):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args], check=True)


def correr(*argv):
    salida, error = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(error):
        codigo = bv.main([str(a) for a in argv])
    return codigo, salida.getvalue(), error.getvalue()


def sondear_salida(ruta):
    info = bv.sondear(ruta)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    audio = [s for s in info["streams"] if s["codec_type"] == "audio"]
    return float(info["format"]["duration"]), video, audio


class BaseClips(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._dir = tempfile.TemporaryDirectory()
        cls.tmp = Path(cls._dir.name)
        cls.clips = cls.tmp / "clips"
        cls.clips.mkdir()
        generar([
            "-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30:d=8",
            "-f", "lavfi", "-i",
            "sine=f=440:r=48000:d=8,volume=enable='between(t,0,1)+between(t,3,4)+between(t,5.5,7)':volume=0",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
            str(cls.clips / "01-hablado.mov"),
        ])
        generar([
            "-f", "lavfi", "-i", MOVIMIENTO,
            "-f", "lavfi", "-i", "color=c=gray:s=540x960:r=30:d=3",
            "-f", "lavfi", "-i", MOVIMIENTO,
            "-filter_complex", "[0][1][2]concat=n=3:v=1:a=0,format=yuv420p",
            "-c:v", "libx264", str(cls.clips / "02-trabajo.mp4"),
        ])
        generar([
            "-f", "lavfi", "-i", "testsrc=s=640x360:r=30:d=4",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.clips / "03-sin-audio.mp4"),
        ])
        cls.analisis_ruta = cls.tmp / "analisis.json"
        codigo, _, error = correr("analizar", cls.clips, "-o", cls.analisis_ruta)
        assert codigo == 0, error
        cls.analisis = json.loads(cls.analisis_ruta.read_text())

    @classmethod
    def tearDownClass(cls):
        cls._dir.cleanup()

    def clip(self, nombre):
        return next(c for c in self.analisis["clips"] if c["nombre"] == nombre)


class PruebasAnalizar(BaseClips):
    def test_orden_y_datos_basicos(self):
        self.assertEqual(
            [c["nombre"] for c in self.analisis["clips"]],
            ["01-hablado.mov", "02-trabajo.mp4", "03-sin-audio.mp4"],
        )
        hablado = self.clip("01-hablado.mov")
        self.assertEqual((hablado["ancho"], hablado["alto"]), (1280, 720))
        self.assertAlmostEqual(hablado["fps"], 30, delta=0.1)
        self.assertTrue(hablado["tiene_audio"])
        self.assertFalse(self.clip("03-sin-audio.mp4")["tiene_audio"])

    def test_detecta_silencios(self):
        tramos = self.clip("01-hablado.mov")["tramos_sonido"]
        self.assertEqual(len(tramos), 3)
        esperado = [(1.0, 3.0), (4.0, 5.5), (7.0, 8.0)]
        for tramo, (de, a) in zip(tramos, esperado):
            self.assertAlmostEqual(tramo["de"], de, delta=0.15)
            self.assertAlmostEqual(tramo["a"], a, delta=0.15)

    def test_clasifica(self):
        self.assertEqual(self.clip("01-hablado.mov")["tipo"], "hablado")
        self.assertEqual(self.clip("02-trabajo.mp4")["tipo"], "trabajo")
        self.assertEqual(self.clip("03-sin-audio.mp4")["tipo"], "trabajo")

    def test_movimiento_ignora_tramo_estatico(self):
        tramos = self.clip("02-trabajo.mp4")["tramos_movimiento"]
        self.assertEqual(len(tramos), 2)
        self.assertLess(tramos[0]["a"], 3.5)
        self.assertGreater(tramos[1]["de"], 5.5)

    def test_transcripcion_opcional_no_falla(self):
        destino = self.tmp / "con-transcripcion.json"
        codigo, _, _ = correr("analizar", self.clips, "-o", destino, "--transcribir")
        self.assertEqual(codigo, 0)
        datos = json.loads(destino.read_text())
        self.assertTrue(datos["transcripcion"]["solicitada"])
        if not datos["transcripcion"]["disponible"]:
            self.assertIn("nota", datos["transcripcion"])

    def test_carpeta_inexistente(self):
        codigo, _, error = correr("analizar", self.tmp / "nada", "-o", self.tmp / "x.json")
        self.assertEqual(codigo, 1)
        self.assertIn("No existe la carpeta", error)


class PruebasProponer(BaseClips):
    def test_respeta_duracion_objetivo(self):
        for objetivo in (60, 12, 7):
            cortes, _ = bv.proponer_cortes(self.analisis, objetivo)
            total = sum((c["a"] - c["de"]) / c["velocidad"] for c in cortes["cortes"])
            total += cortes["cierre"]["segundos"]
            self.assertLessEqual(total, objetivo + 0.05, f"objetivo {objetivo}")
            self.assertGreater(total, 0)

    def test_acelera_el_trabajo_antes_de_quitarlo_todo(self):
        cortes, _ = bv.proponer_cortes(self.analisis, 12)
        trabajo = [c for c in cortes["cortes"] if "trabajo" in c["clip"]]
        self.assertTrue(trabajo)
        self.assertTrue(all(c["velocidad"] > 1 for c in trabajo))

    def test_conserva_orden_y_margen_de_voz(self):
        cortes, _ = bv.proponer_cortes(self.analisis, 60)
        nombres = [Path(c["clip"]).name for c in cortes["cortes"]]
        self.assertEqual(nombres, sorted(nombres))
        primero = cortes["cortes"][0]
        self.assertAlmostEqual(primero["de"], self.clip("01-hablado.mov")["tramos_sonido"][0]["de"] - 0.15, delta=0.01)

    def test_rechaza_mas_de_180(self):
        with self.assertRaises(bv.ErrorBujia):
            bv.proponer_cortes(self.analisis, 181)
        codigo, _, error = correr("proponer", self.analisis_ruta, "-o", self.tmp / "c.json", "--duracion", "200")
        self.assertEqual(codigo, 1)
        self.assertIn("180", error)

    def test_lista_formato_humano(self):
        ruta = self.tmp / "c-lista.json"
        correr("proponer", self.analisis_ruta, "-o", ruta, "--duracion", "60")
        codigo, salida, _ = correr("lista", ruta)
        self.assertEqual(codigo, 0)
        self.assertRegex(salida, r"1\. 01-hablado\.mov — de 00:\d\d(\.\d)? a 00:\d\d(\.\d)? — beat 1 — ")
        self.assertIn("Duración total estimada", salida)


class PruebasArmar(BaseClips):
    def corte(self, nombre, de, a, **extra):
        return {"clip": str(self.clips / nombre), "de": de, "a": a, **extra}

    def cortes_base(self, **extra):
        datos = {
            "duracion_objetivo": 14,
            "cierre": {"logo": bv.LOGO_MAESTRO, "fondo": "#FFF2D5", "segundos": 1.5},
            "cortes": [
                self.corte("01-hablado.mov", 1.0, 3.0, beat=1, nota="frase"),
                self.corte("02-trabajo.mp4", 0.0, 3.0, beat=2, velocidad=1.5, encuadre="arriba"),
                self.corte("03-sin-audio.mp4", 0.0, 4.0, beat=3, velocidad=3.0),
            ],
        }
        datos.update(extra)
        return datos

    def armar(self, datos, nombre="salida.mp4", *extra):
        ruta = self.tmp / f"{nombre}.json"
        ruta.write_text(json.dumps(datos))
        salida = self.tmp / nombre
        antes = set(Path(tempfile.gettempdir()).glob("bujia-video-*"))
        codigo, out, error = correr("armar", ruta, "-o", salida, *extra)
        despues = set(Path(tempfile.gettempdir()).glob("bujia-video-*"))
        return codigo, out, error, salida, despues - antes

    def test_armar_completo(self):
        datos = self.cortes_base()
        codigo, _, error, salida, restos = self.armar(datos)
        self.assertEqual(codigo, 0, error)
        self.assertEqual(restos, set(), "los temporales deben borrarse")
        dur, video, audio = sondear_salida(salida)
        esperado = 2.0 + 3.0 / 1.5 + 4.0 / 3.0 + 1.5
        self.assertAlmostEqual(dur, esperado, delta=0.5)
        self.assertEqual((video["width"], video["height"]), (1080, 1920))
        self.assertEqual(video["pix_fmt"], "yuv420p")
        self.assertEqual(len(audio), 1)
        self.assertEqual(audio[0]["sample_rate"], "48000")
        self.assertEqual(audio[0]["channels"], 2)

    def test_cierre_con_fondo_crema(self):
        _, _, _, salida, _ = self.armar(self.cortes_base(), "cierre-crema.mp4")
        dur, _, _ = sondear_salida(salida)
        crudo = subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-ss", f"{dur - 0.5}", "-i", str(salida),
             "-frames:v", "1", "-vf", "crop=2:2:4:4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            capture_output=True, check=True,
        ).stdout
        for obtenido, esperado in zip(crudo, (0xFF, 0xF2, 0xD5)):
            self.assertAlmostEqual(obtenido, esperado, delta=6)

    def test_musica_y_subtitulos(self):
        musica = self.tmp / "musica.wav"
        generar(["-f", "lavfi", "-i", "sine=f=220:d=2", str(musica)])
        subs = self.tmp / "subs.ass"
        subs.write_text(
            "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, Bold, "
            "Alignment, MarginV\nStyle: Default,Sans,70,&H00D5F2FF,&H00000000,1,2,200\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Text\n"
            "Dialogue: 0,0:00:00.50,0:00:02.00,Default,Hola\n",
            encoding="utf-8",
        )
        datos = self.cortes_base(musica={"archivo": str(musica), "volumen": 0.1}, subtitulos=str(subs))
        codigo, _, error, salida, _ = self.armar(datos, "con-extras.mp4")
        self.assertEqual(codigo, 0, error)
        dur, video, audio = sondear_salida(salida)
        self.assertEqual((video["width"], video["height"]), (1080, 1920))
        self.assertEqual(len(audio), 1)
        self.assertAlmostEqual(dur, 2.0 + 2.0 + 1.333 + 1.5, delta=0.5)

    def test_conservar_temporales(self):
        _, _, _, _, restos = self.armar(self.cortes_base(), "conserva.mp4", "--conservar-temporales")
        self.assertEqual(len(restos), 1)
        import shutil
        shutil.rmtree(restos.pop())

    def test_rechaza_mas_de_180(self):
        largo = self.cortes_base()
        largo["cortes"] = [self.corte("01-hablado.mov", 0, 8, velocidad=0.25) for _ in range(6)]
        codigo, _, error, salida, _ = self.armar(largo, "largo.mp4")
        self.assertEqual(codigo, 1)
        self.assertIn("180", error)
        self.assertFalse(salida.exists())

    def test_rechaza_objetivo_mayor_a_180(self):
        codigo, _, error, _, _ = self.armar(self.cortes_base(duracion_objetivo=240), "objetivo.mp4")
        self.assertEqual(codigo, 1)
        self.assertIn("tope", error)

    def test_rechaza_fondo_fuera_de_paleta(self):
        datos = self.cortes_base()
        datos["cierre"]["fondo"] = "#123456"
        codigo, _, error, salida, _ = self.armar(datos, "fondo.mp4")
        self.assertEqual(codigo, 1)
        self.assertIn("#FFF2D5", error)
        self.assertFalse(salida.exists())

    def test_rechaza_cortes_invalidos(self):
        datos = self.cortes_base()
        datos["cortes"][0]["a"] = 99
        datos["cortes"][1]["clip"] = "no-existe.mp4"
        datos["cortes"][2]["encuadre"] = "diagonal"
        codigo, _, error, _, _ = self.armar(datos, "malo.mp4")
        self.assertEqual(codigo, 1)
        self.assertIn("pasa de la duración del clip", error)
        self.assertIn("no encuentro el clip", error)
        self.assertIn("encuadre", error)

    def test_aviso_salida_dentro_del_repo(self):
        self.assertTrue(bv.dentro_del_repo(bv.RAIZ_REPO / "video" / "x.mp4"))
        self.assertFalse(bv.dentro_del_repo(self.tmp / "x.mp4"))


if __name__ == "__main__":
    unittest.main()
