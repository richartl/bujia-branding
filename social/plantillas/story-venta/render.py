#!/usr/bin/env python3
"""Historia de Instagram 1080×1920 para un artículo en venta.

Lee un YAML por artículo y compone la variante punk (por defecto) o la limpia.
Los colores, el logo, las fuentes y el WhatsApp salen de brand.yaml.
No genera fotos ni dibuja el enlace: el sticker y la música se agregan en Instagram.
"""

import argparse
import io
import random
import re
import sys
from pathlib import Path

import yaml
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1080, 1920
SAFE_TOP = 250
SAFE_BOTTOM = 1620  # 1920 - 300
PANEL_TOP = 1320
STICKER_TOP = 1572
ANCHO_TEXTO = W - 80

VARIANTES = ("punk", "limpia")
ENFOQUES = {
    "centro": (0.5, 0.5),
    "arriba": (0.5, 0.28),
    "abajo": (0.5, 0.72),
    "izquierda": (0.22, 0.5),
    "derecha": (0.78, 0.5),
}
CAMPOS = {
    "variante",
    "gancho",
    "titulo",
    "especificaciones",
    "precio",
    "nota",
    "texto_enlace",
    "whatsapp",
    "link",
    "foto_principal",
    "foto_detalle",
    "foto_fondo",
    "desenfoque_fondo",
}
EXTENSIONES = {".jpg", ".jpeg", ".png", ".webp"}
RE_EXENTOS = re.compile(r"https?://\S+|www\.\S+|@[\w.]+")
RE_VENDIDO = re.compile(r"vendid|vendi[oó]", re.IGNORECASE)
RE_URL = re.compile(r"https?://\S+\Z")

_FUENTES = {}


class ErrorPlantilla(Exception):
    """Error que se muestra sin traza."""


def raiz_repo(desde=None):
    d = Path(desde or __file__).resolve()
    if d.is_file():
        d = d.parent
    for _ in range(8):
        if (d / "brand.yaml").is_file():
            return d
        if d.parent == d:
            break
        d = d.parent
    raise ErrorPlantilla("No encontré brand.yaml subiendo desde el script.")


def cargar_marca(raiz=None):
    raiz = Path(raiz) if raiz else raiz_repo()
    ruta = raiz / "brand.yaml"
    try:
        marca = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise ErrorPlantilla(f"No pude leer {ruta}: {e}") from e
    if not isinstance(marca, dict):
        raise ErrorPlantilla(f"{ruta} no es un bloque YAML.")
    return marca, raiz


def hex_a_rgb(valor, nombre):
    texto = str(valor).strip().lstrip("#")
    if len(texto) != 6 or any(c not in "0123456789abcdefABCDEF" for c in texto):
        raise ErrorPlantilla(f"Color inválido en brand.yaml ({nombre}): {valor}")
    return tuple(int(texto[i : i + 2], 16) for i in (0, 2, 4))


def colores_de(marca):
    try:
        base = marca["paleta"]["base"]
        return {
            "negro": hex_a_rgb(base["fondo"], "paleta.base.fondo"),
            "crema": hex_a_rgb(base["texto"], "paleta.base.texto"),
            "coral": hex_a_rgb(base["acento_principal"], "paleta.base.acento_principal"),
            "amarillo": hex_a_rgb(base["acento_secundario"], "paleta.base.acento_secundario"),
        }
    except (KeyError, TypeError) as e:
        raise ErrorPlantilla(f"A brand.yaml le falta un color de la paleta base: {e}") from e


def comprobar_formato(marca):
    try:
        fmt = marca["formatos"]["story_instagram"]
        ancho, alto = int(fmt["ancho"]), int(fmt["alto"])
    except (KeyError, TypeError, ValueError) as e:
        raise ErrorPlantilla(
            "Falta formatos.story_instagram en brand.yaml (ancho 1080, alto 1920)."
        ) from e
    if (ancho, alto) != (W, H):
        raise ErrorPlantilla(
            f"Esta plantilla compone a {W}×{H}. "
            f"formatos.story_instagram dice {ancho}×{alto}."
        )


def slug_familia(nombre):
    return str(nombre).strip().lower().replace(" ", "-")


def ruta_fuente(raiz, familia, peso):
    nombre = f"{slug_familia(familia)}-latin-{peso}-normal.woff2"
    ruta = raiz / "identity" / "fonts" / nombre
    if not ruta.is_file():
        raise ErrorPlantilla(
            f"Falta la fuente {familia} {peso} en identity/fonts/ ({nombre})."
        )
    return ruta


