# Herramienta de montaje

`bujia_video.py` arma un video vertical (1080 × 1920, 30 fps) a partir de varios clips de iPhone: quita silencios en los clips hablados, se queda con los tramos con movimiento en los de trabajo y une todo con el cierre del logo. Dura 60 segundos por defecto y nunca más de 180. Las reglas del video están en [DIRECTRICES.md](../DIRECTRICES.md) y en la [skill de video](../../.agents/skills/bujia-video/SKILL.md).

La lista de cortes manda. La herramienta analiza y propone un borrador; quien edita (el agente con Ricardo) decide qué entra y en qué orden, y `armar` renderiza exactamente esa lista.

## Requisitos

- Python 3.12 o más nuevo, solo biblioteca estándar.
- `ffmpeg` y `ffprobe` en el PATH.
- Opcional: `faster_whisper` o `whisper` para `--transcribir`. Si no están, el análisis sigue sin palabras y lo anota.

## Flujo

```bash
H=video/herramientas/bujia_video.py
python3 $H analizar /ruta/clips -o /tmp/analisis.json
python3 $H proponer /tmp/analisis.json -o /tmp/cortes.json --duracion 60
python3 $H lista /tmp/cortes.json        # pégala en el chat antes de editar
python3 $H armar /tmp/cortes.json -o /tmp/video.mp4
```

Escribe el mp4 fuera del repo; si `-o` cae dentro, avisa. `--conservar-temporales` deja los intermedios para depurar.

- `analizar`: por clip da duración, tamaño (con rotación), fps, audio, tramos con sonido (`silencedetect`, `--umbral-db -35`, `--min-silencio 0.4`) y tramos con movimiento (diferencia entre cuadros a 5 fps, `--umbral-movimiento 0.02`). El `tipo` es `hablado` o `trabajo`: hablado si hay audio y el sonido ocupa entre 20% y 90% del clip (la voz deja pausas); con transcripción, si hay 3 palabras o más. Todo lo demás es trabajo. Si se equivoca, cámbialo a mano en el JSON.
- `proponer`: hablado conserva los tramos con voz más 0.15 s de margen. Trabajo conserva los tramos con movimiento. Presupuesto = duración − cierre. Si sobra: 1) quita el tramo de trabajo con menos movimiento (cada clip conserva el mejor; no quita si el total queda bajo 85% del presupuesto); 2) acelera todo el trabajo con un mismo factor (tope 4x; más de 2x va sin audio); 3) si aún sobra, recorta el final de cada corte en la misma proporción y avisa. El orden es el del nombre del clip.
- `armar`: valida la lista, normaliza cada corte, agrega el cierre, mezcla música y quema subtítulos. Imprime duración real y resolución. Falla si pasa de 180 s y avisa si difiere más de 10% del objetivo.

## cortes.json

```json
{
  "duracion_objetivo": 60,
  "cierre": {"logo": "masters/logo/bujia-oval-logo-v1.0.0-red-cream.png", "fondo": "#FFF2D5", "segundos": 1.5},
  "subtitulos": "subs.ass",
  "musica": {"archivo": "pista.mp3", "volumen": 0.12},
  "cortes": [
    {"clip": "clips/01.mov", "de": 4.0, "a": 9.0, "beat": 2, "nota": "detalle de la soldadura",
     "velocidad": 1.0, "silenciar": false, "encuadre": "centro"}
  ]
}
```

`cierre` es obligatorio y su fondo solo puede ser `#FFF2D5` o `#000000`. `subtitulos` (archivo `.ass`) y `musica` son opcionales. En cada corte, `velocidad` va de 0.25 a 8, `encuadre` es `centro`, `arriba`, `abajo`, `izquierda` o `derecha`, y `beat`, `nota`, `velocidad`, `silenciar` y `encuadre` son opcionales. Las rutas relativas se buscan en el directorio actual, junto al JSON y en la raíz del repo.

## Qué no hace

- No elige el contenido por ti: el borrador es un punto de partida.
- No distingue voz de ruido de taller sin transcripción.
- No hace subtítulos, no publica y no sube nada a Drive.
