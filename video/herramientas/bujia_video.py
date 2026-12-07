#!/usr/bin/env python3
"""Herramienta de línea de comandos para armar un video vertical de Bujía.

Subcomandos: analizar, proponer, armar, lista.
Solo biblioteca estándar y los binarios ffmpeg y ffprobe.
La lista de cortes manda: `armar` renderiza exactamente lo que dice `cortes.json`.
"""

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EXTENSIONES = {".mov", ".mp4", ".m4v"}
ANCHO, ALTO, FPS = 1080, 1920, 30
TOPE_SEGUNDOS = 180.0
MARGEN_VOZ = 0.15
MIN_CORTE = 0.3
VELOCIDAD_MAX_PROPUESTA = 4.0
PISO_RELLENO = 0.85
FONDOS_CIERRE = {"#FFF2D5", "#000000"}
ENCUADRES = {"centro", "arriba", "abajo", "izquierda", "derecha"}
LOGO_MAESTRO = "masters/logo/bujia-oval-logo-v1.0.0-red-cream.png"
CIERRE_SEGUNDOS = 1.5
RAIZ_REPO = Path(__file__).resolve().parents[2]


class ErrorBujia(Exception):
    """Error que se muestra al usuario sin traza."""


def ejecutar(args, capturar=True, cwd=None):
    try:
        return subprocess.run(
            args, capture_output=capturar, text=True, cwd=cwd, check=False
        )
    except FileNotFoundError:
        raise ErrorBujia(
            f"No encontré el programa «{args[0]}». Instala ffmpeg y ffprobe "
            "y vuelve a intentar."
        )


def comprobar_binarios():
    faltan = [b for b in ("ffmpeg", "ffprobe") if shutil.which(b) is None]
    if faltan:
        raise ErrorBujia(
            f"Falta instalar: {', '.join(faltan)}. Sin eso no se puede analizar "
            "ni armar el video."
        )


def ffmpeg(args, cwd=None):
    res = ejecutar(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], cwd=cwd)
    if res.returncode != 0:
        raise ErrorBujia(f"ffmpeg falló:\n{res.stderr.strip()[-1500:]}")


def redondear(x):
    return round(float(x), 3)


def formato_tiempo(s):
    minutos, resto = divmod(float(s), 60)
    entero = int(resto)
    texto = f"{int(minutos):02d}:{entero:02d}"
    if resto - entero >= 0.05:
        texto += f".{int(round((resto - entero) * 10)) % 10}"
    return texto


def leer_json(ruta, que):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ErrorBujia(f"No encontré {que}: {ruta}")
    except json.JSONDecodeError as e:
        raise ErrorBujia(f"{que} no es un JSON válido ({ruta}): {e}")


