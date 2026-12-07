// Pruebas de la herramienta de piezas. Corren con:  node --test social/herramientas/
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import {
  RAIZ, cargarMarca, validarCaption, validarPieza, renderizar, htmlSlide, dimensionesJpeg,
  listarPlantillas, cargarPlantilla, textoRico, recorteAlfa,
} from './bujia_social.mjs';

const CLI = fileURLToPath(new URL('./bujia_social.mjs', import.meta.url));
const MARCA = cargarMarca();
const EJ_HUMOR = path.join(RAIZ, 'social/plantillas/carrusel-humor/ejemplo/pieza.yaml');
const EJ_EXCUSAS = path.join(RAIZ, 'social/plantillas/carrusel-humor/ejemplo-excusas/pieza.yaml');
const EJ_INFO = path.join(RAIZ, 'social/plantillas/carrusel-informativo/ejemplo/pieza.yaml');
const EJ_AVISO = path.join(RAIZ, 'social/plantillas/aviso/ejemplo/pieza.yaml');
const FOTOS = path.join(RAIZ, 'social/plantillas/carrusel-humor/ejemplo/fotos');
const CAPTION_APROBADO = path.join(RAIZ, 'social/carruseles/2026-12-04-bujia-te-hace-mas-guapo/caption.txt');

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'bujia-test-'));
test.after(() => fs.rmSync(tmp, { recursive: true, force: true }));

function pieza(nombre, yaml) {
  const f = path.join(tmp, `${nombre}.yaml`);
  fs.writeFileSync(f, yaml);
  return f;
}
const foto = (n = 'horizontal-1.jpg') => path.join(FOTOS, n);
const errores = (yaml, nombre = 'p') => validarPieza(pieza(nombre, yaml)).errores.join('\n');

// ---------------------------------------------------------------- plantillas

test('las plantillas del repo cargan y sus HTML solo usan campos declarados', () => {
  assert.deepEqual(listarPlantillas(), ['aviso', 'carrusel-humor', 'carrusel-informativo']);
  for (const n of listarPlantillas()) assert.ok(cargarPlantilla(n).tipos);
});

// ---------------------------------------------------------------- validación de la pieza

test('los ejemplos del repo son válidos', () => {
  for (const f of [EJ_HUMOR, EJ_EXCUSAS, EJ_INFO, EJ_AVISO]) {
    const r = validarPieza(f);
    assert.deepEqual(r.errores, [], f);
    assert.ok(r.plan);
  }
});

test('el ejemplo del carrusel reproduce los textos del carrusel aprobado', () => {
  const t = fs.readFileSync(EJ_HUMOR, 'utf8');
  for (const frase of ['acción bajita', 'diapasón feliz', 'refri', 'no te garantizamos', 'BZZZZ!']) assert.ok(t.includes(frase), frase);
});

test('pieza mínima válida con datos de contacto por defecto', () => {
  const r = validarPieza(pieza('minima', `plantilla: aviso\nslides:\n  - {tipo: aviso, titulo: "Hola", dato: "Hoy"}\n`));
  assert.deepEqual(r.errores, []);
  const html = htmlSlide(r.plan, r.plan.slides[0]);
  assert.ok(html.includes(MARCA.contacto.whatsapp));
  assert.ok(html.includes(MARCA.contacto.instagram));
});

test('falta un campo obligatorio', () => {
  const e = errores(`plantilla: aviso\nslides:\n  - {tipo: aviso, dato: "Hoy"}\n`);
  assert.match(e, /Slide 1 \(aviso\), campo «titulo»: falta/);
});

test('tipo de slide desconocido', () => {
  const e = errores(`plantilla: carrusel-humor\nencabezado: x\nslides:\n  - {tipo: portada, titulo: a, fotos: [${foto()}]}\n  - {tipo: galeria}\n`);
  assert.match(e, /Slide 2: tipo «galeria» desconocido\. Tipos de carrusel-humor: portada, chiste-dos-paneles/);
});

test('plantilla desconocida', () => {
  assert.match(errores(`plantilla: volante\nslides: []\n`), /No existe la plantilla «volante»\. Disponibles: aviso, carrusel-humor/);
});

test('foto inexistente', () => {
  const e = errores(`plantilla: aviso\nslides:\n  - {tipo: aviso, titulo: a, dato: b, foto: fotos/nada.jpg}\n`);
  assert.match(e, /Slide 1 \(aviso\), campo «foto»: no existe la foto fotos\/nada\.jpg/);
});