def bytes_ttf(ruta):
    clave = str(ruta)
    if clave not in _FUENTES:
        tt = TTFont(ruta)
        cmap = tt.getBestCmap() or {}
        faltan = [c for c in "áéíóúüñÁÉÍÓÚÜÑ" if ord(c) not in cmap]
        if faltan:
            raise ErrorPlantilla(
                f"La fuente {ruta.name} no tiene estos glifos: {''.join(faltan)}."
            )
        tt.flavor = None
        buf = io.BytesIO()
        tt.save(buf)
        _FUENTES[clave] = buf.getvalue()
    return _FUENTES[clave]


def fuente(raiz, familia, peso, tamano):
    data = io.BytesIO(bytes_ttf(ruta_fuente(raiz, familia, peso)))
    return ImageFont.truetype(data, tamano)


def fuentes_marca(marca, raiz):
    try:
        t = marca["tipografia"]
        return {
            "titular": (t["titular"]["familia"], t["titular"]["peso"]),
            "gestual": (t["gestual"]["familia"], t["gestual"]["peso"]),
            "datos": (t["datos"]["familia"], t["datos"]["pesos"][0]),
            "datos-bold": (t["datos"]["familia"], t["datos"]["pesos"][1]),
        }
    except (KeyError, TypeError, IndexError) as e:
        raise ErrorPlantilla(f"A brand.yaml le falta la tipografía: {e}") from e


def logo_rgba(marca, raiz, ancho):
    try:
        rel = marca["logo"]["archivo"]
    except (KeyError, TypeError) as e:
        raise ErrorPlantilla("Falta logo.archivo en brand.yaml.") from e
    ruta = raiz / rel
    if not ruta.is_file():
        raise ErrorPlantilla(f"No existe el logo {rel}.")
    im = Image.open(ruta).convert("RGBA")
    bbox = im.split()[-1].getbbox()
    if bbox is None:
        raise ErrorPlantilla(f"El logo {rel} no tiene pixeles visibles.")
    pad = 8
    recorte = (
        max(0, bbox[0] - pad),
        max(0, bbox[1] - pad),
        min(im.width, bbox[2] + pad),
        min(im.height, bbox[3] + pad),
    )
    im = im.crop(recorte)
    alto = max(1, int(im.height * (ancho / im.width)))
    return im.resize((ancho, alto), Image.Resampling.LANCZOS)


def como_texto(valor):
    if isinstance(valor, bool) or valor is None:
        return ""
    if isinstance(valor, int):
        return str(valor)
    if isinstance(valor, float):
        return str(int(valor)) if valor.is_integer() else str(valor)
    return str(valor).strip()


def lineas_de(valor):
    if valor is None:
        return []
    if isinstance(valor, list):
        crudas = [como_texto(x) for x in valor]
    else:
        crudas = [ln.strip() for ln in como_texto(valor).splitlines()]
    return [ln for ln in crudas if ln]


def validar_bloque(nombre, texto):
    fallas = []
    if not str(texto).strip():
        return [f"{nombre}: está vacío."]
    if RE_VENDIDO.search(texto):
        fallas.append(
            f"{nombre}: no publiques la historia si dice «vendido». "
            "Quítalo antes de subirla."
        )
    for ch in texto:
        if ch in "¡¿":
            fallas.append(
                f"{nombre}: no uses «{ch}» de apertura. El cierre ! sí puede ir."
            )
            break
    limpio = RE_EXENTOS.sub(lambda m: " " * len(m.group(0)), texto)
    primera = False
    for ch in limpio:
        if not ch.isalpha():
            continue
        if not primera:
            primera = True
            continue
        if ch != ch.lower():
            fallas.append(
                f"{nombre}: mayúscula «{ch}». Solo la primera letra del bloque "
                f"va en mayúscula (escribe «{ch.lower()}»; los nombres también)."
            )
            break
    return fallas