def escribir_json(ruta, datos):
    Path(ruta).write_text(
        json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def resolver_ruta(ruta, base):
    """Ruta absoluta tal cual; relativa: busca en el directorio actual, en `base` y en la raíz del repo."""
    p = Path(ruta).expanduser()
    if p.is_absolute():
        return p
    for carpeta in (Path.cwd(), base, RAIZ_REPO):
        if (carpeta / p).exists():
            return (carpeta / p).resolve()
    return (Path(base) / p).resolve()


# ---------------------------------------------------------------- analizar

def sondear(ruta):
    res = ejecutar([
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(ruta),
    ])
    if res.returncode != 0:
        raise ErrorBujia(f"ffprobe no pudo leer {ruta}: {res.stderr.strip()}")
    return json.loads(res.stdout)


def rotacion_de(stream):
    for dato in stream.get("side_data_list", []):
        if "rotation" in dato:
            return int(round(float(dato["rotation"])))
    valor = stream.get("tags", {}).get("rotate")
    return int(valor) if valor else 0


def fps_de(stream):
    for campo in ("avg_frame_rate", "r_frame_rate"):
        num, _, den = stream.get(campo, "0/1").partition("/")
        try:
            if float(den or 1) and float(num) > 0:
                return round(float(num) / float(den or 1), 2)
        except ValueError:
            pass
    return 0.0


def datos_basicos(ruta):
    info = sondear(ruta)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    if video is None:
        raise ErrorBujia(f"{ruta} no tiene pista de video.")
    rot = rotacion_de(video)
    ancho, alto = int(video["width"]), int(video["height"])
    if abs(rot) % 180 == 90:
        ancho, alto = alto, ancho
    duracion = float(info["format"].get("duration") or video.get("duration") or 0)
    return {
        "duracion": redondear(duracion),
        "ancho": ancho,
        "alto": alto,
        "rotacion": rot,
        "fps": fps_de(video),
        "tiene_audio": any(s["codec_type"] == "audio" for s in info["streams"]),
        "hdr": video.get("color_transfer") in ("arib-std-b67", "smpte2084"),
    }


def invertir_tramos(silencios, duracion):
    tramos, cursor = [], 0.0
    for ini, fin in silencios:
        if ini > cursor:
            tramos.append((cursor, ini))
        cursor = max(cursor, fin)
    if cursor < duracion:
        tramos.append((cursor, duracion))
    return tramos


def detectar_sonido(ruta, duracion, umbral_db, min_silencio):
    res = ejecutar([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(ruta), "-vn",
        "-af", f"silencedetect=noise={umbral_db}dB:d={min_silencio}",
        "-f", "null", "-",
    ])
    if res.returncode != 0:
        raise ErrorBujia(f"No pude analizar el audio de {ruta}: {res.stderr.strip()[-500:]}")
    inicios = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", res.stderr)]
    fines = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", res.stderr)]
    silencios = []
    for i, ini in enumerate(inicios):
        fin = fines[i] if i < len(fines) else duracion
        silencios.append((max(ini, 0.0), min(fin, duracion)))
    return [
        {"de": redondear(a), "a": redondear(b)}
        for a, b in invertir_tramos(silencios, duracion)
        if b - a > 0.05
    ]


def puntajes_movimiento(ruta, fps_muestreo):
    filtro = (
        f"fps={fps_muestreo},scale=160:-2,"
        "select='gte(scene,0)',metadata=print:key=lavfi.scene_score:file=-"
    )
    res = ejecutar([
        "ffmpeg", "-hide_banner", "-nostats", "-loglevel", "error",
        "-i", str(ruta), "-an", "-vf", filtro, "-f", "null", "-",
    ])
    if res.returncode != 0:
        raise ErrorBujia(f"No pude medir el movimiento de {ruta}: {res.stderr.strip()[-500:]}")
    puntajes, tiempo = [], None
    for linea in res.stdout.splitlines():
        m = re.search(r"pts_time:([\d.]+)", linea)
        if m:
            tiempo = float(m.group(1))
        m = re.search(r"lavfi.scene_score=([\d.eE+-]+)", linea)
        if m and tiempo is not None:
            puntajes.append((tiempo, float(m.group(1))))
    return puntajes


def tramos_activos(puntajes, fps_muestreo, umbral, hueco, minimo, duracion):
    paso = 1.0 / fps_muestreo
    grupos, actual = [], None
    for t, p in puntajes:
        if p < umbral:
            continue
        if actual and t - actual["fin"] <= hueco + paso:
            actual["fin"] = t
            actual["valores"].append(p)
        else:
            actual = {"ini": t, "fin": t, "valores": [p]}
            grupos.append(actual)
    tramos = []
    for g in grupos:
        ini = max(g["ini"] - paso, 0.0)
        fin = min(g["fin"] + paso / 2, duracion)
        if fin - ini >= minimo:
            media = sum(g["valores"]) / len(g["valores"])
            tramos.append({"de": redondear(ini), "a": redondear(fin), "intensidad": redondear(media)})
    return tramos


def suma_tramos(tramos):
    return sum(t["a"] - t["de"] for t in tramos)


def clasificar(datos, tramos_sonido, palabras):
    """Heurística: `hablado` si hay voz probable, `trabajo` si no.

    Con transcripción: 3 palabras o más es hablado.
    Sin transcripción: hablado si hay audio y el sonido ocupa entre 20% y 90% del
    clip (la voz deja pausas). Sonido casi continuo (lijadora, taladro) o casi
    ausente es trabajo. Un clip sin audio es trabajo. Corrígelo a mano en el
    JSON si se equivoca.
    """
    if not datos["tiene_audio"]:
        return "trabajo", "sin pista de audio"
    if palabras is not None:
        if len(palabras) >= 3:
            return "hablado", f"la transcripción trae {len(palabras)} palabras"
        return "trabajo", "la transcripción casi no trae palabras"
    ratio = suma_tramos(tramos_sonido) / datos["duracion"] if datos["duracion"] else 0
    if 0.2 <= ratio <= 0.9:
        return "hablado", f"sonido en {ratio:.0%} del clip, con pausas"
    if ratio > 0.9:
        return "trabajo", f"sonido casi continuo ({ratio:.0%}), parece ruido de taller"
    return "trabajo", f"casi sin sonido ({ratio:.0%})"


def cargar_transcriptor():
    try:
        from faster_whisper import WhisperModel
        return "faster_whisper", WhisperModel("base", compute_type="int8")
    except Exception:
        pass
    try:
        import whisper
        return "whisper", whisper.load_model("base")
    except Exception:
        return None, None


def transcribir(motor, modelo, ruta):
    palabras = []
    if motor == "faster_whisper":
        segmentos, _ = modelo.transcribe(str(ruta), language="es", word_timestamps=True)
        for seg in segmentos:
            for w in seg.words or []:
                palabras.append({"palabra": w.word.strip(), "de": redondear(w.start), "a": redondear(w.end)})
    else:
        res = modelo.transcribe(str(ruta), language="es", word_timestamps=True)
        for seg in res["segments"]:
            for w in seg.get("words", []):
                palabras.append({"palabra": w["word"].strip(), "de": redondear(w["start"]), "a": redondear(w["end"])})
    return palabras


def analizar_clip(ruta, args, transcriptor):
    datos = datos_basicos(ruta)
    sonido = (
        detectar_sonido(ruta, datos["duracion"], args.umbral_db, args.min_silencio)
        if datos["tiene_audio"] else []
    )
    puntajes = puntajes_movimiento(ruta, args.fps_movimiento)
    movimiento = tramos_activos(
        puntajes, args.fps_movimiento, args.umbral_movimiento,
        args.hueco_movimiento, args.min_movimiento, datos["duracion"],
    )
    palabras = None
    motor, modelo = transcriptor
    if modelo is not None:
        palabras = transcribir(motor, modelo, ruta) if datos["tiene_audio"] else []
    tipo, motivo = clasificar(datos, sonido, palabras)
    clip = {"archivo": str(Path(ruta).resolve()), "nombre": Path(ruta).name, **datos}
    clip.update({
        "tramos_sonido": sonido,
        "tramos_movimiento": movimiento,
        "tipo": tipo,
        "tipo_motivo": motivo,
    })
    if palabras is not None:
        clip["palabras"] = palabras
    return clip


def cmd_analizar(args):
    carpeta = Path(args.carpeta)
    if not carpeta.is_dir():
        raise ErrorBujia(f"No existe la carpeta de clips: {carpeta}")
    rutas = sorted(
        (p for p in carpeta.iterdir() if p.suffix.lower() in EXTENSIONES and p.is_file()),
        key=lambda p: p.name.lower(),
    )
    if not rutas:
        raise ErrorBujia(f"No hay videos (.mov, .mp4, .m4v) en {carpeta}.")
    transcripcion = {"solicitada": args.transcribir, "disponible": False, "motor": None}
    transcriptor = (None, None)
    if args.transcribir:
        transcriptor = cargar_transcriptor()
        transcripcion["disponible"] = transcriptor[1] is not None
        transcripcion["motor"] = transcriptor[0]
        if transcriptor[1] is None:
            transcripcion["nota"] = (
                "Se pidió transcribir, pero no se pudo importar faster_whisper ni whisper. "
                "El análisis sigue sin palabras."
            )
            print("Aviso: " + transcripcion["nota"], file=sys.stderr)
    clips = []
    for ruta in rutas:
        print(f"Analizando {ruta.name}...", file=sys.stderr)
        clips.append(analizar_clip(ruta, args, transcriptor))
    salida = {
        "version": 1,
        "carpeta": str(carpeta.resolve()),
        "parametros": {
            "umbral_db": args.umbral_db,
            "min_silencio": args.min_silencio,
            "fps_movimiento": args.fps_movimiento,
            "umbral_movimiento": args.umbral_movimiento,
            "hueco_movimiento": args.hueco_movimiento,
            "min_movimiento": args.min_movimiento,
        },
        "transcripcion": transcripcion,
        "clips": clips,
    }
    escribir_json(args.salida, salida)
    for c in clips:
        print(f"  {c['nombre']}: {c['tipo']} ({c['tipo_motivo']}), {c['duracion']} s, {c['ancho']}x{c['alto']}")
    print(f"Análisis escrito en {args.salida}. Si un tipo está mal, cámbialo a mano en el JSON.")


# ---------------------------------------------------------------- proponer

def con_margen(tramos, margen, duracion):
    fusionados = []
    for t in sorted(tramos, key=lambda t: t["de"]):
        ini, fin = max(t["de"] - margen, 0.0), min(t["a"] + margen, duracion)
        if fusionados and ini <= fusionados[-1]["a"]:
            fusionados[-1]["a"] = max(fusionados[-1]["a"], fin)
        else:
            fusionados.append({"de": ini, "a": fin})
    return fusionados


def candidatos_de_clip(clip):
    dur = clip["duracion"]
    if clip["tipo"] == "hablado" and clip.get("tramos_sonido"):
        return [{**t, "intensidad": 0.0} for t in con_margen(clip["tramos_sonido"], MARGEN_VOZ, dur)]
    if clip.get("tramos_movimiento"):
        return [dict(t) for t in clip["tramos_movimiento"]]
    return [{"de": 0.0, "a": dur, "intensidad": 0.0}]


def construir_cortes(clips):
    cortes = []
    for i, clip in enumerate(clips, start=1):
        for t in candidatos_de_clip(clip):
            cortes.append({
                "clip": clip["archivo"], "tipo": clip["tipo"], "beat": i,
                "de": t["de"], "a": t["a"], "intensidad": t.get("intensidad", 0.0),
                "velocidad": 1.0,
            })
    return cortes


def duracion_salida(corte):
    return (corte["a"] - corte["de"]) / corte["velocidad"]


def total_salida(cortes):
    return sum(duracion_salida(c) for c in cortes)


def quitar_tramos_flojos(cortes, presupuesto):
    """Paso 1: mientras sobre, quita el tramo de trabajo con menos movimiento (empate: el último).
    Cada clip de trabajo conserva al menos su mejor tramo. No quita un tramo si el total
    quedaría por debajo de 85% del presupuesto: en ese caso se acelera en el paso 2."""
    while total_salida(cortes) > presupuesto:
        por_clip = {}
        for c in cortes:
            if c["tipo"] == "trabajo":
                por_clip.setdefault((c["clip"], c["beat"]), []).append(c)
        quitables = [c for lista in por_clip.values() if len(lista) > 1 for c in lista]
        if not quitables:
            return
        peor = min(reversed(quitables), key=lambda c: c["intensidad"])
        if total_salida(cortes) - duracion_salida(peor) < presupuesto * PISO_RELLENO:
            return
        cortes.remove(peor)


def acelerar_trabajo(cortes, presupuesto):
    """Paso 2: un mismo factor de velocidad (múltiplo de 0.05, tope 4x) para todo el trabajo."""
    trabajo = [c for c in cortes if c["tipo"] == "trabajo"]
    if not trabajo or total_salida(cortes) <= presupuesto:
        return
    habla = sum(duracion_salida(c) for c in cortes if c["tipo"] != "trabajo")
    disponible = presupuesto - habla
    t_trabajo = sum(duracion_salida(c) for c in trabajo)
    factor = VELOCIDAD_MAX_PROPUESTA if disponible <= 0 else math.ceil(t_trabajo / disponible * 20) / 20
    factor = min(max(factor, 1.0), VELOCIDAD_MAX_PROPUESTA)
    for c in trabajo:
        c["velocidad"] = factor


def recortar_proporcional(cortes, presupuesto):
    """Paso 3: cada corte conserva la misma fracción de su duración, quitada del final."""
    total = total_salida(cortes)
    if total <= presupuesto:
        return False
    factor = presupuesto / total
    for c in cortes:
        nuevo = math.floor((c["a"] - c["de"]) * factor * 100) / 100
        c["a"] = round(c["de"] + nuevo, 3)
    cortes[:] = [c for c in cortes if duracion_salida(c) >= MIN_CORTE]
    return True


def anotar(cortes, clips):
    por_archivo = {c["archivo"]: c for c in clips}
    for c in cortes:
        clip = por_archivo[c["clip"]]
        palabras = [
            p["palabra"] for p in clip.get("palabras", [])
            if p["de"] >= c["de"] - 0.05 and p["a"] <= c["a"] + 0.05
        ]
        if palabras:
            c["nota"] = "dice: " + " ".join(palabras[:12])
        elif c["tipo"] == "hablado":
            c["nota"] = "tramo con voz"
        else:
            c["nota"] = "tramo con movimiento"
        c["silenciar"] = c["velocidad"] > 2
        c["encuadre"] = "centro"
        for campo in ("de", "a"):
            c[campo] = redondear(c[campo])


def proponer_cortes(analisis, duracion, cierre_segundos=CIERRE_SEGUNDOS):
    if duracion > TOPE_SEGUNDOS:
        raise ErrorBujia(f"La duración máxima son {int(TOPE_SEGUNDOS)} segundos; pediste {duracion:g}.")
    if duracion <= 0:
        raise ErrorBujia("La duración objetivo debe ser mayor que cero.")
    presupuesto = duracion - cierre_segundos
    if presupuesto <= 0:
        raise ErrorBujia(f"La duración objetivo no alcanza ni para el cierre de {cierre_segundos} s.")
    clips = sorted(analisis["clips"], key=lambda c: c["nombre"].lower())
    cortes = construir_cortes(clips)
    avisos = []
    quitar_tramos_flojos(cortes, presupuesto)
    acelerar_trabajo(cortes, presupuesto)
    if recortar_proporcional(cortes, presupuesto):
        avisos.append(
            "Hubo que recortar de forma proporcional el final de cada corte: revisa que "
            "no se haya cortado una frase a medias."
        )
    anotar(cortes, clips)
    if any(c["velocidad"] > 1 for c in cortes):
        avisos.append("Hay cortes de trabajo acelerados (velocidad > 1); los de más de 2x van sin audio.")
    if not cortes:
        raise ErrorBujia("No quedó ningún corte. Revisa el análisis o sube la duración objetivo.")
    for c in cortes:
        del c["tipo"], c["intensidad"]
    total = total_salida(cortes) + cierre_segundos
    if total < duracion * 0.9:
        avisos.append(
            f"El borrador dura {total:.1f} s, menos que el objetivo de {duracion:g} s. "
            "Hay material de sobra descartado o no hay más clips."
        )
    return {
        "duracion_objetivo": duracion,
        "cierre": {"logo": LOGO_MAESTRO, "fondo": "#FFF2D5", "segundos": cierre_segundos},
        "cortes": cortes,
    }, avisos


def cmd_proponer(args):
    analisis = leer_json(args.analisis, "el análisis")
    if "clips" not in analisis:
        raise ErrorBujia("El archivo no parece un análisis de este programa (falta «clips»).")
    cortes, avisos = proponer_cortes(analisis, args.duracion)
    escribir_json(args.salida, cortes)
    for a in avisos:
        print("Aviso: " + a, file=sys.stderr)
    imprimir_lista(cortes)
    print(f"Borrador escrito en {args.salida}. Revísalo y ajústalo: la lista manda.")


# ---------------------------------------------------------------- validar

def es_numero(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def validar_cierre(cierre, base, errores):
    if not isinstance(cierre, dict):
        errores.append("Falta «cierre» (logo, fondo, segundos). El video cierra con el logo del taller.")
        return
    fondo = str(cierre.get("fondo", "")).upper()
    if fondo not in FONDOS_CIERRE:
        errores.append(
            f"«cierre.fondo» es {cierre.get('fondo')!r}. Solo se permite #FFF2D5 (crema) o #000000 (negro)."
        )
    seg = cierre.get("segundos")
    if not es_numero(seg) or not 0 < seg <= 10:
        errores.append("«cierre.segundos» debe ser un número mayor que 0 y de máximo 10.")
    logo = cierre.get("logo")
    if not isinstance(logo, str) or not resolver_ruta(logo, base).is_file():
        errores.append(f"No encuentro el logo del cierre: {logo!r}.")


def validar_corte(i, corte, base, errores, duraciones):
    pref = f"Corte {i}:"
    if not isinstance(corte, dict):
        errores.append(f"{pref} debe ser un objeto con clip, de y a.")
        return 0.0
    ruta = corte.get("clip")
    de, a = corte.get("de"), corte.get("a")
    vel = corte.get("velocidad", 1.0)
    if not isinstance(ruta, str) or not resolver_ruta(ruta, base).is_file():
        errores.append(f"{pref} no encuentro el clip {ruta!r}.")
        ruta = None
    if not es_numero(de) or not es_numero(a) or de < 0 or a <= de:
        errores.append(f"{pref} «de» y «a» deben ser segundos, con 0 <= de < a.")
        return 0.0
    if ruta:
        clave = str(resolver_ruta(ruta, base))
        if clave not in duraciones:
            duraciones[clave] = datos_basicos(clave)["duracion"]
        if a > duraciones[clave] + 0.1:
            errores.append(f"{pref} «a» ({a:g}) pasa de la duración del clip ({duraciones[clave]:g} s).")
    if not es_numero(vel) or not 0.25 <= vel <= 8:
        errores.append(f"{pref} «velocidad» debe estar entre 0.25 y 8.")
        return 0.0
    if corte.get("encuadre", "centro") not in ENCUADRES:
        errores.append(f"{pref} «encuadre» debe ser uno de: {', '.join(sorted(ENCUADRES))}.")
    if not isinstance(corte.get("silenciar", False), bool):
        errores.append(f"{pref} «silenciar» debe ser true o false.")
    if "beat" in corte and not isinstance(corte["beat"], int):
        errores.append(f"{pref} «beat» debe ser un número entero.")
    return (a - de) / vel


def validar_opcionales(cortes, base, errores):
    musica = cortes.get("musica")
    if musica is not None:
        if not isinstance(musica, dict) or not isinstance(musica.get("archivo"), str) \
                or not resolver_ruta(musica["archivo"], base).is_file():
            errores.append("«musica.archivo» no existe o falta.")
        vol = (musica or {}).get("volumen", 0.12)
        if not es_numero(vol) or not 0 <= vol <= 1:
            errores.append("«musica.volumen» debe estar entre 0 y 1.")
    subs = cortes.get("subtitulos")
    if subs is not None:
        if not isinstance(subs, str) or not resolver_ruta(subs, base).is_file():
            errores.append(f"No encuentro el archivo de subtítulos: {subs!r}.")
        elif not subs.lower().endswith(".ass"):
            errores.append("Los subtítulos deben ser un archivo .ass.")


def validar_cortes(cortes, base):
    """Devuelve (errores, duración estimada). Lista vacía de errores = válido."""
    errores = []
    if not isinstance(cortes, dict):
        return ["El archivo de cortes debe ser un objeto JSON."], 0.0
    objetivo = cortes.get("duracion_objetivo")
    if not es_numero(objetivo) or objetivo <= 0:
        errores.append("«duracion_objetivo» debe ser un número de segundos mayor que 0.")
    elif objetivo > TOPE_SEGUNDOS:
        errores.append(f"«duracion_objetivo» ({objetivo:g} s) pasa del tope de {int(TOPE_SEGUNDOS)} s.")
    lista = cortes.get("cortes")
    if not isinstance(lista, list) or not lista:
        errores.append("«cortes» debe ser una lista con al menos un corte.")
        lista = []
    validar_cierre(cortes.get("cierre"), base, errores)
    validar_opcionales(cortes, base, errores)
    duraciones, total = {}, 0.0
    for i, corte in enumerate(lista, start=1):
        total += validar_corte(i, corte, base, errores, duraciones)
    cierre = cortes.get("cierre")
    if isinstance(cierre, dict) and es_numero(cierre.get("segundos")):
        total += cierre["segundos"]
    if total > TOPE_SEGUNDOS:
        errores.append(f"La duración estimada ({total:.1f} s) pasa del tope de {int(TOPE_SEGUNDOS)} s.")
    return errores, total


# ---------------------------------------------------------------- lista

def linea_de_corte(i, corte):
    partes = [
        f"{i}. {Path(corte['clip']).name}",
        f"de {formato_tiempo(corte['de'])} a {formato_tiempo(corte['a'])}",
    ]
    if "beat" in corte:
        partes.append(f"beat {corte['beat']}")
    nota = corte.get("nota", "")
    vel = corte.get("velocidad", 1.0)
    if vel != 1:
        nota = (nota + ", " if nota else "") + f"velocidad {vel:g}x"
    if corte.get("silenciar") or vel > 2:
        nota = (nota + ", " if nota else "") + "sin audio"
    if nota:
        partes.append(nota)
    return " — ".join(partes)


def imprimir_lista(cortes):
    total = 0.0
    for i, corte in enumerate(cortes["cortes"], start=1):
        print(linea_de_corte(i, corte))
        total += (corte["a"] - corte["de"]) / corte.get("velocidad", 1.0)
    cierre = cortes.get("cierre", {}).get("segundos", 0)
    print(
        f"Duración total estimada: {total + cierre:.1f} s "
        f"(cortes {total:.1f} s + cierre {cierre:g} s). "
        f"Objetivo: {cortes.get('duracion_objetivo', '?')} s."
    )


def cmd_lista(args):
    cortes = leer_json(args.cortes, "la lista de cortes")
    if not isinstance(cortes.get("cortes"), list):
        raise ErrorBujia("El archivo no tiene la lista «cortes».")
    imprimir_lista(cortes)


# ---------------------------------------------------------------- armar

def filtro_encuadre(encuadre):
    x = {"izquierda": "0", "derecha": f"iw-{ANCHO}"}.get(encuadre, f"(iw-{ANCHO})/2")
    y = {"arriba": "0", "abajo": f"ih-{ALTO}"}.get(encuadre, f"(ih-{ALTO})/2")
    return f"crop={ANCHO}:{ALTO}:{x}:{y}"


def filtro_video(corte):
    vel = corte.get("velocidad", 1.0)
    cadena = [
        f"scale={ANCHO}:{ALTO}:force_original_aspect_ratio=increase",
        filtro_encuadre(corte.get("encuadre", "centro")),
        "setsar=1",
    ]
    if vel != 1:
        cadena.append(f"setpts=PTS/{vel}")
    cadena += [f"fps={FPS}", "format=yuv420p"]
    return ",".join(cadena)


def filtro_audio(corte):
    vel = corte.get("velocidad", 1.0)
    cadena = []
    if vel != 1:
        cadena.append(f"atempo={vel}")
    cadena += ["aresample=48000", "aformat=channel_layouts=stereo", "apad"]
    return ",".join(cadena)


CODEC_VIDEO = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS)]
CODEC_AUDIO = ["-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]
SILENCIO = ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]