test('foto en formato que el navegador no abre', () => {
  const f = path.join(tmp, 'iphone.jpg');
  fs.writeFileSync(f, Buffer.concat([Buffer.from([0, 0, 0, 24]), Buffer.from('ftypheic'), Buffer.alloc(16)]));
  assert.match(errores(`plantilla: aviso\nslides:\n  - {tipo: aviso, titulo: a, dato: b, foto: ${f}}\n`), /HEIC/);
});

test('marco fuera de la paleta', () => {
  const e = errores(`plantilla: carrusel-humor\nencabezado: x\nslides:\n  - tipo: chiste-una-foto\n    texto: a\n    foto: ${foto()}\n    marco: rosa\n`);
  assert.match(e, /«rosa» no está en la paleta\. Opciones: coral, jade, amarillo, azul/);
});

test('enfoque no válido y campo desconocido', () => {
  const e = errores(`plantilla: aviso\nslides:\n  - {tipo: aviso, titulo: a, dato: b, color: rojo, foto: {ruta: ${foto()}, enfoque: arribita}}\n`);
  assert.match(e, /campo desconocido «color»/);
  assert.match(e, /enfoque «arribita» no válido/);
});

test('cada panel pide su foto y el número exacto de paneles', () => {
  const e = errores(`plantilla: carrusel-humor\nencabezado: x\nslides:\n  - tipo: chiste-dos-paneles\n    paneles:\n      - {texto: a}\n`);
  assert.match(e, /campo «paneles»: lleva 1 elemento\(s\) y se aceptan de 2 a 2/);
});

test('el encabezado de la pieza es obligatorio si un slide lo usa', () => {
  const e = errores(`plantilla: carrusel-humor\nslides:\n  - tipo: chiste-una-foto\n    texto: a\n    foto: ${foto()}\n`);
  assert.match(e, /falta el campo «encabezado» de la pieza/);
});

test('resalte con asterisco sin cerrar', () => {
  assert.match(errores(`plantilla: aviso\nslides:\n  - {tipo: aviso, titulo: "Hola *mundo", dato: b}\n`), /asterisco sin cerrar/);
  assert.equal(textoRico('a *b* c').html, 'a <em>b</em> c');
  assert.equal(textoRico('2 \\* 3').html, '2 * 3');
});

test('YAML roto da un mensaje con pista', () => {
  assert.match(errores(`plantilla: aviso\nslides:\n  - {tipo: aviso, titulo: *hola*, dato: b}\n`), /no se puede leer.*entrecomilla/s);
});

test('carrusel-humor admite un número variable de slides', () => {
  const golpe = `  - {tipo: chiste-una-foto, texto: "a", foto: ${foto()}}\n`;
  const piezaN = (golpes) => `plantilla: carrusel-humor\nencabezado: "x"\nslides:\n  - {tipo: portada, titulo: a, fotos: [${foto()}]}\n${golpe.repeat(golpes)}  - {tipo: cierre, punchline: "b", fotos: [${foto()}]}\n`;
  assert.deepEqual(validarPieza(pieza('h3', piezaN(1))).errores, []);
  assert.equal(validarPieza(pieza('h3', piezaN(1))).plan.slides.length, 3);
  assert.deepEqual(validarPieza(pieza('h6', piezaN(4))).errores, []);
  assert.equal(validarPieza(pieza('h6', piezaN(4))).plan.slides.length, 6);
  assert.deepEqual(validarPieza(pieza('h2', piezaN(0))).errores, []);
  assert.match(errores(piezaN(9), 'h11'), /acepta de 2 a 10 slides/);
  assert.match(errores(`plantilla: carrusel-humor\nencabezado: x\nslides:\n  - {tipo: portada, titulo: a, fotos: [${foto()}]}\n`, 'h1'), /acepta de 2 a 10 slides/);
});

test('el cierre de humor solo pinta el sitio si la pieza lo escribe', () => {
  const aprobado = validarPieza(EJ_HUMOR).plan;
  assert.equal(htmlSlide(aprobado, aprobado.slides.at(-1)).includes('bujiaprojectmusic.com'), false);
  const excusas = validarPieza(EJ_EXCUSAS).plan;
  assert.equal(excusas.slides.length, 5);
  assert.ok(htmlSlide(excusas, excusas.slides.at(-1)).includes(MARCA.contacto.sitio));
});

