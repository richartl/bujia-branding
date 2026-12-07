---
name: bujia-video
description: Produce videos cortos de redes de Bujía Project Music a partir de clips grabados con iPhone. Úsala cuando Ricardo diga que va a hacer un video, un reel, un TikTok o un Short, cuando pida subir los clips del álbum Bujia, o cuando haya que escribir el guion, montar, subtitular o publicar ese video con la identidad del taller.
---

# Video de Bujía

Sigue la secuencia de [AGENTS.md](../../../AGENTS.md). Las reglas de estética, ritmo y publicación están en [video/DIRECTRICES.md](../../../video/DIRECTRICES.md). El flujo para una persona está en [video/README.md](../../../video/README.md). Los clips llegan por el [manifiesto de ingesta](../../../video/INGESTA.md). La identidad gráfica sigue la [guía visual](../../../BRAND_GUIDELINES.md): el video usa el taller que ya existe y no inventa otro.

Antes de elegir clips u otro material del Drive, lee las [convenciones de recursos](../../../recursos/CONVENCIONES.md). El árbol, los nombres y las reglas de uso y licencia están ahí. Las fichas de cada archivo están en [catalogo.jsonl](../../../recursos/catalogo.jsonl).

Esta skill vale para cualquier agente: Grok Bot, Cursor, Claude Code y los demás. Las herramientas se nombran por función. La equivalencia con un conector concreto está en [references/herramientas.md](references/herramientas.md). Revisa el esquema vigente de cada herramienta antes de llamarla.

El propietario decide qué se publica. Afirma únicamente lo que ejecutaste y verificaste.

## Paso 0. Drive de Bujía Project Music

El material vive en el Drive de **bujiaprojectmusic@gmail.com**, la cuenta Bujia Project Music. Antes de escribir el guion, crear carpetas, leer clips o editar, comprueba que tu conector de Google Drive llega a esas carpetas. La comprobación es por carpeta, no por cuenta: sirve el conector de la cuenta del taller y también el de una cuenta con la que Ricardo haya compartido las carpetas, como su cuenta personal.

1. El conector tiene que poder buscar, crear carpetas, leer archivos y subir archivos.
2. Abre por id `00 Entrada` (`1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ`) y `40 Producido/Videos` (`15SBXfSzoYQUTGFSryT4cIoCKa9PZOD1h`). El id manda: antes se llamaban Entrada y Salida, dentro de Bujia Video.
3. Confirma en los datos de cada carpeta que el dueño es bujiaprojectmusic@gmail.com.

Si el conector no está, alguna de las dos carpetas no abre, el dueño es otro o faltan esas funciones, dile a Ricardo cuál carpeta falta y pídele una de dos cosas: compartirla como editor con la cuenta que tiene conectada, o conectar el Drive de bujiaprojectmusic@gmail.com. Dile que hace falta buscar, crear carpetas, leer y subir. Detente hasta que lo haga. No crees carpetas en otro Drive, no busques una carpeta con nombre parecido y no sustituyas esa carpeta por correo, chat u otra ruta.

Si el agente no tiene conectores, como un agente que solo edita código, dilo en una frase: falta acceso a las carpetas de video en Drive. Entrega el guion si ya lo pidió y pide los clips por el medio que él elija. No finjas que creaste la carpeta.

