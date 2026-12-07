# Guía para armar un carrusel de Instagram

Para el asistente, cuando Ricardo diga que quiere un carrusel, unos slides o un post de varias imágenes. El tono de salida es humor a fondo. También puede ser informativo, y en ese caso le ayudas a ordenar el contenido: no te limitas a copiar lo que dijo.

No renderices los JPG hasta que él apruebe el plan. No publiques hasta que dé el visto bueno sobre la vista previa final. Publicar es solo Instagram.

Lo que ya existe y no se reescribe:

- Las reglas que salieron del carrusel «te hace más guapo/a» están en [references/carruseles.md](../../.agents/skills/bujia-branding/references/carruseles.md).
- La herramienta que compone texto, marcos, colores, fuentes y logo es [social/herramientas](../herramientas/README.md). Un YAML arma todo el carrusel.
- Plantillas: `carrusel-humor` (de 2 a 10 slides) y `carrusel-informativo` (de 3 a 10), junto a `aviso`. Las historias de un artículo en venta van por [story-venta](../plantillas/story-venta/README.md), no por aquí.
- Paleta, fuentes y contacto salen de [brand.yaml](../../brand.yaml). Las fuentes están en [identity/fonts](../../identity/fonts).
- Las fotos se eligen en el [catálogo del Drive](../../recursos/catalogo.jsonl), con las [convenciones](../../recursos/CONVENCIONES.md).

## Etapas en Notion

Este orden no se salta. Cada cambio de etapa se le pregunta a Ricardo antes de hacerlo. La ficha, al crearse, nace en `💡 Idea`.