test('carrusel-informativo pide de 3 a 10 y el cierre trae el contacto', () => {
  const uno = `  - {tipo: portada, titulo: "Hola", bajada: "Sin foto."}\n  - {tipo: cierre, titulo: "Escribe"}\n`;
  assert.match(errores(`plantilla: carrusel-informativo\nslides:\n${uno}`), /acepta de 3 a 10 slides/);
  const r = validarPieza(pieza('info3', `plantilla: carrusel-informativo\nslides:\n  - {tipo: portada, titulo: "Hola", bajada: "Sin foto, fondo de la marca."}\n  - {tipo: paso, numero: "1", titulo: "Una idea", texto: "El texto ocupa el slide."}\n  - {tipo: cierre, titulo: "Escribe"}\n`));
  assert.deepEqual(r.errores, []);
  const html = htmlSlide(r.plan, r.plan.slides[2]);
  assert.ok(html.includes(MARCA.contacto.whatsapp));
  assert.ok(html.includes(MARCA.contacto.sitio));
  assert.ok(html.includes(MARCA.contacto.direccion));
});

test('aviso admite un solo slide', () => {
  const s = `  - {tipo: aviso, titulo: a, dato: b}\n`;
  assert.match(errores(`plantilla: aviso\nslides:\n${s}${s}`), /acepta de 1 a 1 slides/);
});

test('el caption de la pieza se valida con la pieza', () => {
  fs.writeFileSync(path.join(tmp, 'malo.txt'), 'Hola Mundo @bujiaprojectmusic\n');
  const e = errores(`plantilla: aviso\ncaption: malo.txt\nslides:\n  - {tipo: aviso, titulo: a, dato: b}\n`, 'concap');
  assert.match(e, /Caption malo\.txt, línea 1, columna 6: mayúscula «M»/);
});

// ---------------------------------------------------------------- caption

test('el caption aprobado del repo pasa', () => {
  assert.deepEqual(validarCaption(fs.readFileSync(CAPTION_APROBADO, 'utf8')), []);
});

test('caption: reglas con línea y motivo', () => {
  const c = (t) => validarCaption(t);
  assert.match(c('¡hola! @bujiaprojectmusic')[0].motivo, /no abras con «¡»/);
  assert.match(c('¿listo? @bujiaprojectmusic')[0].motivo, /no abras con «¿»/);
  const m = c('hola\nsegunda Línea @bujiaprojectmusic');
  assert.equal(m.length, 1);
  assert.deepEqual([m[0].linea, m[0].columna], [2, 9]);
  assert.match(c('hola #TallerGuitarras @bujiaprojectmusic')[0].motivo, /hashtag #TallerGuitarras debe ir en minúscula/);
  assert.match(c('hola')[0].motivo, /falta la cuenta @bujiaprojectmusic/);
  assert.match(c('')[0].motivo, /vacío/);
});

test('caption: siglas también en minúscula; cuenta, menciones, URL y números exentos', () => {
  assert.match(validarCaption('usamos LED @bujiaprojectmusic')[0].motivo, /las siglas también van en minúscula/);
  assert.deepEqual(validarCaption('Hola, abrimos a las 10. mira https://Ejemplo.com/AbC y a @OtraCuenta, 56 1862 2447 @bujiaprojectmusic #bujia_2026'), []);
});

test('caption: línea en blanco al inicio no cambia cuál es la primera letra', () => {
  assert.deepEqual(validarCaption('\n\nHola @bujiaprojectmusic'), []);
});

// ---------------------------------------------------------------- CLI sin navegador

test('CLI: validar, caption y plantillas', () => {
  const run = (...a) => spawnSync(process.execPath, [CLI, ...a], { encoding: 'utf8' });
  let r = run('validar', EJ_HUMOR);
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /Pieza correcta: 4 slide\(s\)/);
  r = run('validar', pieza('cli-malo', `plantilla: aviso\nslides:\n  - {tipo: aviso, dato: b}\n`));
  assert.equal(r.status, 1);
  assert.match(r.stderr, /Error: Slide 1 \(aviso\), campo «titulo»/);
  r = run('caption', CAPTION_APROBADO);
  assert.equal(r.status, 0);
  fs.writeFileSync(path.join(tmp, 'c.txt'), 'Hola Mundo\n');
  r = run('caption', path.join(tmp, 'c.txt'));
  assert.equal(r.status, 1);
  assert.match(r.stderr, /c\.txt:1:6: mayúscula «M»/);
  assert.match(r.stderr, /falta la cuenta/);
  r = run('plantillas');
  assert.equal(r.status, 0);
  assert.match(r.stdout, /chiste-dos-paneles/);
  assert.match(r.stdout, /enfoque|marco \(coral\|jade\|amarillo\|azul\)/);
  assert.equal(run('nada').status, 2);
});