El detalle de carpetas, ids y límites de tamaño está en [references/herramientas.md](references/herramientas.md#google-drive).

## Cuándo empieza

Cada vez que Ricardo diga que va a hacer un video, entrega el guion **antes** de que grabe. No esperes a tener clips para escribirlo.

## Flujo

Hay seis puntos de control. No te saltes uno ni publiques en medio del montaje.

1. **Guion.** Escríbelo con la [plantilla](references/guion.md), créalo para leerse en el celular y guárdalo en Notion si ese conector está disponible. Crea la carpeta del video dentro de 00 Entrada y mándale a Ricardo el guion, el enlace de Notion y el enlace de la carpeta.
2. **Grabación e ingesta.** Ricardo graba con el iPhone y agrega los clips al álbum de Fotos «Bujia». El iPhone los sube a iCloud. Cuando él lo pide, sigue el [manifiesto de ingesta](../../../video/INGESTA.md) y déjalos en 00 Entrada. Todos los videos de esa carpeta se pueden usar. La lista de cortes espera otro pedido.
3. **Propuesta de montaje.** Lee los clips y entrégale la lista de cortes, la duración elegida y lo que vas a dejar fuera. Si el material no alcanza para el guion, dilo ahí.
4. **Edición.** Monta con el conector de OpusClip en lo que el plan permita. Si no alcanza, sigue con ffmpeg en la máquina del agente. Reglas en [references/edicion.md](references/edicion.md).
5. **Vista previa.** Mándale un enlace que se reproduzca en el celular, la duración real y el texto de la publicación. Una pregunta basta: si lo publicas así.
6. **Publicación.** Publica solo con su visto bueno explícito sobre **ese** video final. Un sí al guion o a la lista de cortes no autoriza la publicación. Reglas en [references/publicacion.md](references/publicacion.md).

Si pide un cambio, aplícalo y regresa al punto anterior que corresponda. Una vista previa nueva pide un visto bueno nuevo.

## Guion

El guion cabe en una pantalla de celular. Lleva:

- Gancho en los primeros 3 segundos: la frase y lo que se ve.
- De 3 a 5 beats. Quédate en ese rango, salvo que Ricardo pida otra estructura.
- Cierre con una llamada a la acción.
- Tomas numeradas. Cada toma dice ángulo, distancia, movimiento e iluminación, y qué se dice o qué se muestra.
- Cómo mandar el material: agregarlo al álbum «Bujia» y pedir la ingesta. El enlace de 00 Entrada va en el mensaje para que vea la carpeta después.

Habla en español de México, de tú, como en el taller. El texto del guion que él va a decir en cámara puede llevar la puntuación normal. El texto de la publicación sigue la regla de redes, más abajo.

Si falta el tema o el dato que el video tiene que decir, pregunta solo eso, en un mensaje corto, y escribe el guion en cuanto lo tengas.

## Carpetas

Dueño: bujiaprojectmusic@gmail.com. Se llega con esa cuenta o con una que tenga las carpetas compartidas.

| Carpeta | Id | Uso |
| --- | --- | --- |
| [00 Entrada](https://drive.google.com/drive/folders/1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ) | `1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ` | Clips crudos. Bandeja de llegada. Antes, Bujia Video > Entrada. |
| [40 Producido/Videos](https://drive.google.com/drive/folders/15SBXfSzoYQUTGFSryT4cIoCKa9PZOD1h) | `15SBXfSzoYQUTGFSryT4cIoCKa9PZOD1h` | Video terminado y ficha. Antes, Salida. |

El árbol completo está en las [convenciones](../../../recursos/CONVENCIONES.md). Dentro de 00 Entrada, y con el mismo nombre dentro de 40 Producido/Videos, crea una carpeta por video:

`AAAA-MM-DD - titulo-corto`

Ejemplo: `2026-12-05 - reseña-pedal-fuzz`. La fecha es la del día de grabación. El título va en minúsculas, con guiones, corto, y con espacio solo alrededor del guion que separa la fecha. Si esa carpeta ya existe, reutilízala.

Todos los videos de la carpeta de 00 Entrada son material del video. Los clips pesados se quedan en Drive. El repositorio guarda reglas, plantillas y activos chicos (intro, cierre, sticker, textura) en [video/activos](../../../video/activos/).

La ficha llena vive en la carpeta de 40 Producido/Videos de ese video. La plantilla está en [video/plantillas/ficha-video.md](../../../video/plantillas/ficha-video.md).

## Montaje

Usa los clips que Ricardo subió. Quédate con lo más relevante. Deja fuera tomas repetidas, mal enfocadas o vacías, tomas fallidas y silencios que no digan nada.

En un video hablado quita las muletillas: eh, este, o sea, mmm, y el «¿no?» de coletilla. Cuida que la frase siga sonando a él.

Duración para redes: **60 segundos** (Reels, TikTok y Shorts) por defecto. Súbela solo cuando el contenido no quepa, con un tope de **3 minutos**. Decide tú y dilo en la lista de cortes, antes de editar. Ejemplo: «va a 60 segundos» o «va a 2 minutos porque el ajuste del puente no cabe en uno; el tope son 3».

Formato: vertical **9:16**, **1080 × 1920**.

La lista de cortes manda. El editor no inventa otro video ni parte el material en clips automáticos distintos de esa lista.

## Ritmo y estética

El corte es de taller: dinámico, cercano, ni formal ni corporativo. Cortes limpios (jump cuts), cortes en J y en L, y acercamientos suaves. Un zoom brusco, una sacudida o un giro quedan fuera. También queda fuera el whoosh en cada corte.

Subtítulos animados, legibles en el celular, con la rotulación del taller cuando la herramienta lo permita. Las palabras clave se resaltan con un color de [identity/colors.md](../../../identity/colors.md). El cierre lleva el [logo ovalado maestro](../../../masters/logo/bujia-oval-logo-v1.0.0-red-cream.md). La música de fondo va baja y no tapa la voz. Los efectos de sonido son puntuales.

Un inserto gracioso o un meme entra solo si el guion lo pide. Revisa los derechos. Prefiere el material del taller (la jirafa del [catálogo](../../../CATALOG.md#personajes), los stickers aprobados, las [referencias punk](../../../references/punk/)) o material libre. Si los derechos no están claros, no lo pongas y dilo.

El resultado se ve hecho en el taller. Una plantilla genérica, un look de inteligencia artificial o una tipografía corporativa se registran como desviación y se corrigen antes de la vista previa.

## Texto de redes

El caption, la descripción y los hashtags van en el estilo de Ricardo:

- Español de México, de tú, como un amigo del taller.
- La primera letra del texto va en mayúscula. El resto va en minúscula, incluidos nombres, el taller y los hashtags.
- Los signos de admiración y de interrogación van solo al cierre.

Ejemplo: `Hoy armamos este fuzz en el taller y suena más sucio de lo que parece. si quieres uno, escríbeme. #bujia #tallerdeguitarras #fuzz #texcoco`

Esta regla es del texto publicado. El guion hablado y los mensajes con Ricardo usan puntuación normal.

## Publicar

Instagram es `@bujiaprojectmusic`, escrito exactamente así. Ese reel se comparte solo a la Página de Facebook enlazada a la cuenta, así que Facebook no lleva una publicación aparte. TikTok se publica por su lado, con su propio visto bueno si el texto cambia.

Un envío por WhatsApp, a un chat o a un estado, espera el visto bueno explícito de Ricardo para ese envío.

Antes de gastar créditos del conector de OpusClip, consulta el saldo y dile cuánto va a usar. No gastes créditos para probar el conector. El plan y lo que está pendiente de verificar están en [references/herramientas.md](references/herramientas.md#opusclip).

## Qué decir al cerrar cada paso

En cada entrega incluye el enlace que se abre en el celular, la duración elegida o real, y el punto de control en el que está el video. Si una herramienta no pudo hacer una parte, di el límite concreto y entrega lo que sí quedó hecho.
