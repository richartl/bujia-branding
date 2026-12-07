---
name: bujia-branding
description: Aplica la identidad gráfica de Bujía Project Music al organizar imágenes maestras, generar o editar ilustraciones, cambiar colores, preparar variantes, diseñar stickers, flyers, posters, carruseles de Instagram, playeras, totebags, gorras, señalética y merchandising o adaptar recursos a serigrafía e impresión. Incluye el uso de Recraft y otros ayudantes para crear imágenes que conserven el lenguaje gráfico del taller y no parezcan generadas por IA.
---

# Branding de Bujía

Sigue la secuencia de [AGENTS.md](../../../AGENTS.md). Consulta la [guía visual](../../../BRAND_GUIDELINES.md) para la jerarquía de referencias, el color, la preservación del estilo y las restricciones de acabados. Busca las fuentes reales en el [catálogo](../../../CATALOG.md) y aplica la [protección de maestras](../../../masters/README.md).

Antes de elegir fotos, videos o ilustraciones del Drive de bujiaprojectmusic@gmail.com, lee las [convenciones de recursos](../../../recursos/CONVENCIONES.md) y el [catálogo del Drive](../../../recursos/catalogo.jsonl). Esos binarios no se copian al repositorio.

El [protocolo](../../../docs/IMAGE_EDITING.md) define `STRICT_EDIT`, `CONTROLLED_VARIATION` y `CREATIVE_GENERATION`. Usa las [plantillas de prompts](../../../prompts/) internamente. Consulta [versionamiento](../../../docs/VERSIONING.md), [revisión](../../../docs/APPROVAL_CHECKLIST.md), [aprobación y registro](../../../docs/ASSET_WORKFLOW.md) y [producción](../../../docs/PRINT_PRODUCTION.md) según el trabajo.

Para usar estas instrucciones sin activación automática o resolver el acceso a imágenes, sigue la [guía de inicio](../../../docs/GETTING_STARTED.md).