// ---------------------------------------------------------------- HTML sin colores sueltos

const HEX = /#[0-9a-fA-F]{3,8}\b/g;

test('el HTML renderizado no trae HEX fuera de brand.yaml ni degradados, sombras o efectos', () => {
  const permitidos = new Set((fs.readFileSync(path.join(RAIZ, 'brand.yaml'), 'utf8').match(HEX) || []).map((h) => h.toUpperCase()));
  assert.ok(permitidos.has('#F85050') && permitidos.has('#FF5757'));
  for (const f of [EJ_HUMOR, EJ_EXCUSAS, EJ_INFO, EJ_AVISO]) {
    const { plan } = validarPieza(f);
    for (const s of plan.slides) {
      const html = htmlSlide(plan, s);
      for (const h of html.match(HEX) || []) assert.ok(permitidos.has(h.toUpperCase()), `${h} no está en brand.yaml (${f}, slide ${s.n})`);
      assert.doesNotMatch(html, /rgba?\(|hsla?\(/, 'colores fuera de las variables');
      assert.doesNotMatch(html, /gradient|box-shadow|text-shadow|filter:|backdrop-filter|blur\(/, 'efectos prohibidos por la guía visual');
    }
  }
});

test('el logo sale del archivo de brand.yaml, sin recolorear', () => {
  const { plan } = validarPieza(EJ_AVISO);
  const html = htmlSlide(plan, plan.slides[0]);
  assert.ok(html.includes(path.basename(MARCA.logo.archivo)));
  const r = recorteAlfa(fs.readFileSync(path.join(RAIZ, MARCA.logo.archivo)));
  assert.ok(r.w > 0 && r.h > 0 && r.w <= r.W);
});

test('las plantillas no escriben HEX a mano', () => {
  for (const n of listarPlantillas()) {
    const dir = path.join(RAIZ, 'social/plantillas', n);
    for (const f of fs.readdirSync(dir).filter((x) => /\.(css|html)$/.test(x))) {
      assert.doesNotMatch(fs.readFileSync(path.join(dir, f), 'utf8'), HEX, `${n}/${f}`);
    }
  }
});

// ---------------------------------------------------------------- render real

test('render real del carrusel de ejemplo: 4 JPG de 1080 x 1350 y caption copiado', async () => {
  const { plan } = validarPieza(EJ_HUMOR);
  const salida = path.join(tmp, 'carrusel');
  const r = await renderizar(plan, salida);
  assert.deepEqual(r.errores, []);
  for (let n = 1; n <= 4; n++) {
    const buf = fs.readFileSync(path.join(salida, `slide-${n}.jpg`));
    assert.deepEqual(dimensionesJpeg(buf), { ancho: 1080, alto: 1350 });
    assert.ok(buf.length > 20_000, 'el JPG no debería estar vacío');
  }
  assert.equal(fs.readFileSync(path.join(salida, 'caption.txt'), 'utf8'), fs.readFileSync(CAPTION_APROBADO, 'utf8'));
});

test('render real de los planes de muestra: humor de 5 slides e informativo de 7', async () => {
  for (const [nombre, archivo, n] of [['excusas', EJ_EXCUSAS, 5], ['ajuste', EJ_INFO, 7]]) {
    const { plan } = validarPieza(archivo);
    const salida = path.join(tmp, nombre);
    const r = await renderizar(plan, salida);
    assert.deepEqual(r.errores, [], nombre);
    for (let i = 1; i <= n; i++) {
      assert.deepEqual(dimensionesJpeg(fs.readFileSync(path.join(salida, `slide-${i}.jpg`))), { ancho: 1080, alto: 1350 });
    }
    assert.equal(fs.existsSync(path.join(salida, `slide-${n + 1}.jpg`)), false);
    assert.ok(fs.readFileSync(path.join(salida, 'caption.txt'), 'utf8').includes('@bujiaprojectmusic'));
  }
});

test('render real del informativo sin fotos: fondo de la marca', async () => {
  const plan = validarPieza(pieza('info-sin-foto', `plantilla: carrusel-informativo\nslides:\n  - {tipo: portada, titulo: "Hola", bajada: "Sin foto, fondo de la marca."}\n  - {tipo: idea, etiqueta: "Tip", titulo: "Una idea", texto: "El bloque de texto se lee solo."}\n  - {tipo: cierre, titulo: "Escribe"}\n`)).plan;
  const salida = path.join(tmp, 'info-sin-foto');
  const r = await renderizar(plan, salida);
  assert.deepEqual(r.errores, []);
  for (const n of [1, 2, 3]) {
    assert.deepEqual(dimensionesJpeg(fs.readFileSync(path.join(salida, `slide-${n}.jpg`))), { ancho: 1080, alto: 1350 });
  }
});

test('render real del aviso, con y sin foto', async () => {
  const a = validarPieza(EJ_AVISO).plan;
  const sin = validarPieza(pieza('sinfoto', `plantilla: aviso\nslides:\n  - {tipo: aviso, titulo: "Hoy *no* abrimos", dato: "Lunes 24"}\n`)).plan;
  for (const [n, plan] of [['con', a], ['sin', sin]]) {
    const salida = path.join(tmp, `aviso-${n}`);
    const r = await renderizar(plan, salida);
    assert.deepEqual(r.errores, []);
    assert.deepEqual(dimensionesJpeg(fs.readFileSync(path.join(salida, 'slide-1.jpg'))), { ancho: 1080, alto: 1350 });
  }
});

test('un texto largo baja de tamaño y uno absurdo falla con slide y campo', async () => {
  const largo = 'palabra '.repeat(14).trim();
  const absurdo = 'supercalifragilistico '.repeat(60).trim();
  const spec = (texto) => `plantilla: carrusel-humor\nencabezado: "x"\nslides:\n  - tipo: chiste-dos-paneles\n    paneles:\n      - {texto: "${texto}", foto: ${foto()}}\n      - {texto: "corto", foto: ${foto()}}\n  - {tipo: chiste-una-foto, texto: "cierre", foto: ${foto()}}\n`;
  const avisos = [];
  let r = await renderizar(validarPieza(pieza('largo', spec(largo))).plan, path.join(tmp, 'largo'), { log: (s) => avisos.push(s) });
  assert.deepEqual(r.errores, []);
  assert.ok(avisos.some((s) => /paneles\.1\.texto/.test(s) && /bajó de 96 a/.test(s)), avisos.join('|'));

  r = await renderizar(validarPieza(pieza('absurdo', spec(absurdo))).plan, path.join(tmp, 'absurdo'));
  assert.equal(r.errores.length, 1);
  assert.match(r.errores[0], /Slide 1 \(chiste-dos-paneles\): el texto de «paneles\.1\.texto» no cabe ni con la letra mínima de 44 px/);
  assert.equal(fs.existsSync(path.join(tmp, 'absurdo', 'slide-1.jpg')), false);
});

test('una palabra más ancha que su caja también cuenta como desborde', async () => {
  const plan = validarPieza(pieza('ancha', `plantilla: aviso\nslides:\n  - {tipo: aviso, titulo: "${'W'.repeat(60)}", dato: b}\n`)).plan;
  const r = await renderizar(plan, path.join(tmp, 'ancha'));
  assert.match(r.errores[0] ?? '', /«titulo» no cabe/);
});

test('CLI armar: exit 1 y mensaje cuando hay desborde; avisa si la salida cae dentro del repo', () => {
  const f = pieza('cli-desborde', `plantilla: aviso\nslides:\n  - {tipo: aviso, titulo: "${'W'.repeat(60)}", dato: b}\n`);
  const r = spawnSync(process.execPath, [CLI, 'armar', f, '-o', path.join(tmp, 'cli-out')], { encoding: 'utf8' });
  assert.equal(r.status, 1);
  assert.match(r.stderr, /Error: Slide 1 \(aviso\): el texto de «titulo» no cabe/);
  const dentro = spawnSync(process.execPath, [CLI, 'armar', f, '-o', path.join(RAIZ, 'exports', '_prueba_no_crear')], { encoding: 'utf8' });
  assert.match(dentro.stderr, /Aviso: la carpeta de salida .* queda dentro del repo fuera de social\//);
  fs.rmSync(path.join(RAIZ, 'exports', '_prueba_no_crear'), { recursive: true, force: true });
});
