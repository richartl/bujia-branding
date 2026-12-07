# Bujía Project Music

Repositorio privado de identidad gráfica del taller de construcción, mantenimiento y personalización de guitarras y bajos en Texcoco, México. GitHub es la fuente de verdad para los originales, sus fichas, el catálogo y el historial.

Para empezar, coloca tus imágenes en [inbox](inbox/) o adjúntalas al agente y pídele que las incorpore. Si una imagen ya es una maestra, indica expresamente que la apruebas como tal y comunica su procedencia si la conoces. Consulta la [guía de inicio](docs/GETTING_STARTED.md) para usar Codex, ChatGPT, Claude u otro agente.

| Ruta | Uso |
| --- | --- |
| [masters](masters/) | Originales de identidad reutilizables con aprobación explícita. |
| [identity](identity/) | Registros de paleta, tipografía, estilo y personajes. |
| [brand.yaml](brand.yaml) | Paleta, fuentes y formatos oficiales, para que un script los lea. |
| [references](references/) | Referencias complementarias organizadas por tema, con fuente y derechos cuando se conozcan. |
| [inbox](inbox/) | Archivos nuevos pendientes de clasificación. |
| [drafts](drafts/) | Propuestas de identidad y modificaciones aún pendientes. |
| [designs](designs/) | Proyectos organizados por aplicación. |
| [approved](approved/) | Índice mediante enlaces a versiones de diseño aprobadas. |
| [exports](exports/) | Derivados preparados para un medio específico. |
| [archive](archive/) | Recursos retirados que se conservan por su valor histórico. |
| [docs](docs/) | Procedimientos de incorporación, edición, revisión, recuperación e impresión. |
| [prompts](prompts/) | Plantillas de trabajo para agentes. |
| [templates](templates/) | Fichas de maestras, variantes y diseños. |
| [.agents/skills](.agents/skills/) | Protocolo especializado portable: imagen y video. |
| [video](video/) | Directrices, plantillas y flujo de videos cortos. Los clips viven en Drive. |
| [recursos](recursos/CONVENCIONES.md) | Convenciones, catálogo e ids del Drive de bujiaprojectmusic. Sin binarios. |
| [social](social/) | Carruseles y piezas de redes. La copia de trabajo también está en Drive. |

Consulta el [catálogo](CATALOG.md), la [guía visual](BRAND_GUIDELINES.md) y el [historial documental](CHANGELOG.md). Los agentes comienzan por [AGENTS.md](AGENTS.md).

Las referencias se agrupan por cultura punk, ilustración, serigrafía, fanzines, fotografía y tableros visuales. Los proyectos de diseño se agrupan por stickers, playeras, totebags, gorras, flyers, posters, señalética, empaque y redes sociales. La carpeta `references` dentro de la skill queda disponible para material complementario específico del protocolo. Las reglas vigentes se consultan en los documentos enlazados por la skill.

## Carruseles

Los carruseles aprobados viven en [social/carruseles](social/carruseles/). Para armar uno nuevo, el asistente sigue la [guía](social/carrusel/GUIA.md): entrevista, número de slides, plan y render. Las reglas aprendidas en el carrusel de humor están en la [skill de branding](.agents/skills/bujia-branding/references/carruseles.md). Las plantillas `carrusel-humor` y `carrusel-informativo` se arman con la [herramienta de redes](social/herramientas/README.md). Se publican en Instagram solo con el visto bueno de Ricardo.

## Historias de venta

La plantilla de una historia de Instagram (1080 × 1920) para un artículo en venta está en [social/plantillas/story-venta](social/plantillas/story-venta/README.md). La variante por defecto es la punk, la del bajo Ibanez. Se publica solo con el visto bueno de Ricardo.

## Recursos en Drive

Fotos, videos, ilustraciones, referencias y piezas terminadas viven en el Drive de bujiaprojectmusic@gmail.com. Aquí están las [convenciones](recursos/CONVENCIONES.md), el [catálogo](recursos/catalogo.jsonl) y los [ids de carpeta](recursos/folder_ids.json). Esos binarios no se agregan al repositorio. Antes de elegir material, un agente lee las convenciones.

## Videos

Los clips llegan a [00 Entrada](https://drive.google.com/drive/folders/1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ) y los videos terminados quedan en [40 Producido/Videos](https://drive.google.com/drive/folders/15SBXfSzoYQUTGFSryT4cIoCKa9PZOD1h). Este repositorio guarda las reglas, las plantillas y los [scripts de ingesta](video/ingesta/README.md). El flujo está en [video/README.md](video/README.md) y la skill en [.agents/skills/bujia-video/SKILL.md](.agents/skills/bujia-video/SKILL.md).

## Catálogo visual

El [catálogo de recursos](CATALOG.md) alimenta un sitio de GitHub Pages con los recursos aprobados. Las categorías aparecen cuando tienen contenido. Cada recurso muestra una versión de ejemplo y cuántas versiones aprobadas tiene. Su ficha reúne las variantes y permite descargar o compartir cada una.

Para probarlo localmente, instala Pillow 12.2.0 y ejecuta `python site/build.py /tmp/bujia-catalog-preview` desde la raíz con un directorio de destino nuevo o vacío. Sirve el resultado con `python -m http.server --directory /tmp/bujia-catalog-preview` y abre el catálogo en el navegador.

En **Settings → Pages**, selecciona **GitHub Actions** como origen. El flujo **Catálogo en GitHub Pages** despliega desde `main` con la visibilidad configurada en Pages. La publicación incluye las miniaturas, la información y los archivos descargables de las versiones aprobadas.