def parse_enfoque(valor, nombre, errores):
    if valor is None or valor == "centro":
        return (0.5, 0.5)
    if isinstance(valor, str):
        if valor not in ENFOQUES:
            errores.append(
                f"{nombre}: enfoque «{valor}» no sirve. "
                f"Usa {', '.join(ENFOQUES)} o una pareja [x, y] entre 0 y 1."
            )
            return (0.5, 0.5)
        return ENFOQUES[valor]
    if isinstance(valor, (list, tuple)) and len(valor) == 2:
        try:
            x, y = float(valor[0]), float(valor[1])
        except (TypeError, ValueError):
            errores.append(f"{nombre}: el enfoque tiene que ser numérico.")
            return (0.5, 0.5)
        if not (0 <= x <= 1 and 0 <= y <= 1):
            errores.append(f"{nombre}: el enfoque tiene que estar entre 0 y 1.")
            return (0.5, 0.5)
        return (x, y)
    errores.append(f"{nombre}: enfoque no reconocido.")
    return (0.5, 0.5)


def parse_foto(valor, nombre, base, errores, requerida):
    if valor is None:
        if requerida:
            errores.append(f"Falta {nombre}.")
        return None
    enfoque = (0.5, 0.5)
    if isinstance(valor, str):
        ruta_txt = valor
    elif isinstance(valor, dict):
        extra = set(valor) - {"ruta", "enfoque"}
        if extra:
            errores.append(f"{nombre}: no entiendo {', '.join(sorted(extra))}.")
        if "ruta" not in valor:
            errores.append(f"{nombre}: falta ruta.")
            return None
        ruta_txt = como_texto(valor["ruta"])
        enfoque = parse_enfoque(valor.get("enfoque", "centro"), nombre, errores)
    else:
        errores.append(f"{nombre}: escribe una ruta o {{ruta, enfoque}}.")
        return None
    ruta = Path(ruta_txt)
    if not ruta.is_absolute():
        ruta = (base / ruta).resolve()
    if ruta.suffix.lower() in {".heic", ".heif"}:
        errores.append(f"{nombre}: exporta {ruta.name} a jpg, png o webp antes.")
        return None
    if ruta.suffix.lower() not in EXTENSIONES:
        errores.append(f"{nombre}: usa jpg, png o webp ({ruta.name}).")
        return None
    if not ruta.is_file():
        errores.append(f"{nombre}: no existe {ruta_txt}.")
        return None
    return {"ruta": ruta, "enfoque": enfoque}


def linea_whatsapp(valor, marca):
    if valor is None or como_texto(valor) == "":
        try:
            numero = str(marca["contacto"]["whatsapp"]).strip()
        except (KeyError, TypeError) as e:
            raise ErrorPlantilla("Falta contacto.whatsapp en brand.yaml.") from e
    else:
        numero = como_texto(valor)
    if numero.lower().startswith("whatsapp"):
        return numero[0].upper() + numero[1:]
    return f"Whatsapp {numero}"


def armar_texto(spec, marca):
    """Textos que sí se dibujan, ya validados en otro paso."""
    especificaciones = spec.get("especificaciones")
    if isinstance(especificaciones, list):
        specs = "  ·  ".join(como_texto(x) for x in especificaciones if como_texto(x))
    else:
        specs = como_texto(especificaciones)
    nota = "\n".join(lineas_de(spec.get("nota")))
    return {
        "gancho": como_texto(spec.get("gancho") or "En venta"),
        "titulo": como_texto(spec.get("titulo")),
        "especificaciones": specs,
        "precio": como_texto(spec.get("precio")),
        "nota": nota,
        "texto_enlace": como_texto(spec.get("texto_enlace") or "Toda la info está en el link"),
        "whatsapp": linea_whatsapp(spec.get("whatsapp"), marca),
        "link": como_texto(spec.get("link")),
    }