La base es [💡 Ideas de carruseles y posts](https://app.notion.com/p/42f68c09dbee8101bd56c6641f79be8e). El mismo recorrido vale para una story, un reel o un post simple: cambia `Formato` (`Carrusel`, `Story`, `Reel/Video`, `Post simple`). Si Notion no está conectado, se lo dices y no sigues como si la ficha existiera.

1. **Entrevista.** La sección de abajo.
2. **Guardar la idea enseguida**, con la plantilla «Plantilla de idea». `Etapa`: `💡 Idea`. El título va en `Idea`. De la entrevista salen `Formato`, `Tono` (`Humor`, `Informativo` o `Mixto`), `Objetivo` (el más cercano: `Atraer clientes`, `Promo servicio`, `Educar`, `Comunidad/fanzine`, `Venta`), `Puntos clave`, `Fotos necesarias` y `Fecha idea` (ese día). `Slides` se llena si el número ya está claro. `Publicar el` y `Link pieza` se quedan vacíos hasta que él los diga. El cuerpo conserva los encabezados de la plantilla: Entrevista, Guion slide por slide, Caption y hashtags, Notas. Las respuestas van en Entrevista.
3. **Preguntas si el guion se escribe ahora o se queda anotado.** Si después, sigue en `💡 Idea`. Si ahora, pasas a `✍️ Guion en desarrollo`.
4. **El guion se arma con él** y se escribe en Guion slide por slide (la tabla de la sección 3) y en Caption y hashtags. Cuando lo aprueba, `Etapa` pasa a `✅ Guion listo` y `Slides` queda con el número.
5. **Preguntas si se arman los slides ahora.** Si sí, renderizas, le enseñas la vista previa y pones `🎨 Slides armados`. `Link pieza` es esa vista previa o el PR. Si no, se queda en `✅ Guion listo`.
6. **Publicar solo en Instagram**, y solo con su visto bueno explícito sobre esa vista previa. Entonces `Etapa` pasa a `📣 Publicado` y `Link pieza` apunta al post. Si deja caer la idea, `🗄️ Descartada`.

## 1. Entrevista

Pregunta poco en cada mensaje. Máximo seis preguntas en todo el encargo. No las sueltes de una vez y no pases a los slides si aún no sabes el tono.

### Primera tanda

Mándalas juntas.

1. **Tema.** De qué va, en una frase.
2. **Tono.** Humor a fondo, o informativo. Si duda, humor.
3. **Para qué.** Que escriban, que visiten el taller, que entiendan un servicio, o que se rían y se acuerden de la cuenta.

### Segunda tanda

Depende de la respuesta 2. No hagas las dos.

**Si es humor**

4. Qué chistes o puntos sí quiere, y cuál es el punchline. Si no tiene punchline, propón uno que diga la verdad del taller (el carrusel de «más guapo/a» cierra admitiendo que guapo/a no se garantiza) y espera su sí.
5. Qué fotos reales ya tiene, o cuáles recuerda en el Drive, que hagan gracia solas. Si un chiste no tiene cara, gesto o situación que se vea, ese chiste no entra hasta que haya foto.

**Si es informativo**

4. Qué tiene que quedar claro, en puntos sueltos, y qué no quiere prometer. Pregunta explícito por plazos, precios y garantías.
5. Qué sabe ya quien lo va a ver, y qué foto del taller enseña cada punto. Si un punto no se puede fotografiar, se dice con el texto y la foto se omite, o el punto se cae. No se inventa una ilustración.

### Tercera tanda

6. **Llamado.** Solo si el objetivo no es el de siempre. El cierre de siempre es WhatsApp `56 1862 2447`, el taller en Abasolo 105, Col. del Carmen, Texcoco, y `bujiaprojectmusic.com`. Si el post pide otra cosa (un horario, un servicio concreto), pregúntala aquí. Si no, el plan ya trae ese cierre y él lo corrige sobre la tabla.

### Cómo ayudas con el humor

- Ordena los chistes para que escalen: el segundo más específico que el primero, el último el que más se acerca al punchline.
- Si dos chistes dicen lo mismo, quédate con el que tenga mejor foto.
- Una foto de producto, sola, no carga un chiste. Lo aprendido en el carrusel del 2026-12-04 sigue valiendo: la foto tiene que hacer gracia y responder a esa frase. Una sola foto grande por slide es válida; no hace falta partir siempre en dos paneles.
- Un rótulo de sonido (`BZZZZ!`, `Plink!`) puede ir encima de la foto, como en esa pieza. Es un ruido, no una frase.

### Cómo ayudas con lo informativo

Le ayudas a decidir qué aprende la persona, no a escribir un manual.

- Escucha sus puntos con sus palabras. Propón el orden: gancho, problema, pasos o señales, un mito si él lo tiene, cierre.
- Una idea por slide. Si un punto trae un «y también», son dos slides o uno se queda fuera. Dile cuál dejaste fuera.
- Léele cada frase antes de dar el plan por cerrado. Si él no la dijo, no entra.
- Puedes apretar la redacción. No puedes agregar una causa, una marca de cuerdas, un plazo ni un precio.
- Si dice un número o un precio, repíteselo y pregunta si va en el slide. Si no lo dice, el slide se queda cualitativo: «depende de cuánto tocas», «el precio se ve con el instrumento en la mano».
- Un mito solo entra si los clientes repiten una idea equivocada y él quiere corregirla. Si se te ocurre uno, márcalo como propuesta y espera su sí. No rellenes el hueco del mito para llegar a 7 slides.
- El post tiene que servir para una decisión: traer el instrumento, o entender una sola cosa. Si hace falta un procedimiento largo, son dos carruseles.

## 2. Cuántos slides

El rango útil es de 3 a 10. Por debajo de 3 no hay gancho, idea y cierre. Por encima de 10 se parte en dos posts.

Siempre:

- El slide 1 es el gancho. Tiene que parar el dedo. No es un «hola» ni un logo solo.
- Cada slide del medio lleva una sola idea.
- El último es el cierre: WhatsApp `56 1862 2447`, visita al taller en Texcoco y `bujiaprojectmusic.com`. Uno de los tres puede llevar la voz. Los tres quedan en el slide o, si en el de humor el punchline ya está lleno, el sitio va en el campo `sitio` del cierre y en el caption.

**Humor, 4 a 6 slides.** Planteamiento, escalada, punchline.

| Slides | Cómo se reparten |
| --- | --- |
| 4 | Gancho, dos golpes, cierre. |
| 5 | Gancho, tres golpes, cierre. |
| 6 | Gancho, cuatro golpes, cierre. |

Un golpe puede ser una foto (`chiste-una-foto`) o dos paneles (`chiste-dos-paneles`). No agregues un slide que repite el chiste anterior. El carrusel aprobado de «más guapo/a» tiene 4 slides: es una pieza, no la medida obligatoria. La plantilla acepta de 2 a 10.

**Informativo, 5 a 8 slides.** Gancho, problema, pasos o tips, un mito si existe, cierre.

| Slides | Cómo se reparten |
| --- | --- |
| 5 | Gancho, problema, dos tips, cierre. Sin mito. |
| 6 | Gancho, problema, dos tips, mito, cierre. |
| 7 | Gancho, problema, tres tips, mito, cierre. |
| 8 | Gancho, problema, cuatro tips, mito, cierre. |

Si no hay mito, no lo inventes: el carrusel se queda en el renglón de arriba. El gancho puede adelantar el número («tres señales») solo si ese número es el de los tips que sí entran.

### Cuándo partir en dos posts

Dilo en el plan, antes de renderizar, y arma solo el primero hasta que él elija.

- Harían falta más de 10 slides para no meter dos ideas en uno.
- Hay dos tonos (un chiste y un cómo-se-hace). No se intercalan.
- Hay dos públicos y el gancho no puede ser los dos. Ejemplo: «cada cuánto cambiar cuerdas» y «señales de que tu guitarra necesita ajuste» son dos posts. El de las cuerdas no se publica con un plazo inventado: si Ricardo no dijo el intervalo, ese post espera.
- Hay más de seis tips. El primero son las señales. El segundo es qué pasa en el ajuste, o el cambio de cuerdas.
- Un slide necesitaría dos fotos que cuentan chistes distintos.

No partes un punchline a la mitad solo para que quede corto. 7 u 8 slides de un solo arco siguen siendo un post.

## 3. El plan, antes de renderizar

Se lo enseñas a Ricardo en una tabla. Esperas su sí o sus cortes. El YAML se escribe después.

Arriba de la tabla van tono, objetivo, audiencia en una línea, y el caption en borrador. La tabla:

| Slide | Rol | Texto | Foto | Nota visual |
| --- | --- | --- | --- | --- |
| 1 | gancho | la frase | qué tiene que verse, con id del catálogo si ya lo elegiste | plantilla y tipo, marco, qué no hacer |

- **Rol:** gancho, planteamiento, escalada, punchline, problema, paso, mito, cierre.
- **Texto:** la frase tal como va. Una mayúscula al inicio de cada texto. Sin `¡` ni `¿` de apertura. El cierre `!` o `?` sí puede ir. Lo que resalta en amarillo va entre asteriscos: `*ajuste*`.
- **Foto:** el archivo del Drive (id, nombre, `uso`, `licencia`) o «sin foto» o «falta, y cuál». En humor, di por qué esa foto hace gracia. En informativo, di qué punto enseña.
- **Nota visual:** el tipo de slide y un aviso corto (rótulo, enfoque, no usar el taller viejo).

El rol se traduce así al YAML, después del sí:

| Rol | Plantilla | `tipo` |
| --- | --- | --- |
| gancho de humor | carrusel-humor | `portada` |
| chiste de una foto | carrusel-humor | `chiste-una-foto` |
| chiste de dos tiempos | carrusel-humor | `chiste-dos-paneles` |
| punchline y cierre | carrusel-humor | `cierre` |
| gancho informativo | carrusel-informativo | `portada` |
| problema o tip | carrusel-informativo | `idea` |
| paso o señal numerada | carrusel-informativo | `paso` |
| mito | carrusel-informativo | `mito` |
| cierre informativo | carrusel-informativo | `cierre` |

En `paso` el número lo escribes tú (`1`, `2`, `3`). No es el número del slide: el paso 1 puede ser el slide 3.

## 4. Reglas

### Fotos

Solo fotos reales del catálogo del Drive. Antes de elegir una, lee `uso` y, si viene, `licencia` en [catalogo.jsonl](../../recursos/catalogo.jsonl). El vocabulario está en [CONVENCIONES.md](../../recursos/CONVENCIONES.md).

| `uso` | ¿Entra en el carrusel? |
| --- | --- |
| `anuncio-ok` | Sí. |
| `solo-organico` | Sí. El post es orgánico. |
| `sin-clasificar` | No, hasta que Ricardo clasifique ese archivo. |
| `solo-con-permiso-cliente` | No, salvo que en este post autorice ese archivo. |
| `sin-permiso-anuncios`, `no-usar`, `solo-fanzine`, `referencia-externa`, `n/a` | No. |

Si `tags.licencia` existe y dice `sin definir`, no uses el archivo, salvo que `fuente` sea `propio` o `equipo` y el `uso` de la tabla lo permita. Si la licencia no cubre este post, no entra. Si el campo no viene y la foto es del taller con un `uso` permitido, basta el `uso`.

No entran `fuente` `ia-generado` ni `hibrido`. No entran imágenes generadas, stickers ni la mascota jirafa, salvo que Ricardo los pida en este encargo. No uses `IMG_3223` ni `IMG_3224` (local anterior).

Cada foto tiene que ser graciosa (humor) o enseñar el punto de ese slide (informativo). Una guitarra bonita que no muestra el trasteo, la acción o la afinación no sirve para ese slide: lo dices y pides otra. Si el catálogo no tiene la foto, el plan se queda en «falta» y no rellenas con IA ni con un banco de imágenes.

El carrusel del 2026-12-04 usó stock de Pexels y así se queda, con su `FUENTES.md`. Ese stock no es el camino de un carrusel nuevo.

Los binarios del Drive no se copian al repositorio. Para renderizar, bájala a la carpeta de la pieza o a un temporal y apunta el YAML ahí. En `FUENTES.md` de la pieza anota id, ruta, `uso`, `licencia` y crédito.

### Texto

Español. En cada texto que redactas (título, chiste, tip, bajada, punchline, caption):

- No abras con `¡` ni con `¿`.
- Una sola mayúscula, la del inicio de ese texto. La frase que sigue a un punto también va en minúscula.
- El `!` y el `?` de cierre sí pueden ir.
- WhatsApp, dirección y cuenta salen de `contacto` en `brand.yaml` y se dejan como están ahí.

En el JPG, los títulos de la plantilla se ven en mayúsculas (Londrina Solid). El cuerpo informativo se lee en Courier Prime, con las mayúsculas del YAML. No pelees con la plantilla para que el título salga en minúsculas.

No inventes datos ni precios. Si no está en lo que Ricardo dijo, no está en el slide.

### Caption y hashtags

Van en `caption.txt`. El comando los revisa.

- La única mayúscula del caption es la primera letra. El resto en minúscula, hashtags incluidos.
- Sin `¡` ni `¿` de apertura. El `!` de cierre sí.
- Hashtags en minúscula, máximo 30. Siglas también en minúscula: `whatsapp`, no `WhatsApp`.
- Incluye `@bujiaprojectmusic`.
- El WhatsApp, la dirección o el sitio entran cuando el post invita a escribir o a ir.

### Publicar

Solo en Instagram, en `@bujiaprojectmusic`. Esa cuenta comparte sola a la Página de Facebook. No armes un post de Facebook.

Hace falta el visto bueno explícito de Ricardo sobre la vista previa final (los JPG). Aprobar el plan, guardar la pieza o marcarla en el catálogo no es ese visto bueno. Ese visto bueno es el que pasa la ficha a `📣 Publicado`. La herramienta no publica.

Cuando él acepta la vista previa, la pieza va al Drive en `40 Producido/Por publicar/AAAA-MM-DD_pieza_tema`. El detalle y el id de carpeta están en [references/carruseles.md](../../.agents/skills/bujia-branding/references/carruseles.md). Publicar en Instagram sigue siendo otro sí.

## 5. Del plan al JPG

Desde la raíz del repositorio, con `npm install` ya corrido en `social/herramientas`:

```bash
H=social/herramientas/bujia_social.mjs
node $H validar ruta/pieza.yaml
node $H armar ruta/pieza.yaml -o /tmp/carrusel-tema
node $H caption ruta/caption.txt
```

`armar` escribe `slide-1.jpg`, `slide-2.jpg`… de 1080 × 1350 y copia el caption. Abre los JPG y revísalos antes de enseñárselos. Si un texto no cabe, el comando falla y nombra el slide y el campo: se acorta la frase, no se baja la regla.

`*palabra*` sale en amarillo. Entrecomilla esos textos en el YAML. Un asterisco suelto se escribe `\*`.

WhatsApp, dirección, sitio y cuenta salen de `brand.yaml` si no los escribes. En el cierre de humor el sitio es opcional: si no lo pones, el slide queda como el carrusel aprobado; si lo pones, entra bajo la dirección. En el informativo el sitio entra siempre.

Los dos planes de abajo ya están en YAML y se pueden renderizar. Sus fotos son los marcadores planos de [carrusel-humor/ejemplo/fotos](../plantillas/carrusel-humor/ejemplo/fotos) (dicen «FOTO»). No son del taller y no se publican.

```bash
node $H armar social/plantillas/carrusel-humor/ejemplo-excusas/pieza.yaml -o /tmp/carrusel-excusas
node $H armar social/plantillas/carrusel-informativo/ejemplo/pieza.yaml -o /tmp/carrusel-ajuste
```

## 6. Ejemplo de humor

Cinco slides. Planteamiento, tres golpes, punchline. Demuestra que `carrusel-humor` no está fijo en los 4 del carrusel aprobado.

Tono: humor. Objetivo: que se rían y se acuerden de traer la guitarra. Audiencia: quien toca y pospone el servicio.

Caption:

```
Excusas para no traer tu guitarra al taller: te gusta como trastea, la afinación es un efecto y los trastes planos le dan personalidad. spoiler: está pidiendo servicio!

agenda por whatsapp al 56 1862 2447, date una vuelta al taller en texcoco o entra a bujiaprojectmusic.com.

@bujiaprojectmusic

#bujiaprojectmusic #taller #guitarras #bajos #lutheria #texcoco #setup
```

| Slide | Rol | Texto | Foto | Nota visual |
| --- | --- | --- | --- | --- |
| 1 | gancho | Excusas para no traer tu guitarra al *taller* | Dos fotos del taller: guitarras que se ven desentendidas, o una cara de «yo no fui». En este archivo de muestra, los marcadores `vertical-1` y `vertical-2`. | `portada`. El encabezado de los slides de chiste repite la misma frase. |
| 2 | planteamiento | Es que así me gusta, dice, mientras el traste cinco suena a *matraca* | Una cara reaccionando a un trasteo feo. El marcador no la tiene. | `chiste-una-foto`, marco coral. |
| 3 | escalada | La afinación inestable es mi *efecto* favorito / Esos trastes planos le dan *personalidad* | Arriba, alguien perdido afinando. Abajo, una cara o un gesto, no un close-up mudo de trastes. | `chiste-dos-paneles`. Marcos coral y jade. Rótulo `Plink!` en el segundo. |
| 4 | escalada | Ya la voy a llevar, pero después del próximo *show* | Alguien posponiendo, con gesto claro. | `chiste-una-foto`, marco amarillo. |
| 5 | punchline y cierre | Tu guitarra no está vintage. está *pidiendo* servicio! | Equipo actual en Texcoco, con las camisas de Bujía. No `IMG_3223` ni `IMG_3224`. | `cierre`, con `sitio: bujiaprojectmusic.com`. |

El YAML es [ejemplo-excusas/pieza.yaml](../plantillas/carrusel-humor/ejemplo-excusas/pieza.yaml).

## 7. Ejemplo informativo

Siete slides: gancho, problema, tres señales, mito, cierre. Tema: señales de que tu guitarra necesita ajuste. No dice cada cuánto, ni un precio. Es un plan de muestra para ver el formato. Las frases son lenguaje de taller, no una ficha que Ricardo ya haya dictado: antes de publicarlo, él confirma cada una.

Tono: informativo. Objetivo: que reconozca las señales y traiga la guitarra. Audiencia: quien toca y cree que «así suena».

Caption:

```
Tu guitarra avisa cuando necesita ajuste: trastea en una zona, no se queda afinada o la acción te cansa la mano. un ajuste no es solo bajar cuerdas.

agenda por whatsapp al 56 1862 2447, pásate al taller en abasolo 105, col. del carmen, texcoco, o entra a bujiaprojectmusic.com. el precio se ve con el instrumento en la mano.

@bujiaprojectmusic

#bujiaprojectmusic #taller #guitarras #ajuste #setup #lutheria #texcoco
```

| Slide | Rol | Texto | Foto | Nota visual |
| --- | --- | --- | --- | --- |
| 1 | gancho | Señales de que tu guitarra necesita un *ajuste*. Bajada: Tres señales de que ya toca un ajuste, antes de echarle la culpa a las cuerdas. | Guitarra en el banco, con el mástil a la vista, viéndose que le falta trabajo. Marcador `vertical-1`. | `portada`, etiqueta «Del taller», marco coral. |
| 2 | problema | Suena, pero *pelea*. Trastea en un tramo, se desafina al rato o la mano se cansa antes que la rola. eso ya es trabajo de ajuste, no de aguantarse. | Una mano forcejeando o una cara de pelea con el instrumento. Marcador `horizontal-1`. | `idea`, etiqueta «El problema», marco jade. |
| 3 | paso | 1. Trastea en *una* zona. Si zumba en los primeros trastes o solo arriba, el mástil, un traste alto o la acción piden revisión. no es un estilo. | Close-up de una zona del diapasón donde se vea el encuentro cuerda-traste. Marcador `horizontal-2`. | `paso`, etiqueta «Señal», marco coral. |
| 4 | paso | 2. No se queda *afinada*. Cuerdas nuevas, bien estiradas, y aun así se va. conviene mirar cejuela, clavijas y octavación antes de culpar al puente. | Alguien volviendo a afinar, con el gesto de que no se queda. Marcador `vertical-1`. | `paso`, marco jade. |
| 5 | paso | 3. La acción te *cansa*. Si hay que apretar de más para que suene limpio, o las cuerdas quedan tan bajas que trastean, la altura ya no está a tu mano. | Perfil de la altura de las cuerdas, alta o pegada al diapasón. Marcador `horizontal-1`. | `paso`, marco amarillo. |
| 6 | mito | Se dice: Un ajuste es nada más bajar las cuerdas hasta que dejen de estorbar. En el taller: Se revisa el mástil, la cejuela, los trastes y la octavación. bajar a ciegas suele empeorar el trasteo. | Sin foto. El mito es una frase, no una toma. Una foto del banco solo entraría si se lee como proceso. | `mito`. Fondo de la marca, dos bloques. |
| 7 | cierre | Tráela y la *revisamos*. El precio se cotiza en el taller, con el instrumento en la mano. | Fachada o equipo del taller actual de Texcoco. Marcador `horizontal-2`. | `cierre`. WhatsApp, dirección, sitio y cuenta salen de `brand.yaml`. |

El YAML es [carrusel-informativo/ejemplo/pieza.yaml](../plantillas/carrusel-informativo/ejemplo/pieza.yaml).

«Cada cuánto cambiar cuerdas» no está en este post. Sería el segundo, y ningún slide diría «cada tres meses» ni un precio de encordado hasta que Ricardo lo diga.
