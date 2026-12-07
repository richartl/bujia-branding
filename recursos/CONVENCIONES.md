# Convenciones de recursos Bujía (Drive de bujiaprojectmusic@gmail.com)

Fecha: 2026-12-04. Todo vive en la unidad de **bujiaprojectmusic@gmail.com**. Un archivo vive en **un solo** lugar; el catálogo ([catalogo.jsonl](catalogo.jsonl)) lo referencia por id de Drive. Los ids de carpeta están también en [folder_ids.json](folder_ids.json).

Estas fichas no sustituyen el [catálogo de identidad](../CATALOG.md), que registra las maestras y los diseños que sí viven en el repositorio. Los binarios de este árbol no se copian aquí.

## Árbol y ids de carpeta

| Carpeta | id |
|---|---|
| `00 Entrada` | `1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ` |
| `10 Material` | `1rZoF6klqNPa0b14kEDOeVGoZ29ngyZ9v` |
| `20 Referencias` | `1RcdNsRl-ltjQFqaNk_5fpVyisPU5daI9` |
| `20 Referencias/terceros` | `1Xcnn-3sT8JBmDjHGyhKy4VolbFiK-Vwq` |
| `20 Referencias/terceros/atmos.connection` | `1Pw6IuqdXj-QeUU4s5g006BqggBw8UFg4` |
| `20 Referencias/terceros/dosmesas0` | `(vacía; vive en el árbol duplicado vacío 1N88A65AbssF8JWJcE4jp0Sh-DeKt0w_t)` |
| `30 Ilustraciones` | `1I7ODxZRPT2NnIR--XXcnn5m82UHz0yBL` |
| `30 Ilustraciones/marca` | `1SKiYWMaJRRzjWH6YE1H_UhroPH8OnPHo` |
| `30 Ilustraciones/mascota` | `1oFgo_mUUpN8IkclX7RuxiGp_j5ABCh41` |
| `30 Ilustraciones/stickers` | `1MVti-Tm1gmxJvZ2JYY4VQC8shr-6JIfA` |
| `30 Ilustraciones/fanzine` | `13EiOCgFJ-ThvYCa7N3ZQSO2YrBRVLA3E` |
| `40 Producido` | `1ymSr5e-y4Kn1UthhGAYcxk1O0XN6VLOk` |
| `40 Producido/Por publicar` | `1Fdbk4fDIJ0siscmL0wpUYkEDZ7qcVddD` |
| `40 Producido/Publicado` | `1mHajK-sFVV6z1AvQqafo0VCVMCAXRXvk` |
| `40 Producido/Publicado/2024-07` | `1jFqRWefI-iM-XLS0xHAoYMuksds63jPp` |
| `40 Producido/Borradores` | `1oCDQMwkQMVgoOFZywzV0t7g9KVQY9CgS` |
| `40 Producido/Promos` | `1j0xjh5cGgYsHXhq58dBvdpg5m2NOZWGq` |
| `40 Producido/Banners` | `1UyUZpysJ4mzmicDoHmTjmjRT8xJFcdWd` |
| `40 Producido/Videos` | `15SBXfSzoYQUTGFSryT4cIoCKa9PZOD1h` |
| `50 Fanzine` | `1Tbn4mDJHP1q4athGaYYdJk-qZ-Gr3xHy` |
| `90 Documentos y marca` | `140DA10k6VOFxpTDCuM6HrVcclnU10Alm` |
| `99 Operación` | `1n9nXdHx5ahxmKS9ATYON-fmucVn1xtKD` |
| `_duplicados` | `1KLSyQmxT8A0qowDjzqT_yD4huYdymhVn` |
| `_vacias-por-borrar` | `1cocB40UbaD2UOzXUo7rtJk4yJgNCxTCR` |

Notas: `00 Entrada`, `10 Material`, `40 Producido`, `40 Producido/Por publicar`, `40 Producido/Videos`, `50 Fanzine` reutilizan los ids que ya tenían (la ingesta de iCloud, rclone e `INGESTA.md` apuntan por id y siguen funcionando). Otras subcarpetas bajo `10 Material/AAAA/MM` se crean por mes. `99 Operación` agrupa lo que no es recurso de marketing (Control de taller con las fotos de ingreso, CNC, Proyectos, Tocadas, Pedaleras, Utilidades, Apuntes, Calendario, Formatos, Google Meet, Sesiones - produccion, cola de Instagram). `SATanas/` e `Ideas de letras/` no se tocaron. `_duplicados` guarda copias exactas movidas (nada se borró). `_vacias-por-borrar` guarda carpetas vacías para que Ricardo las borre a mano.