def validar_pieza(spec, base, marca, variante):
    errores = []
    if not isinstance(spec, dict):
        return ["La pieza tiene que ser un bloque YAML."]
    desconocidos = sorted(set(spec) - CAMPOS)
    if desconocidos:
        errores.append(
            "No entiendo estos campos: " + ", ".join(desconocidos) + "."
        )
    if variante not in VARIANTES:
        errores.append(f"Variante «{variante}» no sirve. Usa punk o limpia.")
    textos = None
    try:
        textos = armar_texto(spec, marca)
    except ErrorPlantilla as e:
        errores.append(str(e))
    if textos:
        for nombre in ("gancho", "titulo", "precio", "texto_enlace", "whatsapp"):
            errores.extend(validar_bloque(nombre, textos[nombre]))
        if textos["especificaciones"]:
            errores.extend(validar_bloque("especificaciones", textos["especificaciones"]))
        elif "especificaciones" in spec and spec["especificaciones"] not in (None, "", []):
            errores.append("especificaciones: está vacío.")
        if textos["nota"]:
            errores.extend(validar_bloque("nota", textos["nota"]))
        if not textos["precio"]:
            errores.append(
                "Falta precio. Escribe el precio o «Precio con el dueño». No inventes uno."
            )
        if not textos["link"] or not RE_URL.match(textos["link"]):
            errores.append("Falta link: una URL http(s) del anuncio. No se dibuja.")
        elif RE_VENDIDO.search(textos["link"]):
            errores.append("link: no publiques un enlace que ya dice vendido.")
    parse_foto(spec.get("foto_principal"), "foto_principal", base, errores, True)
    parse_foto(
        spec.get("foto_detalle"),
        "foto_detalle",
        base,
        errores,
        requerida=variante == "punk",
    )
    parse_foto(spec.get("foto_fondo"), "foto_fondo", base, errores, False)
    if "desenfoque_fondo" in spec and spec["desenfoque_fondo"] is not None:
        try:
            radio = float(spec["desenfoque_fondo"])
        except (TypeError, ValueError):
            errores.append("desenfoque_fondo tiene que ser un número.")
        else:
            if radio < 0:
                errores.append("desenfoque_fondo no puede ser negativo.")
    return errores


def cargar_pieza(ruta):
    ruta = Path(ruta)
    if not ruta.is_file():
        raise ErrorPlantilla(f"No existe la pieza {ruta}.")
    try:
        spec = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise ErrorPlantilla(f"No pude leer {ruta}: {e}") from e
    return spec, ruta.parent.resolve(), ruta


def variante_de(spec, override):
    if override:
        return override
    if isinstance(spec, dict) and spec.get("variante"):
        return str(spec["variante"]).strip()
    return "punk"


def abrir_rgb(ruta):
    try:
        return Image.open(ruta).convert("RGB")
    except OSError as e:
        raise ErrorPlantilla(f"No pude abrir la foto {ruta.name}: {e}") from e


