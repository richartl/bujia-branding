# Historial

## Historias de venta

- Se añadió [social/plantillas/story-venta](social/plantillas/story-venta/README.md): una historia de Instagram de 1080 × 1920 para un artículo en venta, a partir de un YAML. La variante punk es la de la historia del bajo Ibanez. Los colores, las fuentes y el logo salen de [brand.yaml](brand.yaml).

## Recursos del Drive

- Se añadieron las [convenciones](recursos/CONVENCIONES.md), el [catálogo](recursos/catalogo.jsonl) (529 fichas) y los [ids de carpeta](recursos/folder_ids.json). Las fotos, los videos y las ilustraciones siguen en el Drive de bujiaprojectmusic@gmail.com.
- La ingesta deja los clips en 00 Entrada. Un archivo nuevo se reconoce por nombre y tamaño en el registro, así se puede mover sin volver a bajarlo. Al clasificarse pasa a `10 Material/AAAA/MM`. El video terminado va a 40 Producido/Videos. Los ids no cambiaron.
- Los scripts de esa corrida están en [video/ingesta](video/ingesta/README.md). No se versionan `config.env`, `rclone.conf`, cookies, `state/` ni `logs/`.

## Identidad

- Ricardo confirmó el 2026-12-07 la paleta oficial (negro, crema, coral, amarillo y tres colores de apoyo) y las fuentes oficiales: Londrina Solid Black para titulares, Sedgwick Ave para el acento gestual y Courier Prime para datos. Quedaron en [identity/colors.md](identity/colors.md), [identity/typography.md](identity/typography.md) y, para scripts, en [brand.yaml](brand.yaml).
- Los carruseles y los subtítulos de video pasan a la paleta y las fuentes oficiales. El carrusel ya aprobado conserva Anton.
- Los rótulos del logo ovalado y de los wordmarks quedaron registrados como dibujados a mano. Se midieron los colores del logo maestro.

## Carruseles de humor e informativos

- La [guía](social/carrusel/GUIA.md) es el paso a paso para un carrusel nuevo: entrevista, cuántos slides, plan para Ricardo y render. Cubre humor e informativo.
- Se añadió la plantilla `carrusel-informativo` (1080 × 1350, de 3 a 10 slides) junto a `carrusel-humor`. Un YAML arma portada, idea, paso numerado, mito y cierre. `carrusel-humor` ya aceptaba de 2 a 10 slides; el plan de 5 slides en `ejemplo-excusas` lo deja a la vista, y el cierre puede llevar el sitio si la pieza lo escribe.
- `contacto.sitio` en [brand.yaml](brand.yaml) es `bujiaprojectmusic.com`.
- La guía ahora deja el carrusel (y una story, un reel o un post simple) en [💡 Ideas de carruseles y posts](https://app.notion.com/p/42f68c09dbee8101bd56c6641f79be8e). Cada cambio de etapa se le pregunta a Ricardo.

## Carruseles

- Se registró el carrusel aprobado «Por qué traer tu instrumento a Bujía te hace más guapo/a» en [social/carruseles/2026-12-04-bujia-te-hace-mas-guapo](social/carruseles/2026-12-04-bujia-te-hace-mas-guapo/README.md). Sigue pendiente de publicar.
- La skill de branding ahora tiene las reglas de carruseles de humor: fotos reales, sin stickers ni jirafa salvo pedido, y publicación en Instagram solo con el visto bueno de Ricardo.
- Se añadió [social/herramientas](social/herramientas/README.md): un comando que arma carruseles de humor y avisos del taller (JPG de 1080 × 1350) a partir de un archivo de especificación, con las fuentes, los colores y el logo de [brand.yaml](brand.yaml). Las fotos siguen siendo reales y las elige el agente. Trae las plantillas `carrusel-humor` y `aviso` en [social/plantillas](social/plantillas/carrusel-humor/ejemplo/pieza.yaml), las fuentes oficiales en [identity/fonts](identity/fonts) y la clave `contacto` en `brand.yaml`.

## Videos cortos

- Se documentó la ingesta de clips en [video/INGESTA.md](video/INGESTA.md). Ricardo graba al álbum «Bujia», el iPhone sube a iCloud y el asistente copia a Entrada solo cuando él lo pide.
- El paso 0 de video ahora comprueba las carpetas por id y por dueño, no por cuenta conectada: sirve el Drive del taller o una cuenta con Entrada y Salida compartidas. Entrada se llama hoy `00 Entrada`.
- Se añadió la skill de video, las directrices y las plantillas para producir videos de redes a partir de clips de iPhone.
- Se añadió [video/herramientas](video/herramientas/README.md): un script de línea de comandos que analiza los clips, propone una lista de cortes y arma el video vertical con el cierre del logo. La lista de cortes manda.
- Las carpetas quedan fijas en el Drive de bujiaprojectmusic@gmail.com: Bujia Video, Entrada y Salida. El agente comprueba ese Drive antes de empezar y publica solo con el visto bueno de Ricardo.

## Ayudantes de generación

- Se documentó en la skill el uso de Recraft, de la generación integrada y de Canva para crear o transformar ilustraciones sin abandonar el protocolo de referencias, versionamiento y aprobación.
- Se añadió una plantilla de prompt para Recraft y una referencia de sus herramientas.

## Estructura inicial

- Se establecieron el catálogo, la guía visual, las instrucciones para agentes y las fichas de recursos.
- Se documentaron la incorporación, el control de versiones, la aprobación y la preparación para impresión.