Aplica la [regla de congruencia y variedad de instrumentos](../../../docs/IMAGE_EDITING.md#congruencia-de-la-escena-y-variedad-de-instrumentos) y revisa la imagen antes de mostrarla.

Aplica la [regla de entrega de propuestas](../../../docs/IMAGE_EDITING.md#entrega-de-propuestas) y muestra cada imagen al propietario para revisión.

Antes de preparar la imagen, aplica la [regla de destino del diseño](../../../docs/IMAGE_EDITING.md#destino-del-diseño).

Usa `@bujiaprojectmusic` como cuenta oficial en las piezas del taller y sus fichas públicas. Comprueba que esté escrito exactamente así y que se lea al tamaño final.

Para todo sticker aplica la regla de [logo e Instagram](../../../docs/IMAGE_EDITING.md#logo-instagram-y-silueta-de-stickers) y elige el [formato de corte](../../../docs/IMAGE_EDITING.md#formato-de-corte) siguiendo el pedido del propietario.

Para cualquier diseño de fachada, consulta la [regla de fachada actual](../../../BRAND_GUIDELINES.md#fachada-actual).

## Carruseles

Cuando Ricardo pida un carrusel, unos slides, una story, un reel o un post, sigue la [guía](../../../social/carrusel/GUIA.md): entrevista corta, ficha en Notion en cuanto termina, y guion, slides o publicación solo cuando él acepte pasar de etapa. El tono de salida del carrusel es humor; si el post es informativo, le ayudas a ordenar los puntos sin inventar datos ni precios.

Las reglas aprendidas en el carrusel «te hace más guapo/a» están en [references/carruseles.md](references/carruseles.md). Fotos reales del catálogo del Drive, sin stickers ni jirafa salvo que Ricardo los pida, el chiste o el punto en la propia foto, y publicación solo en Instagram con su visto bueno sobre la vista previa final. Para armar los slides (humor, informativo o un aviso del taller) con las fuentes, los colores y el logo exactos, usa la [herramienta de piezas de redes](../../../social/herramientas/README.md).

Para una historia de un artículo en venta, usa la [plantilla story-venta](../../../social/plantillas/story-venta/README.md). Misma regla de fotos reales: léelas en las convenciones antes de elegirlas. Sin stickers, sin jirafa y sin imágenes generadas. El sticker de enlace y la música se agregan en la app. No publiques si el texto dice «vendido».

## Ayudantes de generación e ilustración

El protocolo de edición manda: elige la modalidad y el método menos invasivo. Un ayudante generativo no sustituye una edición localizada ni la decisión del propietario. Los detalles de Recraft están en [references/recraft.md](references/recraft.md).

### Cuándo usar cada ayudante

- **Edición manual o de píxeles y vectores.** Preferida en `STRICT_EDIT` cuando baste una máscara, un cambio de color, un recorte o una composición con archivos existentes.
- **Recraft** (conector MCP `user-Recraft`). Preferido para `CREATIVE_GENERATION` y `CONTROLLED_VARIATION` cuando haga falta generar o transformar con las referencias del repositorio. Sirve también para vectorizar, recortar el fondo y ampliar. Inspecciona el esquema actual de las herramientas antes de llamarlas. No gastes créditos para probar ni para una tarea que aún no tiene un encargo claro.
- **Generación de imagen integrada.** Úsala si Recraft no está disponible o para un borrador rápido. Aplica las mismas referencias, paleta y restricciones. El resultado no es una maestra hasta que el propietario lo apruebe.
- **Canva** (conector MCP `user-Canva`). Úsalo para composición, tipografía confirmada, formatos de redes y ensamblar recursos ya aprobados. No inventes con Canva la ilustración base cuando Recraft o una edición localizada basten.

### Referencias y estilo en Recraft

Pasa referencias visuales reales, no solo una descripción. El repositorio es privado: no trates sus URLs internas como públicas. Sube cada imagen necesaria con `request_upload_url` y entrega esa URL a la herramienta.

Respeta el orden de prioridad de la [guía visual](../../../BRAND_GUIDELINES.md). Prefiere ilustraciones humanas originales y maestras aprobadas. Los colores salen de [identity/colors.md](../../../identity/colors.md) y del logo maestro; no inventes códigos HEX. Una pieza nueva sin maestra de origen usa la [paleta oficial](../../../identity/colors.md#paleta-oficial) y las [fuentes oficiales](../../../identity/typography.md#fuentes-oficiales); los mismos valores están en [brand.yaml](../../../brand.yaml).

Si ya hay un `style_id` de Recraft registrado para las referencias del encargo, úsalo en `input_style_id` y omite `input_style`. Si no, propone al propietario las imágenes fuente (de 1 a 5) y el nombre, crea el estilo con `create_style` —es gratuito, pero queda en su cuenta— y anota el `style_id` en la ficha, junto con el modelo. Prefiere un modelo Recraft; los modelos externos del conector no admiten estilos personalizados.

### Herramientas de Recraft

- Generar: `generate_image`. Transformar con fuerza controlada: `image_to_image` (un `strength` bajo o medio conserva mejor la fuente). Editar por instrucción o combinar referencias: `image_edit`. Variantes: `variate_image`.
- Edición localizada: `inpaint_image` o `erase_region` cuando haya máscara; son preferibles a regenerar toda la imagen.
- Fondo: `remove_background` o, según el encargo, `replace_background` y `generate_background`.
- Ampliar: `crisp_upscale` para nitidez. Evita `creative_upscale` salvo petición expresa: puede inventar detalle y acentuar el aspecto de IA.
- Vector: un modelo `_vector` cuando el destino pida SVG, o `vectorize_image` sobre un raster ya revisado. Compara el vector con la fuente; la conversión puede simplificar el trazo.
- Consultas: `list_styles`, `list_basic_styles`, `get_style`, `suggest_model`. No uses `call_agent` para inventar un kit de marca: la identidad ya está en este repositorio. `image_to_video` solo si el propietario pide motion de una imagen fija. Un video de redes a partir de clips sigue la [skill de video](../bujia-video/SKILL.md). No borres estilos con `delete_style` sin autorización.

### Lista de control del prompt

El prompt interno sigue la [plantilla de Recraft](../../../prompts/recraft-generation.md) y la plantilla de la modalidad. Salvo autorización expresa, exige:

- Trazos orgánicos e imperfectos, colores planos, paleta limitada, textura de serigrafía o impresión y carácter artesanal.
- Nada de brillos inventados, degradados, render 3D, luces cinematográficas, sombras suaves nuevas, simetría artificial ni caricatura digital genérica.
- No generes tipografía, lemas ni el logo con el modelo. Compón el [logo ovalado maestro](../../../masters/logo/bujia-oval-logo-v1.0.0-red-cream.md) y la rotulación confirmada (Canva o wordmarks aprobados). Si un letrero forma parte de la escena, indícalo y somete la letra al propietario.
- No apliques un estilo punk genérico. Aprende el de las maestras del encargo.
- Entrega una propuesta por archivo, según la [regla de entrega](../../../docs/IMAGE_EDITING.md#entrega-de-propuestas).

### Guardado y aprobación

El resultado de cualquier ayudante es un archivo nuevo en [drafts](../../../drafts/), con ficha y origen según el [versionamiento](../../../docs/VERSIONING.md). En la ficha registra procedencia, modelo, herramienta, `style_id` si aplica, maestra y versión exacta de origen. Compara con la fuente, aplica el [checklist](../../../docs/APPROVAL_CHECKLIST.md) y presenta las desviaciones. Solo el propietario aprueba. El agente afirma únicamente lo que ejecutó y verificó.