def cover_crop(ruta, tw, th, focus):
    im = abrir_rgb(ruta)
    scale = max(tw / im.width, th / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=85, threshold=2))
    cx = int(nw * focus[0])
    cy = int(nh * focus[1])
    left = max(0, min(nw - tw, cx - tw // 2))
    top = max(0, min(nh - th, cy - th // 2))
    return im.crop((left, top, left + tw, top + th))


def degradado_vertical(size, arriba, abajo):
    w, h = size
    col = Image.new("RGBA", (1, h))
    px = col.load()
    ar, ag, ab, aa = arriba
    br, bg, bb, ba = abajo
    for y in range(h):
        t = y / max(1, h - 1)
        t = t * t * (3 - 2 * t)
        px[0, y] = (
            int(ar + (br - ar) * t),
            int(ag + (bg - ag) * t),
            int(ab + (bb - ab) * t),
            int(aa + (ba - aa) * t),
        )
    return col.resize((w, h), Image.Resampling.NEAREST)


def rotar(im, angulo):
    return im.rotate(angulo, resample=Image.Resampling.BICUBIC, expand=True)


def enmarcar_con_sombra(framed, margen, dx, dy, factor):
    lienzo = Image.new("RGBA", (framed.width + margen, framed.height + margen), (0, 0, 0, 0))
    sombra = Image.new("RGBA", framed.size, (0, 0, 0, 0))
    sombra.putalpha(framed.split()[-1].point(lambda a, f=factor: int(a * f)))
    lienzo.alpha_composite(sombra, (dx, dy))
    lienzo.alpha_composite(framed, (0, 0))
    return lienzo


def grano(img):
    ruido = Image.effect_noise(img.size, 14).convert("L")
    capa = Image.merge("RGB", (ruido, ruido, ruido))
    return Image.blend(img.convert("RGB"), capa, 0.06)


def tamano_texto(draw, texto, fnt):
    caja = draw.textbbox((0, 0), texto, font=fnt, anchor="lt")
    return caja[2] - caja[0], caja[3] - caja[1]


def trocear(draw, texto, fnt, ancho):
    salida = []
    for parrafo in texto.split("\n"):
        palabras = parrafo.split()
        if not palabras:
            continue
        actual = palabras[0]
        for palabra in palabras[1:]:
            prueba = f"{actual} {palabra}"
            if tamano_texto(draw, prueba, fnt)[0] <= ancho:
                actual = prueba
            else:
                salida.append(actual)
                actual = palabra
        salida.append(actual)
    return salida


def dibujar_centrado(draw, texto, y, fnt, fill):
    ancho, alto = tamano_texto(draw, texto, fnt)
    x = (W - ancho) // 2
    draw.text((x, y), texto, font=fnt, fill=fill, anchor="lt")
    return y + alto


def dibujar_rastreado(img, texto, y, fnt, fill, tracking, sombra=None):
    draw = ImageDraw.Draw(img)
    anchos = []
    altos = []
    for ch in texto:
        cw, chh = tamano_texto(draw, ch, fnt)
        anchos.append(cw)
        altos.append(chh)
    total = sum(anchos) + tracking * (len(texto) - 1 if texto else 0)
    x = (img.width - total) // 2
    for ch, cw in zip(texto, anchos):
        if sombra:
            sx, sy, scol = sombra
            draw.text((x + sx, y + sy), ch, font=fnt, fill=scol, anchor="lt")
        draw.text((x, y), ch, font=fnt, fill=fill, anchor="lt")
        x += cw + tracking
    return y + (max(altos) if altos else 0)


def bloques_banda(textos, specs_color):
    bloques = [
        ("titulo", textos["titulo"], "titular", 60, "crema", 0),
    ]
    if textos["especificaciones"]:
        bloques.append(("especificaciones", textos["especificaciones"], "datos-bold", 26, specs_color, 1))
    bloques.append(("precio", textos["precio"], "titular", 42, "coral", 6))
    if textos["nota"]:
        bloques.append(("nota", textos["nota"], "datos", 23, "crema", 1))
    bloques.append(("texto_enlace", textos["texto_enlace"], "gestual", 32, "amarillo", 6))
    bloques.append(("whatsapp", textos["whatsapp"], "datos-bold", 23, "crema", 1))
    return bloques


def medir_banda(draw, bloques, roles, raiz, colores, escala):
    colocados = []
    y = PANEL_TOP + 12
    for _nombre, texto, rol, tam, color, gap in bloques:
        y += int(round(gap * escala))
        fnt = fuente(raiz, *roles[rol], max(12, int(round(tam * escala))))
        lineas = trocear(draw, texto, fnt, ANCHO_TEXTO)
        if not lineas:
            raise ErrorPlantilla(f"{_nombre} no cupo en la banda.")
        for linea in lineas:
            _w, h = tamano_texto(draw, linea, fnt)
            colocados.append((linea, fnt, colores[color] + (255,), y))
            y += h
    return colocados, y


def dibujar_banda(canvas, textos, specs_color, roles, raiz, colores):
    sonda = ImageDraw.Draw(Image.new("RGB", (W, 10)))
    bloques = bloques_banda(textos, specs_color)
    escala = 1.0
    colocados, y = medir_banda(sonda, bloques, roles, raiz, colores, escala)
    while y > STICKER_TOP and escala > 0.55:
        escala = round(escala - 0.04, 2)
        colocados, y = medir_banda(sonda, bloques, roles, raiz, colores, escala)
    if y > STICKER_TOP:
        raise ErrorPlantilla(
            f"El texto llega a y={y} y el hueco del sticker empieza en {STICKER_TOP}. "
            "Acorta el título, las especificaciones o la nota."
        )
    draw = ImageDraw.Draw(canvas)
    for linea, fnt, fill, yy in colocados:
        dibujar_centrado(draw, linea, yy, fnt, fill)
    return y, escala


def banda_punk(canvas, colores):
    alto = STICKER_TOP - PANEL_TOP
    panel = Image.new("RGBA", (W, alto + 22), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rectangle((0, 16, W, alto + 22), fill=(0, 0, 0, 255))
    rng = random.Random(7)
    pts = [(0, 16)]
    for x in range(0, W, 16):
        pts.append((x, 2 + rng.randint(0, 14)))
    pts += [(W - 1, 16), (W - 1, 30), (0, 30)]
    pd.polygon(pts, fill=(0, 0, 0, 255))
    pd.rectangle((0, 18, W, 26), fill=colores["coral"] + (255,))
    canvas.alpha_composite(panel, (0, PANEL_TOP - 16))


def gancho_punk(canvas, texto, roles, raiz, colores):
    familia, peso = roles["titular"]
    tam = 138
    while tam > 60:
        fnt = fuente(raiz, familia, peso, tam)
        sonda = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        if tamano_texto(sonda, texto, fnt)[0] <= 980:
            break
        tam -= 4
    capa = Image.new("RGBA", (1040, 230), (0, 0, 0, 0))
    hd = ImageDraw.Draw(capa)
    tw, _th = tamano_texto(hd, texto, fnt)
    hx, hy = (1040 - tw) // 2, 14
    negro = (0, 0, 0, 255)
    for ox, oy in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (-2, 2), (2, -2), (0, 5)):
        hd.text((hx + ox, hy + oy), texto, font=fnt, fill=negro)
    hd.text((hx, hy), texto, font=fnt, fill=colores["amarillo"] + (255,))
    girado = rotar(capa, -3.4)
    canvas.alpha_composite(girado, ((W - girado.width) // 2 - 12, 348))


def componer_punk(spec, base, marca, raiz, colores, roles):
    textos = armar_texto(spec, marca)
    principal = parse_foto(spec["foto_principal"], "foto_principal", base, [], True)
    detalle = parse_foto(spec["foto_detalle"], "foto_detalle", base, [], True)
    fondo = parse_foto(spec.get("foto_fondo"), "foto_fondo", base, [], False) or principal
    radio = float(spec.get("desenfoque_fondo") or 0)

    canvas = Image.new("RGBA", (W, H), colores["negro"] + (255,))
    bg = cover_crop(fondo["ruta"], W, H, fondo["enfoque"])
    bg = ImageEnhance.Brightness(bg).enhance(0.26)
    bg = ImageEnhance.Contrast(bg).enhance(1.2)
    bg = ImageEnhance.Color(bg).enhance(0.65)
    if radio > 0:
        bg = bg.filter(ImageFilter.GaussianBlur(radius=radio))
    canvas.paste(bg, (0, 0))
    canvas.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 100)))
    lavado = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lavado.alpha_composite(degradado_vertical((W, 400), (0, 0, 0, 230), (0, 0, 0, 0)), (0, 0))
    lavado.alpha_composite(
        degradado_vertical((W, 480), (0, 0, 0, 0), (0, 0, 0, 245)), (0, H - 480)
    )
    canvas.alpha_composite(lavado)

    logo = logo_rgba(marca, raiz, 350)
    canvas.alpha_composite(logo, ((W - logo.width) // 2, SAFE_TOP + 16))

    mw, mh = 700, 933
    principal_im = cover_crop(principal["ruta"], mw, mh, principal["enfoque"])
    marco = Image.new("RGBA", (mw + 20, mh + 20), colores["crema"] + (255,))
    ImageDraw.Draw(marco).rectangle(
        (5, 5, marco.width - 6, marco.height - 6),
        outline=colores["coral"] + (255,),
        width=3,
    )
    marco.paste(principal_im, (10, 10))
    canvas.alpha_composite(enmarcar_con_sombra(rotar(marco, -2.6), 22, 14, 16, 0.7), (8, 455))

    det = cover_crop(detalle["ruta"], 360, 430, detalle["enfoque"])
    marco_d = Image.new("RGBA", (360 + 16, 430 + 16), colores["amarillo"] + (255,))
    marco_d.paste(det, (8, 8))
    canvas.alpha_composite(enmarcar_con_sombra(rotar(marco_d, 7.0), 14, 10, 10, 0.65), (655, 780))

    gancho_punk(canvas, textos["gancho"], roles, raiz, colores)
    banda_punk(canvas, colores)
    y, escala = dibujar_banda(canvas, textos, "amarillo", roles, raiz, colores)
    return grano(canvas), y, escala, textos["link"]


def componer_limpia(spec, base, marca, raiz, colores, roles):
    textos = armar_texto(spec, marca)
    principal = parse_foto(spec["foto_principal"], "foto_principal", base, [], True)
    canvas = Image.new("RGBA", (W, H), colores["negro"] + (255,))
    logo = logo_rgba(marca, raiz, 360)
    canvas.alpha_composite(logo, ((W - logo.width) // 2, SAFE_TOP + 14))

    pw, ph = 840, 1120
    photo_top = 392
    foto = cover_crop(principal["ruta"], pw, ph, principal["enfoque"])
    marco = Image.new("RGBA", (pw + 10, ph + 10), colores["crema"] + (255,))
    marco.paste(foto, (5, 5))
    canvas.alpha_composite(marco, ((W - marco.width) // 2, photo_top))
    canvas.alpha_composite(
        degradado_vertical((W, 200), (0, 0, 0, 150), (0, 0, 0, 0)),
        (0, photo_top - 10),
    )

    familia, peso = roles["titular"]
    tam = 120
    while tam > 48:
        fnt = fuente(raiz, familia, peso, tam)
        sonda = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        extra = 12 * (len(textos["gancho"]) - 1)
        if tamano_texto(sonda, textos["gancho"], fnt)[0] + extra <= 1000:
            break
        tam -= 4
    y = dibujar_rastreado(
        canvas,
        textos["gancho"],
        photo_top + 8,
        fnt,
        colores["amarillo"] + (255,),
        12,
        sombra=(0, 3, (0, 0, 0, 220)),
    )
    draw = ImageDraw.Draw(canvas)
    regla = 240
    ry = y + 12
    draw.rectangle(
        ((W - regla) // 2, ry, (W + regla) // 2, ry + 6),
        fill=colores["coral"] + (255,),
    )

    panel = Image.new("RGBA", (W, STICKER_TOP - PANEL_TOP + 4), (0, 0, 0, 255))
    ImageDraw.Draw(panel).rectangle((0, 0, W, 7), fill=colores["coral"] + (255,))
    canvas.alpha_composite(panel, (0, PANEL_TOP))
    y_texto, escala = dibujar_banda(canvas, textos, "crema", roles, raiz, colores)
    return canvas.convert("RGB"), y_texto, escala, textos["link"]


def componer(spec, base, marca, raiz, variante):
    comprobar_formato(marca)
    colores = colores_de(marca)
    roles = fuentes_marca(marca, raiz)
    if variante == "punk":
        return componer_punk(spec, base, marca, raiz, colores, roles)
    if variante == "limpia":
        return componer_limpia(spec, base, marca, raiz, colores, roles)
    raise ErrorPlantilla(f"Variante «{variante}» no sirve. Usa punk o limpia.")


def ruta_salida(salida, variante):
    destino = Path(salida)
    if destino.suffix.lower() == ".png":
        destino.parent.mkdir(parents=True, exist_ok=True)
        return destino
    destino.mkdir(parents=True, exist_ok=True)
    return destino / f"story-{variante}.png"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Arma una historia de Instagram de un artículo en venta."
    )
    parser.add_argument("pieza", help="YAML del artículo")
    parser.add_argument(
        "-o",
        "--salida",
        help="PNG de salida, o una carpeta (ahí escribe story-punk.png o story-limpia.png)",
    )
    parser.add_argument("--variante", choices=VARIANTES, help="Si se omite, usa la del YAML o punk")
    parser.add_argument("--validar", action="store_true", help="Solo revisa; no escribe la imagen")
    args = parser.parse_args(argv)
    try:
        spec, base, _ruta = cargar_pieza(args.pieza)
        marca, raiz = cargar_marca()
        variante = variante_de(spec, args.variante)
        errores = validar_pieza(spec, base, marca, variante)
        if errores:
            print("Error: la pieza tiene problemas:", file=sys.stderr)
            for e in errores:
                print(f"- {e}", file=sys.stderr)
            return 1
        if args.validar:
            print(f"ok {variante}")
            return 0
        if not args.salida:
            raise ErrorPlantilla("Falta -o con el PNG o la carpeta de salida.")
        imagen, y, escala, link = componer(spec, base, marca, raiz, variante)
        if imagen.size != (W, H):
            raise ErrorPlantilla(f"La imagen salió {imagen.size[0]}×{imagen.size[1]}.")
        destino = ruta_salida(args.salida, variante)
        imagen.save(destino, "PNG", optimize=True)
        print(f"{destino}  {W}×{H}")
        if escala < 1:
            print(f"Ajuste: el texto de la banda bajó a {escala:.0%} para caber.")
        print(
            f"Texto hasta y={y}. El sticker queda libre desde {STICKER_TOP}. "
            f"La zona de la app empieza en {SAFE_BOTTOM}."
        )
        print(f"Pega este enlace como sticker en Instagram: {link}")
        print("La música también se elige en la app. No subas la historia si ya dice vendido.")
        return 0
    except ErrorPlantilla as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