def renderizar_corte(corte, clip, salida, tiene_audio):
    vel = corte.get("velocidad", 1.0)
    dur_origen = corte["a"] - corte["de"]
    dur_salida = dur_origen / vel
    con_voz = tiene_audio and not corte.get("silenciar", False) and vel <= 2
    entradas = ["-ss", f"{corte['de']}", "-t", f"{dur_origen}", "-i", str(clip)]
    mapa_audio = "0:a:0"
    if not con_voz:
        entradas += SILENCIO
        mapa_audio = "1:a:0"
    ffmpeg([
        *entradas,
        "-vf", filtro_video(corte),
        "-af", filtro_audio({"velocidad": vel if con_voz else 1.0}),
        "-map", "0:v:0", "-map", mapa_audio,
        *CODEC_VIDEO, *CODEC_AUDIO, "-t", f"{dur_salida:.3f}", str(salida),
    ])


def renderizar_cierre(cierre, logo, salida):
    fondo = "0x" + cierre["fondo"].lstrip("#").upper()
    seg = cierre["segundos"]
    grafo = (
        f"[1:v]scale={ANCHO}:{ALTO}:force_original_aspect_ratio=decrease,format=rgba[l];"
        f"[0:v][l]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]"
    )
    ffmpeg([
        "-f", "lavfi", "-i", f"color=c={fondo}:s={ANCHO}x{ALTO}:r={FPS}:d={seg}",
        "-loop", "1", "-framerate", str(FPS), "-i", str(logo),
        *SILENCIO,
        "-filter_complex", grafo,
        "-map", "[v]", "-map", "2:a:0",
        *CODEC_VIDEO, *CODEC_AUDIO, "-t", f"{seg}", str(salida),
    ])


