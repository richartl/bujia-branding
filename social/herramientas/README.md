# Herramienta de piezas de redes

`bujia_social.mjs` compone piezas de redes (1080 × 1350 px, JPG) con las fuentes, los colores y el logo exactos de la marca. Tú escribes un archivo de especificación chico con textos y rutas de fotos; el comando produce los JPG. La IA nunca dibuja texto ni logo. Las fotos siguen siendo reales y las elige el agente: la herramienta solo compone. El paso a paso del carrusel (entrevista, cuántos slides, plan) está en [social/carrusel/GUIA.md](../carrusel/GUIA.md). Las reglas aprendidas en el de humor están en [references/carruseles.md](../../.agents/skills/bujia-branding/references/carruseles.md).

## Requisitos

- Node 22 o más nuevo, y Chromium de Playwright instalado.
- Una vez, en esta carpeta: `npm install` (instala `playwright` y `yaml`). Si Playwright no encuentra su navegador, corre `npx playwright install chromium`.

## Flujo

```bash
H=social/herramientas/bujia_social.mjs
node $H plantillas                                  # plantillas, tipos de slide y campos
node $H validar pieza.yaml                          # solo revisa; no renderiza
node $H armar pieza.yaml -o /ruta/salida            # slide-1.jpg, slide-2.jpg... y caption.txt
node $H caption caption.txt                         # solo las reglas del pie de foto
```

Saca los JPG fuera del repo o dentro de `social/`; si `-o` cae en otro lugar del repo, avisa. `armar` borra los `slide-N.jpg` viejos de esa carpeta. Ejemplos completos:

```bash
node $H armar social/plantillas/carrusel-humor/ejemplo/pieza.yaml -o /tmp/carrusel-guapo
node $H armar social/plantillas/carrusel-humor/ejemplo-excusas/pieza.yaml -o /tmp/carrusel-excusas
node $H armar social/plantillas/carrusel-informativo/ejemplo/pieza.yaml -o /tmp/carrusel-ajuste
node $H armar social/plantillas/aviso/ejemplo/pieza.yaml -o /tmp/aviso
```

`carrusel-humor` acepta de 2 a 10 slides y `carrusel-informativo` de 3 a 10: el número no está fijo. El de humor en `ejemplo/` reproduce los 4 slides aprobados. `ejemplo-excusas/` es un plan de 5. Las fotos de esos ejemplos son marcadores planos, no fotos del taller.

## Especificación

```yaml
plantilla: carrusel-humor
encabezado: "Por qué traer tu instrumento a Bujía te hace *más guapo/a*:"
slides:
  - tipo: chiste-dos-paneles
    paneles:
      - {texto: "Acción bajita, dedos *manicurados*", foto: fotos/c.jpg, marco: coral}
      - {texto: "Sin zumbido", foto: {ruta: fotos/d.jpg, enfoque: arriba}, marco: jade, rotulo: "BZZZZ!"}
caption: caption.txt
```

- Las rutas son relativas al archivo de especificación. Las fotos van en JPG, PNG o WebP (una HEIC de iPhone se exporta a JPG antes).
- `*palabra*` resalta en amarillo. Entrecomilla el texto para que YAML no lea el asterisco como alias. Un asterisco suelto se escribe `\*`.
- `enfoque` por foto: `arriba`, `centro`, `abajo`, `izquierda` o `derecha`. Las fotos se recortan para llenar su marco.
- `marco`: `coral`, `jade`, `amarillo` o `azul`. Otro valor falla.
- WhatsApp, dirección, sitio y cuenta salen de `contacto:` en [brand.yaml](../../brand.yaml) si no los escribes. En el cierre de `carrusel-humor` el sitio es opcional: sin ese campo, el slide queda como el carrusel aprobado. En `carrusel-informativo` el sitio entra siempre.

## Cómo evita errores

- Valida antes de renderizar y reporta todos los problemas: campo faltante, tipo de slide desconocido, foto inexistente, marco fuera de paleta, campos mal escritos.
- Espera `document.fonts.ready` y comprueba que Londrina Solid, Sedgwick Ave y Courier Prime cargaron. Si no, falla.
- Cada texto marcado con `data-ajusta` baja de tamaño por pasos hasta un mínimo (`data-min`, por plantilla). Si aun así no cabe, falla y nombra el slide y el campo. Lo que bajó lo imprime como `Ajuste:`.
- Verifica que cada JPG mida exacto 1080 × 1350.
- El caption exige: solo la primera letra en mayúscula, sin abrir con `¡` ni `¿`, hashtags en minúscula y `@bujiaprojectmusic`. Quedan exentos la @cuenta y otras menciones, las URL y los números. Las siglas no tienen excepción: `led`, `usb`, `whatsapp`. Reporta línea, columna y motivo.

## Cómo está hecho

- [social/plantillas/](../plantillas/): una carpeta por plantilla con `plantilla.yaml` (campos, tipos y límites), un HTML por tipo de slide y `estilo.css`. Marcadores: `{{campo}}`, `{{#lista}}…{{/lista}}`, `{{^campo}}…{{/campo}}`.
- Los colores no se escriben en el CSS: el CLI lee `brand.yaml` e inyecta `--fondo`, `--texto`, `--acento-principal`, `--acento-secundario`, `--apoyo-*`, `--fuente-titular`, `--fuente-gestual` y `--fuente-datos`.
- El logo es siempre `logo.archivo` de `brand.yaml`, como imagen: solo se recorta su margen transparente; no se recolorea ni se deforma.
- Las fuentes viven en [identity/fonts](../../identity/fonts) (woff2 de Fontsource y su licencia OFL) y se cargan desde archivo local.
- Para otra marca: cambia `brand.yaml` (paleta, tipografía, logo, `contacto`), las fuentes de `identity/fonts` y las plantillas.

## Pruebas

```bash
cd social/herramientas && npm test        # o: node --test social/herramientas/bujia_social.test.mjs
```

Tardan unos 5 segundos. Incluyen un render real con Chromium.

## Qué no hace

- No elige ni retoca fotos, no genera imágenes y no publica.
- No compone video; para eso está [video/herramientas](../../video/herramientas/README.md).
- No arma historias de 1080 × 1920. Una historia de venta va con [story-venta](../plantillas/story-venta/README.md). No lleva `plantilla.yaml`, así este comando no la mezcla con `aviso`, `carrusel-humor` y `carrusel-informativo`.
