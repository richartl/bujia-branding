# Recraft en la skill de Bujía

Complemento de la sección de ayudantes en [SKILL.md](../SKILL.md). El conector MCP es `user-Recraft`. Antes de la primera llamada, inspecciona el esquema vigente de las herramientas: los nombres de modelos y parámetros pueden cambiar. Esta nota describe el uso verificado en el conector; no sustituye la [guía visual](../../../../BRAND_GUIDELINES.md) ni el [protocolo de edición](../../../../docs/IMAGE_EDITING.md).

No uses estas herramientas para probar el conector ni para gastar créditos sin un encargo concreto.

## Cómo pasar imágenes del repositorio

Las herramientas aceptan una URL HTTP o HTTPS pública (`input_image_url`, `input_image_urls`, `input_style_images_urls`) en PNG, JPEG, WEBP o SVG. El repositorio es privado, así que una ruta de GitHub o de `raw.githubusercontent.com` no sirve como URL pública.

1. Obtén los bytes del archivo exacto (maestra, variante o referencia) y comprueba que puedes verlo.
2. Llama a `request_upload_url`, envía los bytes con PUT a la URL devuelta y usa el `image_url` resultante.
3. Si no puedes ver o subir una referencia necesaria, pide al propietario que la adjunte antes de generar.

Para un estilo personalizado, entrega de 1 a 5 imágenes que ejemplifiquen el lenguaje gráfico del encargo, en el orden de prioridad de la guía visual.

## Paleta y tipografía

En el prompt cita los colores confirmados de [identity/colors.md](../../../../identity/colors.md) o de la maestra usada. El óvalo de Bujía conserva los colores de su [archivo maestro](../../../../masters/logo/bujia-oval-logo-v1.0.0-red-cream.md). No inventes códigos HEX ni paletas genéricas.

No pidas al modelo que invente tipografía. La rotulación confirmada y el logo se componen después, con maestros o con Canva.

## Mapa de herramientas

| Necesidad | Herramienta | Notas |
| --- | --- | --- |
| Imagen nueva a partir de un prompt | `generate_image` | Usa `input_style_id` cuando haya estilo de Bujía. `n` de 1 a 6 en una sola llamada si el propietario pidió varias propuestas; guarda cada una en un archivo independiente. El formato de salida lo define el modelo (`_raster` o `_vector`) y `image_size` es una relación de aspecto, no un tamaño en píxeles. |
| Transformar una fuente con fuerza controlada | `image_to_image` | Requiere `prompt` y `strength` (0.0 a 1.0). En `CONTROLLED_VARIATION` empieza por un valor bajo o medio (alrededor de 0.3 a 0.6) para no alejarte de la fuente. |
| Editar por instrucción o combinar varias referencias | `image_edit` | Describe el cambio. Admite varias imágenes de entrada. Puede usar modelos externos, que no aceptan estilos personalizados. |
| Variantes de una imagen | `variate_image` | Requiere `image_size`. Cada variante es un archivo nuevo. |
| Rellenar una zona enmascarada | `inpaint_image` | Preferible en `STRICT_EDIT` cuando el cambio está localizado. |
| Borrar una zona enmascarada | `erase_region` | Rellena con el fondo de forma contextual, sin un prompt de contenido nuevo. |
| Quitar el fondo | `remove_background` | Útil para siluetas de stickers. Comprueba la transparencia real y que logo e Instagram queden en una sola pieza. |
| Sustituir o generar fondo | `replace_background`, `generate_background` | El fondo nuevo también debe respetar paleta y restricciones de acabado. |
| Ampliar con nitidez | `crisp_upscale` | Preferido. El original debe respetar el límite de tamaño que indique la herramienta. |
| Ampliar con invención de detalle | `creative_upscale` | Evítalo salvo petición expresa. |
| Convertir raster a vector | `vectorize_image` | Compara el SVG con la fuente. Un PNG transparente no es un vector. |
| Crear un estilo a partir de referencias | `create_style` | Es gratuito. Confirma con el propietario las imágenes y el nombre. Puedes marcarlo como `private`. Devuelve un `style_id`. |
| Consultar estilos | `list_styles`, `get_style`, `list_basic_styles` | Busca primero un estilo ya creado para Bujía antes de crear otro. |
| Elegir modelo | `suggest_model` | Orienta, pero el encargo y el estilo mandan. Para SVG pide un modelo `_vector`. |
| Subir un archivo local | `request_upload_url` | Paso previo cuando no hay URL pública. |
| Kit de marca conversacional | `call_agent` | No lo uses para inventar identidad de Bujía. Si el agente de Recraft hace una pregunta, retransmite la respuesta del propietario; no decidas por él. |
| Animar una imagen | `image_to_video` | Solo con petición expresa de motion de una imagen fija. Un video de redes a partir de clips sigue la [skill de video](../../bujia-video/SKILL.md). |
| Cuenta y planes | `get_user`, `select_workspace`, `subscription_plans` | Consulta de cuenta. El Design Agent de `call_agent` se cobra en la cuenta personal aunque haya un workspace activo. |
| Borrar un estilo | `delete_style` | Irreversible. Requiere autorización expresa. |

## Modelos

Prefiere un modelo Recraft (`recraftv4_1` u otro compatible con el `style_id`). Un estilo `_raster` se usa con un modelo `_raster`; un estilo `_vector`, con un modelo `_vector`. `recraftv4_1_flash_v2_raster` no tiene variante vectorial ni admite estilos personalizados.

Los modelos externos listados por el conector (por ejemplo de otras familias de generación) producen solo raster y no aceptan `input_style_id`. Evítalos cuando el objetivo sea conservar el lenguaje gráfico de las maestras.

## Después de generar

Descarga el resultado, guárdalo como archivo nuevo en `drafts/` y completa la ficha de variante o de diseño. Registra herramienta, modelo, `style_id`, referencias subidas y modalidad. Sigue el versionamiento, el checklist y la aprobación del propietario. Afirma únicamente lo que ejecutaste y verificaste.