def mezclar_final(lista, cortes, base, tmp, salida):
    """Una sola pasada de re-encode: concat, música por debajo y subtítulos quemados."""
    entradas = ["-f", "concat", "-safe", "0", "-i", str(lista)]
    musica = cortes.get("musica")
    grafo, vf = [], None
    subs = cortes.get("subtitulos")
    if subs:
        copia = tmp / "subtitulos.ass"
        shutil.copy(resolver_ruta(subs, base), copia)
        vf = "ass=subtitulos.ass"
    if musica:
        vol = musica.get("volumen", 0.12)
        entradas += ["-stream_loop", "-1", "-i", str(resolver_ruta(musica["archivo"], base))]
        grafo.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol}[m]")
        grafo.append("[0:a][m]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]")
    args = [*entradas]
    if grafo:
        if vf:
            grafo.append(f"[0:v]{vf}[v]")
        args += ["-filter_complex", ";".join(grafo), "-map", "[v]" if vf else "0:v:0", "-map", "[a]"]
    elif vf:
        args += ["-vf", vf]
    ffmpeg([*args, *CODEC_VIDEO, *CODEC_AUDIO, "-movflags", "+faststart", str(salida)], cwd=tmp)


def dentro_del_repo(ruta):
    try:
        Path(ruta).resolve().relative_to(RAIZ_REPO)
        return True
    except ValueError:
        return False