Aviso: por una carrera al copiar la carpeta compartida de atmos.connection quedaron **dos** carpetas llamadas `20 Referencias` en la raíz. La buena (con archivos) es `1RcdNsRl-ltjQFqaNk_5fpVyisPU5daI9`; la otra (`1tAZf5F2hRKrcJbmuBCxkksvgAA3hDh1A`) está vacía y hay que renombrarla/moverla a mano (el conector no tiene permiso de escritura sobre ella y no se borra nada).

## Cómo subir cosas (Ricardo)

1. Suelta los archivos en **00 Entrada** (o agrégalos al álbum de Fotos **Bujia** en el iPhone y pide «sube los clips de Bujia, título: …»).
2. Opcional: una pista en el nombre, por ejemplo `setup-jazz-bass_IMG_4501.MOV` o una subcarpeta `AAAA-MM-DD_titulo-corto`. Sin pista el agente propone tema/detalle a partir de la imagen.
3. El agente renombra, mueve a `10 Material/AAAA/MM` (o a `20 Referencias`, `30 Ilustraciones`…) y agrega la ficha al catálogo. Nunca subas a `99 Operación`.

## Nombres de archivo

`AAAA-MM-DD_tipo_tema_detalle_NNN.ext`

- **fecha**: de captura (EXIF o `creation_time`) en foto/video; de creación en ilustración y pieza.
- **tipo**: `foto` · `video` · `ilus` · `ref` · `pieza` (carrusel, banner, promo, reel, aviso terminados).
- **tema** y **detalle**: kebab-case, minúsculas, sin acentos ni ñ, sin espacios; el `_` solo separa campos.
- **NNN**: contador de 3 dígitos por (fecha, tipo, tema, detalle).
- **ext**: minúscula, sin convertir el archivo (`.jpeg`→`.jpg`).
- Nunca nombres de clientes ni de personas en el nombre; eso va en la ficha. El nombre original queda en `nombre_original` del catálogo.
- Carpetas de pieza: `AAAA-MM-DD_pieza_tema`.
- **Excepción**: las fotos de ingreso de `99 Operación/Control de taller/Ingreso de instrumentos` NO se renombran (BujiOps/Forms pueden referenciar los nombres).
- Material de terceros en `20 Referencias/terceros/<dueño>` se renombra igual y conserva el original en la ficha.

## Vocabulario de etiquetas

| Campo | Valores |
|---|---|
| `instrumento` | `guitarra-electrica`, `guitarra-acustica`, `bajo-electrico`, `bajo-quinto`, `guitarra-skate`, `mini-guitarra`, `pedal`, `amplificador` |
| `servicio` | `mantenimiento`, `ajuste`, `trastes`, `octavacion`, `cuerdas`, `electronica`, `pintura`, `custom`, `construccion`, `pedales`, `cnc`, `proceso` |
| `escena` | `antes`, `despues`, `proceso`, `taller`, `producto`, `persona`, `ingreso`, `fachada`, `ubicacion`, `show-en-vivo`, `evento` |
| `tono` | `chistoso`, `tecnico`, `bonito` |
| `uso` | `anuncio-ok`, `solo-organico`, `referencia-externa`, `solo-con-permiso-cliente`, `sin-permiso-anuncios`, `no-usar` (+ `motivo`), `solo-fanzine`, `sin-clasificar`, `n/a` |
| `fuente` | `propio`, `equipo`, `cliente`, `tercero-con-credito`, `stock-libre`, `ia-generado`, `hibrido`, `desconocido`, `sesion pagada por Bujia`, `colaborador` |
| `credito` | texto libre; `pendiente` si no se conoce |
| `personas` | alias (`ricardo-perez`, `alexis-peralta`, `equipo-bujia`, `los-lumberjacks`, `cliente`); nunca clientes por nombre |
| `estado` | `crudo`, `seleccionado`, `por-publicar`, `publicado`, `borrador`, `diseno-listo`, `vigencia-por-confirmar`, `duplicado`, `usado-en:<pieza>` |

Reglas de `uso` decididas por Ricardo: fotos de show de la sesión pagada por Bujía → `anuncio-ok`, `fuente=sesion pagada por Bujia`, `credito=pendiente` (fotógrafo no registrado); fotos de ingreso → `solo-con-permiso-cliente`; todo material de terceros (atmos.connection, dosmesas0) → `sin-permiso-anuncios`; `IMG_3223`/`IMG_3224` (taller viejo) → `no-usar` para presentar ubicación.

## Catálogo

[catalogo.jsonl](catalogo.jsonl): una ficha por línea con `id` (Drive), `nombre_nuevo`, `nombre_original`, `path`, `tipo`, `size`, `fecha`, `md5`, `tags` y `tags_inferidos` (campos que se dedujeron del nombre, carpeta o de ver la imagen, no confirmados por Ricardo).
