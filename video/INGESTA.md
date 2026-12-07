# Ingesta de clips

Manifiesto del pipeline que trae los clips del iPhone a Drive. Ricardo lo fijó el 2026-12-04. El procedimiento de video sigue en la [skill](../.agents/skills/bujia-video/SKILL.md). El recorrido general está en [README.md](README.md).

Cualquier agente usa este orden. Una corrida no revisa el álbum por su cuenta y no empieza el montaje.

## Orden

### 1. Entrada

Ricardo graba en su iPhone y agrega los clips al álbum de Fotos «Bujia». El iPhone los sube solo a iCloud. El agente no le pide que los pase a Drive desde el celular.

Entran también las tomas que salieron mal. El montaje elige después.

### 2. Disparo

El pipeline corre solo cuando Ricardo lo pide. No hay polling ni revisión programada.

El pedido puede llegar por chat, por ejemplo «sube los clips de Bujia, título: setup jazz bass», o con un botón de Atajos de iOS que mande ese mismo pedido. El botón y el chat hacen la misma corrida.

Si falta el título, pregunta solo eso y espera. No bajes el álbum mientras tanto.

### 3. Ingesta

Corre en la computadora en la nube del asistente. No corre en el teléfono ni en la Mac.

La herramienta es `icloudpd` (iCloud Photos Downloader), con la sesión de iCloud de Ricardo que ya vive en esa computadora.

En cada corrida:

- Baja solo el álbum «Bujia».
- Baja solo lo nuevo desde la última corrida, en calidad original.
- Un archivo es nuevo si su nombre todavía no está en Entrada.
- No abre otros álbumes ni la fototeca completa.

Si `icloudpd` no está en esa computadora, o la sesión no responde, dilo y detente. No improvises otra descarga en la Mac ni pidas la fototeca.

### 4. Destino

Antes de crear la carpeta o de subir, cumple el [paso 0](../.agents/skills/bujia-video/SKILL.md#paso-0-drive-de-bujía-project-music): el conector de Google Drive tiene que abrir Entrada por id y la carpeta tiene que ser de **bujiaprojectmusic@gmail.com**. Si no llega, pídele a Ricardo que la comparta o conecte esa cuenta y detente la corrida.

El destino es Bujia Video > Entrada, id `1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ`:

[Entrada](https://drive.google.com/drive/folders/1rck2vxd_SO0b_HgzHoL8ORd3X3Mp53NZ)

Dentro, una subcarpeta por video:

`AAAA-MM-DD - titulo-corto`

La fecha es la del pedido, salvo que Ricardo indique otra. El título va en minúsculas y con guiones. «setup jazz bass» queda `setup-jazz-bass`. Ejemplo: `2026-12-04 - setup-jazz-bass`. Si esa carpeta ya existe, reutilízala.

Los clips se quedan en Drive. No entran al repositorio.

### 5. Confirmación

Al terminar, el reporte dice:

- cuántos clips quedaron en la subcarpeta, con el enlace;
- cuáles no estaban todavía en iCloud, por nombre, para que el iPhone termine de subirlos.

Esos pendientes no se cuentan como subidos. Entran en la siguiente corrida, cuando Ricardo la pida. No dejes un reintento automático esperando el álbum.

### 6. Después, solo si lo pide

La ingesta termina en el reporte. Lista de cortes, edición y vista previa son otro pedido.

Si Ricardo lo pide, sigue la skill desde la propuesta de montaje:

- lista de cortes y duración;
- edición con el conector de OpusClip o, si no alcanza, con ffmpeg;
- carpeta Salida, id `15SBXfSzoYQUTGFSryT4cIoCKa9PZOD1h`, con el mismo nombre de subcarpeta: [Salida](https://drive.google.com/drive/folders/15SBXfSzoYQUTGFSryT4cIoCKa9PZOD1h);
- vista previa que se reproduzca en el celular.

Publicar espera su visto bueno explícito sobre esa vista previa final. Un sí a la ingesta no publica.

## Requisitos y mantenimiento

En el iPhone, para que `icloudpd` pueda leer el álbum:

- Protección avanzada de datos, desactivada.
- «Acceder a los datos de iCloud en la web», activado.

Si una corrida falla por una de esas dos cosas, dilo con el nombre del ajuste. No lo cambies tú.

Apple pide el código de 2FA más o menos cada 2 meses. Cuando la sesión expire, avísale a Ricardo y espera el código. No adivines uno ni reintentes la sesión en silencio.

La alternativa de respaldo es un álbum compartido con sitio público. Apple lo reduce a fotos de unos 2048 px y a videos de 720p. Esa copia no sirve para editar. El pipeline no la usa.

## Qué no se escribe

Contraseñas, códigos de 2FA y rutas de cookies o de la sesión de iCloud no se escriben en el repositorio, en la ficha, en el changelog ni en un issue. El código que Ricardo dicte se usa en esa corrida y no se copia a un archivo.