def verificar_salida(ruta, objetivo):
    """Devuelve True si la salida es aceptable (no supera el tope)."""
    info = sondear(ruta)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    audio = any(s["codec_type"] == "audio" for s in info["streams"])
    dur = float(info["format"]["duration"])
    print(f"Salida: {ruta}")
    print(f"  Duración real: {dur:.2f} s")
    print(f"  Resolución: {video['width']}x{video['height']}")
    print(f"  Audio: {'sí' if audio else 'no'}")
    if dur > TOPE_SEGUNDOS:
        print(f"Error: el video dura {dur:.1f} s y el tope son {int(TOPE_SEGUNDOS)} s.", file=sys.stderr)
        return False
    if (video["width"], video["height"]) != (ANCHO, ALTO):
        print(f"Error: la resolución no es {ANCHO}x{ALTO}.", file=sys.stderr)
        return False
    if abs(dur - objetivo) > objetivo * 0.10:
        print(
            f"Aviso: la duración real ({dur:.1f} s) difiere más de 10% del objetivo ({objetivo:g} s).",
            file=sys.stderr,
        )
    return True


def cmd_armar(args):
    ruta_cortes = Path(args.cortes)
    cortes = leer_json(ruta_cortes, "la lista de cortes")
    base = ruta_cortes.resolve().parent
    errores, estimada = validar_cortes(cortes, base)
    if errores:
        raise ErrorBujia("La lista de cortes tiene problemas:\n" + "\n".join(f"  - {e}" for e in errores))
    salida = Path(args.salida)
    if dentro_del_repo(salida):
        print(
            "Aviso: la salida queda dentro del repositorio. El mp4 no se commitea: "
            "mejor escríbelo en /tmp o en otra carpeta fuera del repo.",
            file=sys.stderr,
        )
    salida.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="bujia-video-"))
    try:
        piezas = []
        for i, corte in enumerate(cortes["cortes"], start=1):
            clip = resolver_ruta(corte["clip"], base)
            print(f"Corte {i}/{len(cortes['cortes'])}: {clip.name}", file=sys.stderr)
            pieza = tmp / f"corte-{i:03d}.mp4"
            renderizar_corte(corte, clip, pieza, datos_basicos(clip)["tiene_audio"])
            piezas.append(pieza)
        cierre = cortes["cierre"]
        pieza = tmp / "cierre.mp4"
        renderizar_cierre(cierre, resolver_ruta(cierre["logo"], base), pieza)
        piezas.append(pieza)
        lista = tmp / "lista.txt"
        lista.write_text("".join(f"file '{p.name}'\n" for p in piezas), encoding="utf-8")
        print("Uniendo y mezclando...", file=sys.stderr)
        mezclar_final(lista, cortes, base, tmp, salida.resolve())
    finally:
        if args.conservar_temporales:
            print(f"Temporales conservados en {tmp}", file=sys.stderr)
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    if not verificar_salida(salida, cortes["duracion_objetivo"]):
        return 1
    return 0


