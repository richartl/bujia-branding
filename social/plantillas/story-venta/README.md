# Historia de Instagram para un artículo en venta

Pieza de 1080 × 1920. La variante por defecto es **punk**, la que Ricardo eligió para el bajo Ibanez: foto de fondo oscurecida, la foto principal inclinada en un marco crema, un detalle en marco amarillo, el logo ovalado arriba y el gancho «En venta». La banda negra de abajo lleva el título, las especificaciones, el precio, la nota, «Toda la info está en el link» y el WhatsApp.

Arriba quedan unos 250 px y abajo unos 300 px libres para la interfaz de Instagram. Entre el texto y ese margen queda el hueco del sticker de enlace.

La variante `limpia` es opcional: la foto principal derecha, sin detalle ni grano.

El comando no dibuja el enlace ni elige música. Eso se agrega en la app de Instagram. No publica.

## Cómo correrla

Desde la raíz del repositorio, con el mismo Pillow del catálogo:

```bash
python3 -m pip install -r social/plantillas/story-venta/requirements.txt
python3 social/plantillas/story-venta/render.py social/plantillas/story-venta/ejemplo/pieza.yaml --validar
python3 social/plantillas/story-venta/render.py social/plantillas/story-venta/ejemplo/pieza.yaml -o /tmp/story-venta
```

Escribe `/tmp/story-venta/story-punk.png`. `--variante limpia` arma la otra. Si el texto no cabe, baja de tamaño y lo imprime como `Ajuste:`. Si aun así no cabe, falla y no escribe la imagen.

Los colores salen de `paleta.base` en [brand.yaml](../../../brand.yaml). El logo es `logo.archivo` de ese mismo archivo: solo se recorta el margen transparente, no se recolorea. Las fuentes son los woff2 de [identity/fonts](../../../identity/fonts) (Londrina Solid, Sedgwick Ave, Courier Prime); el script los lee por ruta del repo y no los copia. Si omites `whatsapp`, usa `contacto.whatsapp`.

## Ejemplo

El bajo Ibanez de la historia ya elegida. La referencia aprobada es [ejemplo/story-bajo-ibanez-punk.png](ejemplo/story-bajo-ibanez-punk.png). No la pises: manda `-o` a otra carpeta. El grano cambia un poco en cada corrida; la composición no.

- [ejemplo/pieza.yaml](ejemplo/pieza.yaml)
- [ejemplo/fotos/principal.webp](ejemplo/fotos/principal.webp) — el bajo completo
- [ejemplo/fotos/detalle.webp](ejemplo/fotos/detalle.webp) — el cuerpo

La historia aprobada usó otra toma del taller como fondo. Esa foto no quedó con el ejemplo, así que `foto_fondo` reutiliza la principal, oscurecida y recortada hacia el tablero. Si tienes una foto del taller sin el instrumento, úsala en `foto_fondo`.

El script original no guardó la URL del anuncio. El ejemplo pone la cuenta del taller para poder correr. En una pieza nueva ese campo es el enlace real, y no se dibuja.

## Fotos

Solo fotos reales. Nada de imágenes generadas, nada de stickers y nada de la jirafa.

Antes de elegir una foto del Drive, lee las [convenciones de recursos](../../../recursos/CONVENCIONES.md) y el campo `uso` en [catalogo.jsonl](../../../recursos/catalogo.jsonl). No uses un archivo con `uso` `no-usar`, `sin-permiso-anuncios` o `solo-con-permiso-cliente`, ni uno con `fuente` `ia-generado`, salvo que Ricardo autorice esa venta. Los binarios del Drive no se copian al repositorio. Este ejemplo es la excepción: dos fotos chicas y la referencia, para poder correr la plantilla y compararla.

La historia nueva, ya revisada, va a Drive en `40 Producido/Por publicar/AAAA-MM-DD_pieza_tema`. El nombre sigue las convenciones: sin el nombre de una persona. El nombre puede ir en la nota, en minúscula.

## Reglas de copia

El script las revisa por bloque (título, especificaciones, precio, nota, gancho, línea del enlace y WhatsApp). La nota de varias líneas es un solo bloque: la mayúscula va solo al inicio.

- No abras con `¡` ni con `¿`.
- Una mayúscula al inicio de cada bloque. El resto en minúscula, nombres incluidos.
- El cierre `!` sí puede ir.
- Solo fotos reales. Sin imágenes de IA, sin stickers y sin la jirafa.
- No inventes precio ni especificaciones. Si el precio no es público, escribe `Precio con el dueño`.
- El sticker de enlace y la música se agregan en la app de Instagram.
- El anuncio no debe decir «Vendido» antes de publicarse. Si el texto o el enlace lo dicen, el script se detiene.

Publicar pide el visto bueno de Ricardo sobre la vista previa final.

## Campos

```yaml
variante: punk                 # punk (por defecto) o limpia
gancho: "En venta"
titulo: "Bajo ibanez 5 cuerdas"
especificaciones: "Activo  ·  negro mate  ·  seminuevo"   # o una lista; se une con ·
precio: "Precio con el dueño" # obligatorio; no se inventa
nota: |
  Lo vende nuestro amigo gustavo
  lo checamos en el taller y se va con su servicio
texto_enlace: "Toda la info está en el link"
whatsapp: "56 1862 2447"       # si se omite, sale de brand.yaml
link: "https://…"              # obligatorio, no se dibuja
foto_principal: {ruta: fotos/principal.webp, enfoque: [0.50, 0.50]}
foto_detalle: {ruta: fotos/detalle.webp, enfoque: centro}   # obligatoria en punk
foto_fondo: {ruta: fotos/fondo.webp, enfoque: izquierda}    # si falta, usa la principal
desenfoque_fondo: 0            # radio del desenfoque; 0 es el de la historia punk
```

`enfoque` puede ser `centro`, `arriba`, `abajo`, `izquierda`, `derecha`, o una pareja `[x, y]` entre 0 y 1. Las rutas son relativas al YAML. Jpg, png o webp. Una HEIC del iPhone se exporta antes.

## Pruebas

```bash
python3 -m unittest social/plantillas/story-venta/test_render.py
```
