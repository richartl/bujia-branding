# Herramientas

Complemento de la [skill de video](../SKILL.md). Las instrucciones hablan de funciones. Esta nota dice qué herramienta cumple cada función en los conectores vistos en Cursor y en Grok. Otro agente usa el nombre que le dé su plataforma, elige la herramienta que cumpla la función y revisa su esquema antes de llamarla. Los nombres y los parámetros cambian.

No llames a un conector para probarlo ni gastes créditos sin un video concreto.

## Google Drive

Dueño fijo: **bujiaprojectmusic@gmail.com** (Bujia Project Music). Todo el material de video vive en sus carpetas. Se llega con el conector de esa cuenta o con el de una cuenta que tenga las carpetas compartidas como editor, como la personal de Ricardo. Si la sesión no abre 00 Entrada y 40 Producido/Videos por id, sigue el [paso 0](../SKILL.md#paso-0-drive-de-bujía-project-music) y detente el trabajo de video. El árbol está en las [convenciones](../../../../recursos/CONVENCIONES.md).

| Pieza | Nombre | Id |
| --- | --- | --- |
| Clips crudos | 00 Entrada | `1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ` |
| Terminados y fichas | 40 Producido/Videos | `15SBXfSzoYQUTGFSryT4cIoCKa9PZOD1h` |

Enlaces: [00 Entrada](https://drive.google.com/drive/folders/1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ), [40 Producido/Videos](https://drive.google.com/drive/folders/15SBXfSzoYQUTGFSryT4cIoCKa9PZOD1h). Antes se llamaban Entrada y Salida.

La carpeta de cada video se crea **dentro** de 00 Entrada y, al cerrar, con el mismo nombre dentro de 40 Producido/Videos: `AAAA-MM-DD - titulo-corto`. Esas dos carpetas padre ya existen. No crees otra 00 Entrada.

| Función | En el conector de Drive |
| --- | --- |
| Buscar | `search` o `search_files` |
| Listar una carpeta | `list_folder` con el id de arriba |
| Ver nombre y dueño | `get_file_metadata` |
| Crear la carpeta del video | `create_folder` con `parentId` de 00 Entrada o de 40 Producido/Videos |
| Leer un archivo | `read_file`, `download_file` o `download_file_content` |
| Subir texto o un binario chico | `create_file` |

El paso 0 abre 00 Entrada y 40 Producido/Videos por id y confirma que el dueño es bujiaprojectmusic@gmail.com. Con eso basta para saber que el conector llega. No crees una carpeta de prueba.

Una cuenta con la carpeta compartida puede no ver el resto del árbol. No hace falta: trabaja con los ids de 00 Entrada y 40 Producido/Videos. Lo que esa cuenta crea adentro queda en la carpeta del taller, con esa cuenta como dueña del archivo.

No uses para el video una carpeta que no sea de bujiaprojectmusic@gmail.com, aunque se llame igual.

### Tamaño

`create_file` acepta el binario en base64 con un tope de 1 000 000 caracteres (alrededor de 750 KB). Un clip de iPhone no entra por ahí. Ricardo lo sube desde el celular a la carpeta de 00 Entrada. Un video ya editado en 1080 × 1920 casi nunca entra por ese tope.

Cuando el archivo no quepa:

- La ficha, que es texto, sí se sube a 40 Producido/Videos.
- El video terminado se queda en el enlace de exportación del editor. Ese enlace se pega en la ficha y se le manda a Ricardo.
- No guardes el mp4 en el repositorio y no cambies de cuenta de Drive para intentar subirlo.

Leer también tiene techo. El conector de Google Drive de Claude rechaza la descarga de un archivo de más de 10 MB (visto el 2026-12-07 con un clip de 16 MB), así que un clip de iPhone casi nunca baja por ahí. Otros conectores pueden tener otro tope: prueba con el clip más chico y no insistas si lo rechaza. Lista la carpeta, lee los que sí quepan y, para el resto, pasa el enlace de Drive al conector de OpusClip. Si ese conector rechaza el archivo porque es privado, dilo y pídele a Ricardo una de estas dos cosas: acceso de lectura a **ese** archivo, o el camino de subida que el plan de OpusClip permita. No hagas públicas 00 Entrada ni 40 Producido/Videos.

## Álbum Bujia en iCloud

Función: traer los clips nuevos del álbum de Fotos «Bujia» a 00 Entrada cuando Ricardo lo pide. El orden está en [video/INGESTA.md](../../../../video/INGESTA.md) y los scripts en [video/ingesta](../../../../video/ingesta/README.md).

| Función | Dónde |
| --- | --- |
| Bajar solo ese álbum, lo nuevo, en calidad original | `icloudpd` en la computadora en la nube del asistente |

No corre en el teléfono ni en la Mac. No bajes otros álbumes ni la fototeca. Contraseñas, códigos y rutas de la sesión no se escriben en el repositorio.

## OpusClip

Función: recortar, quitar muletillas y silencios, reencuadrar a vertical, poner subtítulos, exportar y publicar en las cuentas que Ricardo tenga conectadas.

El plan gratis, según Ricardo, da 60 créditos al mes, deja marca de agua y no incluye edición. El conector puede exigir un plan Pro. Las dos cosas están **pendientes de verificar** en la sesión, con las consultas de cuenta y de saldo, antes de enviar un video. No afirmes que el plan ya se comprobó si no llamaste esas consultas. Si el export trae marca de agua o el conector responde que la edición no está en el plan, dile a Ricardo el límite y sigue con ffmpeg. No publiques un video con marca de agua salvo que él acepte esa copia.

Descript no está conectado. Si Ricardo lo conecta después, puede usarse para transcribir, quitar muletillas y subtitular. Hasta entonces no cuentes con él.

| Función | Herramienta del conector |
| --- | --- |
| Ver qué cuenta y qué plan responden | `opusclip_whoami` |
| Ver créditos antes de gastar | `opusclip_get_usage` |
| Kits de marca (logo, intro, cierre) | `opusclip_list_brand_kits` |
| Subir un archivo local | `opusclip_create_upload_link` y luego el id en el envío |
| Enviar a procesar | `opusclip_submit_project` |
| Listar el proyecto y los clips | `opusclip_list_projects`, `opusclip_list_clips` |
| Transcripción con tiempos | `opusclip_get_transcript` |
| Ver qué hay en un tramo | `opusclip_analyze_video`, `opusclip_describe_clip` |
| Cortar, reordenar, quitar frase, muletillas y silencios | `opusclip_edit_clip_timeline` |
| Subtítulos: texto, color, resalte | `opusclip_edit_clip_captions` |
| Letreros sobre el video | `opusclip_edit_clip_elements` |
| Deshacer el último cambio | `opusclip_undo_clip_edit` |
| Vista previa | `opusclip_preview_clips` o el `preview_url` cuando el render termine |
| Exportar | `opusclip_export_clip` |
| Cuentas conectadas | `opusclip_list_social_accounts` |
| Publicar ahora | `opusclip_create_post_task` |
| Programar | `opusclip_schedule_publish` |

`opusclip_edit_clip` cede el paso a las tres herramientas de edición de arriba cuando esas están en la sesión.

### Cómo enviar el video

`opusclip_submit_project` pide una URL que el servicio pueda leer (entre otras, un enlace de Google Drive o el id que devuelve la subida). Revisa el esquema: los nombres de los modos cambian.

Para un video de Bujía la lista de cortes ya está hecha. Pide el video completo en vertical, con subtítulos y sin un gancho inventado:

- `aspectRatio`: `portrait` (9:16).
- `sourceLang`: `es`.
- `enableCaption`: encendido.
- `removeFiller`: encendido, y después la pasada manual de más abajo.
- `skipSlicing`: encendido cuando el archivo que envías ya es el montaje. Así no lo parte en otros clips.
- `enableAutoHook`: apagado. El gancho es la toma que Ricardo grabó.
- `dubbingLanguage`: no se usa.

`skipSlicing` no recorta un rango: procesa la fuente completa. Arma antes, con ffmpeg si hace falta, el archivo que solo contiene los cortes de la lista, y envía ese archivo.

El recorte automático de un video largo sirve para otra petición. En este flujo no sustituye la lista de cortes.

### Muletillas en español

`remove_filler_words` detecta muletillas del tipo um y uh. No cuentes con que quite eh, este, o sea, mmm ni el «¿no?». Después de esa pasada, lee la transcripción y corta lo que quede con `delete_phrase`, tal como aparece en el subtítulo. `remove_pauses` corta silencios; el mínimo se ajusta para no comerse una pausa que Ricardo haya dejado a propósito.

Esas dos operaciones cortan video y subtítulos. Si el clip trae una pista de voz mejorada, el conector avisa que esa pista se desfasa. En ese caso no las uses y corta con `trim_section` o `delete_phrase`, que sí mantienen el sincronizado.

Una edición a la vez por clip. Espera el resultado antes de la siguiente. `dryRun` muestra el cambio sin guardarlo.

### Subtítulos y cierre en este conector

`set_style` acepta color de texto y de resalte en `#RRGGBB`, la banda (`top`, `middle`, `bottom`) y mayúsculas. Usa los HEX de [edicion.md](edicion.md#subtítulos). `uppercase` va apagado. El resalte se enciende con `set_keyword_highlight`. `replace_phrase` cambia palabras mal oídas y conserva el tiempo; la frase nueva lleva el mismo número de palabras.

`add_text_overlay` pone texto negro en una tarjeta blanca redondeada. Esa tarjeta no es el cierre de Bujía. No la uses para el logo ni para el lema. El logo maestro se compone al final con ffmpeg, o con un kit de marca de OpusClip si Ricardo ya tiene uno que usa ese logo. Revisa el kit antes de aplicarlo. Si el kit trae otra identidad, no lo uses y dilo.

Llama `opusclip_get_usage` antes de `opusclip_submit_project` y dile a Ricardo los créditos que se van a usar. El envío se cobra.

## ffmpeg y transcripción local

Úsalos cuando el conector de OpusClip no esté, el plan no edite, el archivo lleve marca de agua que Ricardo no quiera, o haya que armar varios clips en uno solo antes de enviarlo.

Se prefiere [`video/herramientas/bujia_video.py`](../../../../video/herramientas/README.md): analiza los clips, propone la lista de cortes y arma el video con el cierre del logo, con la lista de cortes como autoridad. Los comandos sueltos de abajo quedan como referencia para casos que la herramienta no cubre.

Comprueba que `ffmpeg` y `ffprobe` están instalados. Si no están, dilo y entrega la lista de cortes. No inventes un export.

Datos de un clip:

```bash
ffprobe -v error -show_entries format=duration:stream=codec_type,width,height -of default=nw=1 clip.mov
```

Un plano a 1080 × 1920, recortando el centro. Ajusta el encuadre si la cara o la pieza no están al centro:

```bash
ffmpeg -i clip.mov -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" -c:a aac -b:a 160k plano.mp4
```

Unir los planos de la lista, en orden, con un archivo de texto `lista.txt` de líneas `file 'plano-01.mp4'`:

```bash
ffmpeg -f concat -safe 0 -i lista.txt -c copy montaje.mp4
```

Cierre de un segundo y medio con el logo maestro sobre crema. Ejecútalo desde la raíz del repositorio: la entrada es [el PNG maestro](../../../../masters/logo/bujia-oval-logo-v1.0.0-red-cream.png) y la salida queda en `/tmp`, fuera del repositorio. No sustituyas el archivo del logo.

```bash
ffmpeg -loop 1 -i masters/logo/bujia-oval-logo-v1.0.0-red-cream.png -f lavfi -t 1.5 -i anullsrc=channel_layout=stereo:sample_rate=48000 -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0xFFF2D5" -shortest -c:v libx264 -pix_fmt yuv420p /tmp/bujia-cierre.mp4
```

Música por debajo de la voz: baja el volumen de la pista (empieza alrededor de `volume=0.12`) y recórtala a la duración del montaje. Escucha el resultado. Si la voz deja de entenderse, bájala más.

Subtítulos: un SRT o ASS con los colores de la paleta. En ASS el color va en orden azul-verde-rojo. Crema `#FFF2D5` se escribe `&H00D5F2FF`. Amarillo `#F8C418` se escribe `&H0018C4F8`. Coral `#F85050` se escribe `&H005050F8`. Revisa un cuadro exportado, no solo el código.

La transcripción local (por ejemplo whisper, si está instalado) sirve para marcar muletillas y tiempos. Si no hay transcriptor, corta con lo que puedas oír y escribe en la ficha que la pasada de muletillas quedó sin transcripción.

Los archivos intermedios se quedan fuera del repositorio. Bórralos de la máquina de trabajo cuando la copia útil ya esté en 40 Producido/Videos o en el enlace de exportación.

## Notion

Función: dejar el guion en una página que Ricardo abra en el celular.

Con el conector de Notion, crea una página. Si Ricardo no ha nombrado una página de videos, créala como borrador privado, manda el enlace y ofrece moverla. El título va en la propiedad de título. El cuerpo es el guion corto de la [plantilla](guion.md).

Si el conector no está, el guion queda en el chat y se lo dices.

## Qué no usar para este flujo

- El conector de Drive de otra cuenta.
- Recraft `image_to_video` para animar una ilustración y presentarla como el reel. Eso pertenece a la [skill de imagen](../../bujia-branding/SKILL.md) y solo con pedido expreso de motion.
- Un generador de video para inventar tomas del taller, la jirafa o el logo.
- Descript, mientras Ricardo no lo conecte.