# ---------------------------------------------------------------- CLI

def crear_parser():
    p = argparse.ArgumentParser(
        prog="bujia_video.py",
        description="Analiza clips de iPhone, propone una lista de cortes y arma un video vertical de 1080x1920.",
    )
    sub = p.add_subparsers(dest="comando", required=True)

    a = sub.add_parser("analizar", help="Analiza una carpeta de clips y escribe un JSON.")
    a.add_argument("carpeta")
    a.add_argument("-o", "--salida", required=True, help="JSON de análisis.")
    a.add_argument("--umbral-db", type=float, default=-35.0, help="Umbral de silencio en dB (-35).")
    a.add_argument("--min-silencio", type=float, default=0.4, help="Segundos mínimos de silencio (0.4).")
    a.add_argument("--fps-movimiento", type=float, default=5.0, help="Cuadros por segundo para medir movimiento (5).")
    a.add_argument("--umbral-movimiento", type=float, default=0.02, help="Puntaje de escena que cuenta como movimiento (0.02).")
    a.add_argument("--hueco-movimiento", type=float, default=0.6, help="Pausa en segundos que no parte un tramo activo (0.6).")
    a.add_argument("--min-movimiento", type=float, default=0.6, help="Duración mínima de un tramo activo (0.6).")
    a.add_argument("--transcribir", action="store_true", help="Transcribe con faster_whisper o whisper si están instalados.")
    a.set_defaults(func=cmd_analizar)

    r = sub.add_parser("proponer", help="Propone un borrador de cortes que cabe en la duración.")
    r.add_argument("analisis")
    r.add_argument("-o", "--salida", required=True, help="JSON de cortes.")
    r.add_argument("--duracion", type=float, default=60.0, help="Duración objetivo en segundos (60, máximo 180).")
    r.set_defaults(func=cmd_proponer)

    m = sub.add_parser("armar", help="Renderiza exactamente la lista de cortes.")
    m.add_argument("cortes")
    m.add_argument("-o", "--salida", required=True, help="Archivo mp4 de salida.")
    m.add_argument("--conservar-temporales", action="store_true", help="No borra los intermedios.")
    m.set_defaults(func=cmd_armar)

    li = sub.add_parser("lista", help="Imprime la lista de cortes en formato humano.")
    li.add_argument("cortes")
    li.set_defaults(func=cmd_lista)
    return p


def main(argv=None):
    args = crear_parser().parse_args(argv)
    try:
        if args.comando in ("analizar", "armar"):
            comprobar_binarios()
        resultado = args.func(args)
    except ErrorBujia as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return resultado or 0


if __name__ == "__main__":
    sys.exit(main())
