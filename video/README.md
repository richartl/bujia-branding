# Videos cortos

Flujo para hacer un reel, un TikTok o un Short de Bujía a partir de clips grabados con el iPhone. Las reglas están en [DIRECTRICES.md](DIRECTRICES.md). Los clips llegan según [INGESTA.md](INGESTA.md). Los agentes siguen la [skill de video](../.agents/skills/bujia-video/SKILL.md).

Los clips y los videos terminados viven en el Google Drive de bujiaprojectmusic@gmail.com. Este repositorio no los guarda. El árbol y las reglas de uso están en las [convenciones](../recursos/CONVENCIONES.md).

| Carpeta | Para qué |
| --- | --- |
| [00 Entrada](https://drive.google.com/drive/folders/1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ) | Clips crudos. Id `1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ`. Ahí se sube, dentro de la carpeta del video. Antes, Bujia Video > Entrada. |
| [40 Producido/Videos](https://drive.google.com/drive/folders/15SBXfSzoYQUTGFSryT4cIoCKa9PZOD1h) | Video terminado y ficha. Id `15SBXfSzoYQUTGFSryT4cIoCKa9PZOD1h`. Antes, Salida. |

Cada video tiene su carpeta, con el mismo nombre en 00 Entrada y en 40 Producido/Videos: `AAAA-MM-DD - titulo-corto`. Ejemplo: `2026-12-05 - reseña-pedal-fuzz`. El agente la crea y manda el enlace.

## Cómo se hace uno

0. El agente comprueba que su conector de Drive abre 00 Entrada y 40 Producido/Videos por id, que son de bujiaprojectmusic@gmail.com (Bujia Project Music), y que puede buscar, crear carpetas, leer y subir. Sirve esa cuenta o una con las carpetas compartidas. Si no llega, le pide a Ricardo que comparta la carpeta o conecte esa cuenta y se detiene. No usa carpetas de otro Drive.
1. Ricardo dice que va a hacer un video. El agente le manda un guion corto, para leer en el celular, antes de grabar. Plantilla: [plantillas/guion.md](plantillas/guion.md). También lo guarda en Notion cuando ese conector está disponible.
2. Ricardo graba con el iPhone y agrega los clips al álbum de Fotos «Bujia». El iPhone los sube a iCloud. Cuando él lo pide, por chat o con el botón de Atajos, el agente los baja y los deja en 00 Entrada. El orden está en [INGESTA.md](INGESTA.md) y los scripts en [ingesta](ingesta/README.md). Sirven todos, también las tomas malas. El montaje espera otro pedido.
3. El agente ve los clips y propone la lista de cortes y la duración: 60 segundos, o hasta 3 minutos si el contenido lo pide. Lo dice antes de editar.
4. El agente edita. Primero con el conector de OpusClip (recorte, subtítulos, vertical, muletillas y silencios, en lo que el plan permita). Si no alcanza, con ffmpeg en su máquina. El plan gratis de OpusClip, según Ricardo, da 60 créditos al mes, marca de agua y no incluye edición. Falta verificar si el conector pide plan Pro. Descript entra solo cuando Ricardo lo conecte.
5. El agente manda una vista previa que se reproduce en el celular, con el texto de la publicación.
6. Ricardo da el visto bueno sobre ese video. Entonces se publica. Instagram `@bujiaprojectmusic` se comparte solo a la Página de Facebook, así que no se publica otra vez en Facebook. TikTok va aparte. WhatsApp espera el mismo visto bueno.

La ficha de cada video se llena con [plantillas/ficha-video.md](plantillas/ficha-video.md) y se guarda en 40 Producido/Videos.

## Qué hay en esta carpeta

| Ruta | Uso |
| --- | --- |
| [DIRECTRICES.md](DIRECTRICES.md) | Estética, ritmo, Drive y publicación. |
| [INGESTA.md](INGESTA.md) | Orden para traer los clips del álbum «Bujia» a 00 Entrada. |
| [ingesta](ingesta/README.md) | Scripts de la corrida (`ingest.sh` y el login). Corren en `/home/box/icloud-bujia/`. |
| [plantillas/guion.md](plantillas/guion.md) | Guion en blanco, para el celular. |
| [plantillas/ficha-video.md](plantillas/ficha-video.md) | Ficha de un video. |
| [herramientas](herramientas/README.md) | Script `bujia_video.py` para analizar clips, proponer cortes y armar el video con ffmpeg. |
| [activos](activos/) | Intro, cierre, stickers y texturas chicos, cuando existan. |

Los activos gráficos grandes siguen en el catálogo y en las maestras. El logo de cierre es el [óvalo maestro](../masters/logo/bujia-oval-logo-v1.0.0-red-cream.md).
