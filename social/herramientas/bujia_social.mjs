#!/usr/bin/env node
// Arma piezas de redes de Bujía a partir de una especificación YAML.
// La IA nunca dibuja texto ni logo: esta herramienta compone HTML con las fuentes,
// los colores y el logo de brand.yaml y lo captura a JPG con Chromium.
// Uso: node bujia_social.mjs armar|validar|caption|plantillas  (ver README.md)

import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import zlib from 'node:zlib';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { parse as parseYaml } from 'yaml';

const AQUI = path.dirname(fileURLToPath(import.meta.url));

// ---------------------------------------------------------------- raíz y marca

export function encontrarRaiz(desde = AQUI) {
  let dir = desde;
  for (;;) {
    if (fs.existsSync(path.join(dir, 'brand.yaml'))) return dir;
    const padre = path.dirname(dir);
    if (padre === dir) throw new Error(`No encontré brand.yaml subiendo desde ${desde}.`);
    dir = padre;
  }
}

export const RAIZ = encontrarRaiz();

export function cargarMarca(raiz = RAIZ) {
  return parseYaml(fs.readFileSync(path.join(raiz, 'brand.yaml'), 'utf8'));
}

const slug = (s) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

// Variables CSS: base como --fondo, --texto, --acento-principal...; apoyo como --apoyo-verde-jade...
export function variablesCss(marca) {
  const v = {};
  for (const [k, val] of Object.entries(marca.paleta.base)) v[k.replace(/_/g, '-')] = val;
  for (const [k, val] of Object.entries(marca.paleta.apoyo)) v['apoyo-' + k.replace(/_/g, '-')] = val;
  v['fuente-titular'] = `"${marca.tipografia.titular.familia}"`;
  v['fuente-gestual'] = `"${marca.tipografia.gestual.familia}"`;
  v['fuente-datos'] = `"${marca.tipografia.datos.familia}", "Courier New", monospace`;
  return v;
}

// Nombres cortos que se aceptan en `marco`. Cada uno apunta a una variable de la paleta.
export const MARCOS = {
  coral: 'acento-principal',
  amarillo: 'acento-secundario',
  jade: 'apoyo-verde-jade',
  azul: 'apoyo-azul-grisaceo',
  carbon: 'apoyo-azul-carbon',
  crema: 'texto',
};

const RANGOS = {
  latin: 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD',
  'latin-ext': 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF',
};

export function familiasMarca(marca) {
  const t = marca.tipografia;
  return [
    { rol: 'titular', familia: t.titular.familia, pesos: [t.titular.peso] },
    { rol: 'gestual', familia: t.gestual.familia, pesos: [t.gestual.peso] },
    { rol: 'datos', familia: t.datos.familia, pesos: t.datos.pesos },
  ];
}

export function cssFuentes(marca, raiz = RAIZ) {
  const dir = path.join(raiz, 'identity', 'fonts');
  const errores = [];
  const bloques = [];
  for (const f of familiasMarca(marca)) {
    const base = slug(f.familia);
    const archivos = fs.existsSync(dir) ? fs.readdirSync(dir) : [];
    for (const peso of f.pesos) {
      let hay = false;
      for (const subset of ['latin', 'latin-ext']) {
        const nombre = `${base}-${subset}-${peso}-normal.woff2`;
        if (!archivos.includes(nombre)) continue;
        hay = true;
        bloques.push(`@font-face{font-family:"${f.familia}";font-style:normal;font-weight:${peso};font-display:block;src:url("${pathToFileURL(path.join(dir, nombre)).href}") format("woff2");unicode-range:${RANGOS[subset]};}`);
      }
      if (!hay) errores.push(`Falta la fuente ${f.familia} ${peso} en identity/fonts/ (archivo ${base}-latin-${peso}-normal.woff2).`);
    }
  }
  return { css: bloques.join('\n'), errores };
}

// ---------------------------------------------------------------- logo

// Lee el PNG y mide el rectángulo no transparente, para colocar el logo sin su margen vacío.
// No recolorea ni deforma: solo decide qué parte del archivo se muestra.
export function recorteAlfa(buf) {
  if (buf.readUInt32BE(0) !== 0x89504e47) throw new Error('El logo no es un PNG.');
  let off = 8, W = 0, H = 0, bd = 0, ct = 0, il = 0;
  const idat = [];
  while (off < buf.length) {
    const len = buf.readUInt32BE(off);
    const tipo = buf.toString('latin1', off + 4, off + 8);
    const datos = buf.subarray(off + 8, off + 8 + len);
    if (tipo === 'IHDR') { W = datos.readUInt32BE(0); H = datos.readUInt32BE(4); bd = datos[8]; ct = datos[9]; il = datos[12]; }
    else if (tipo === 'IDAT') idat.push(datos);
    else if (tipo === 'IEND') break;
    off += 12 + len;
  }
  if (bd !== 8 || ct !== 6 || il !== 0) return { x: 0, y: 0, w: W, h: H, W, H };
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const bpp = 4, stride = W * bpp;
  let prev = Buffer.alloc(stride), cur = Buffer.alloc(stride);
  let minx = W, miny = H, maxx = -1, maxy = -1, p = 0;
  for (let y = 0; y < H; y++) {
    const f = raw[p++];
    for (let i = 0; i < stride; i++) {
      const x = raw[p + i];
      const a = i >= bpp ? cur[i - bpp] : 0, b = prev[i], c = i >= bpp ? prev[i - bpp] : 0;
      let v;
      if (f === 0) v = x;
      else if (f === 1) v = x + a;
      else if (f === 2) v = x + b;
      else if (f === 3) v = x + ((a + b) >> 1);
      else {
        const pa = Math.abs(b - c), pb = Math.abs(a - c), pc = Math.abs(a + b - 2 * c);
        v = x + (pa <= pb && pa <= pc ? a : pb <= pc ? b : c);
      }
      cur[i] = v & 255;
    }
    p += stride;
    for (let x = 0; x < W; x++) {
      if (cur[x * 4 + 3] > 8) { if (x < minx) minx = x; if (x > maxx) maxx = x; if (y < miny) miny = y; if (y > maxy) maxy = y; }
    }
    [prev, cur] = [cur, prev];
  }
  if (maxx < 0) return { x: 0, y: 0, w: W, h: H, W, H };
  return { x: minx, y: miny, w: maxx - minx + 1, h: maxy - miny + 1, W, H };
}

export function logoHtml(marca, raiz = RAIZ) {
  const archivo = path.join(raiz, marca.logo.archivo);
  if (!fs.existsSync(archivo)) throw new Error(`No existe el logo ${marca.logo.archivo} (brand.yaml, logo.archivo).`);
  const r = recorteAlfa(fs.readFileSync(archivo));
  const pct = (n) => `${+(n * 100).toFixed(4)}%`;
  const img = `<img alt="Bujía" src="${pathToFileURL(archivo).href}" style="width:${pct(r.W / r.w)};left:${pct(-r.x / r.w)};top:${pct(-r.y / r.h)}">`;
  return `<span class="logo" style="aspect-ratio:${r.w} / ${r.h}">${img}</span>`;
}

// ---------------------------------------------------------------- JPEG

export function dimensionesJpeg(buf) {
  if (buf[0] !== 0xff || buf[1] !== 0xd8) throw new Error('No es un JPEG.');
  let i = 2;
  while (i < buf.length) {
    if (buf[i] !== 0xff) { i++; continue; }
    const m = buf[i + 1];
    if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) {
      return { alto: buf.readUInt16BE(i + 5), ancho: buf.readUInt16BE(i + 7) };
    }
    i += 2 + buf.readUInt16BE(i + 2);
  }
  throw new Error('No encontré el tamaño del JPEG.');
}

function formatoImagen(buf) {
  if (buf[0] === 0xff && buf[1] === 0xd8) return 'jpeg';
  if (buf.subarray(1, 4).toString('latin1') === 'PNG') return 'png';
  if (buf.subarray(0, 4).toString('latin1') === 'RIFF' && buf.subarray(8, 12).toString('latin1') === 'WEBP') return 'webp';
  if (buf.subarray(4, 12).toString('latin1').startsWith('ftyp')) return 'heic';
  return null;
}

// ---------------------------------------------------------------- motor de plantillas
// Marcadores: {{campo}}  {{a.b}}  {{#lista}}...{{/lista}} (repite o muestra si hay valor)  {{^campo}}...{{/campo}} (si no hay valor)
// Dentro de un bloque: {{_n}} (1, 2, 3...), {{_total}}, y los campos del elemento; lo demás se busca hacia afuera.

const RE_TAG = /\{\{\s*([#^/]?)\s*([\w.\-]+)\s*\}\}/g;

export function parsearPlantilla(src) {
  const raiz = { hijos: [] };
  const pila = [raiz];
  let ultimo = 0;
  const texto = (t) => { if (t) pila.at(-1).hijos.push({ t: 'texto', v: t }); };
  for (const m of src.matchAll(RE_TAG)) {
    texto(src.slice(ultimo, m.index));
    ultimo = m.index + m[0].length;
    const [, op, nombre] = m;
    if (op === '#' || op === '^') {
      const nodo = { t: op === '#' ? 'seccion' : 'inversa', nombre, hijos: [] };
      pila.at(-1).hijos.push(nodo);
      pila.push(nodo);
    } else if (op === '/') {
      const cima = pila.pop();
      if (!cima || cima.nombre !== nombre) throw new Error(`Plantilla: el bloque {{/${nombre}}} no cierra el bloque abierto.`);
    } else {
      pila.at(-1).hijos.push({ t: 'var', nombre });
    }
  }
  texto(src.slice(ultimo));
  if (pila.length !== 1) throw new Error(`Plantilla: el bloque {{#${pila.at(-1).nombre}}} no se cierra.`);
  return raiz;
}

function buscar(nombre, ambitos) {
  if (nombre === '.') return ambitos.at(-1);
  const [primero, ...resto] = nombre.split('.');
  for (let i = ambitos.length - 1; i >= 0; i--) {
    const a = ambitos[i];
    if (a && typeof a === 'object' && !Array.isArray(a) && primero in a) {
      let v = a[primero];
      for (const r of resto) v = v == null ? undefined : v[r];
      return v;
    }
  }
  return undefined;
}

const verdadero = (v) => (Array.isArray(v) ? v.length > 0 : v !== undefined && v !== null && v !== '' && v !== false);

export function renderizarNodos(nodos, ambitos) {
  let out = '';
  for (const n of nodos) {
    if (n.t === 'texto') out += n.v;
    else if (n.t === 'var') {
      const v = buscar(n.nombre, ambitos);
      if (v !== undefined && v !== null && typeof v !== 'object') out += String(v);
    } else if (n.t === 'inversa') {
      if (!verdadero(buscar(n.nombre, ambitos))) out += renderizarNodos(n.hijos, ambitos);
    } else {
      const v = buscar(n.nombre, ambitos);
      if (!verdadero(v)) continue;
      if (Array.isArray(v)) {
        v.forEach((item, i) => {
          const extra = { _n: i + 1, _total: v.length };
          out += renderizarNodos(n.hijos, [...ambitos, extra, item]);
        });
      } else if (typeof v === 'object') out += renderizarNodos(n.hijos, [...ambitos, v]);
      else out += renderizarNodos(n.hijos, ambitos);
    }
  }
  return out;
}

function nombresUsados(nodos, set = new Set()) {
  for (const n of nodos) {
    if (n.nombre) set.add(n.nombre.split('.')[0]);
    if (n.hijos) nombresUsados(n.hijos, set);
  }
  return set;
}

// ---------------------------------------------------------------- plantillas (carga y comprobación)

export const DIR_PLANTILLAS = (raiz = RAIZ) => path.join(raiz, 'social', 'plantillas');

export function listarPlantillas(raiz = RAIZ) {
  const dir = DIR_PLANTILLAS(raiz);
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true })
    .filter((d) => d.isDirectory() && fs.existsSync(path.join(dir, d.name, 'plantilla.yaml')))
    .map((d) => d.name).sort();
}

const INTERNOS = new Set(['logo_html', 'src', 'pos', '_n', '_total']);

export function cargarPlantilla(nombre, raiz = RAIZ) {
  const dir = path.join(DIR_PLANTILLAS(raiz), nombre);
  if (!fs.existsSync(path.join(dir, 'plantilla.yaml'))) {
    const hay = listarPlantillas(raiz);
    throw new Error(`No existe la plantilla «${nombre}». Disponibles: ${hay.join(', ') || '(ninguna)'}.`);
  }
  const m = parseYaml(fs.readFileSync(path.join(dir, 'plantilla.yaml'), 'utf8'));
  m.dir = dir;
  m.css = fs.readFileSync(path.join(dir, m.estilo || 'estilo.css'), 'utf8');
  m.arboles = {};
  const problemas = [];
  const conocidos = new Set([...INTERNOS, ...Object.keys(m.campos || {})]);
  const juntar = (campos) => {
    for (const [k, d] of Object.entries(campos || {})) {
      conocidos.add(k); conocidos.add(`n_${k}`);
      if (d.tipo === 'marco') conocidos.add(`${k}_var`);
      if (d.tipo === 'lista') juntar(d.campos);
    }
  };
  for (const t of Object.values(m.tipos)) juntar(t.campos);
  for (const [tipo, t] of Object.entries(m.tipos)) {
    const archivo = path.join(dir, t.archivo);
    if (!fs.existsSync(archivo)) { problemas.push(`Plantilla ${nombre}: falta ${t.archivo} (tipo ${tipo}).`); continue; }
    m.arboles[tipo] = parsearPlantilla(fs.readFileSync(archivo, 'utf8'));
    const usados = nombresUsados(m.arboles[tipo].hijos);
    for (const u of usados) if (!conocidos.has(u)) problemas.push(`Plantilla ${nombre}/${t.archivo}: el marcador «${u}» no es un campo declarado en plantilla.yaml.`);
    for (const c of Object.keys(t.campos || {})) if (!usados.has(c) && !usados.has(`${c}_var`)) problemas.push(`Plantilla ${nombre}/${t.archivo}: declara el campo «${c}» pero el HTML no lo usa.`);
    for (const g of t.globales || []) if (!usados.has(g)) problemas.push(`Plantilla ${nombre}/${t.archivo}: declara el global «${g}» pero el HTML no lo usa.`);
  }
  if (problemas.length) throw new Error(problemas.join('\n'));
  return m;
}

// ---------------------------------------------------------------- validación de la pieza

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');

export const ENFOQUES = {
  arriba: '50% 0%', centro: '50% 50%', abajo: '50% 100%', izquierda: '0% 50%', derecha: '100% 50%',
};

// Texto con *resalte*. Un asterisco literal se escribe \*.
export function textoRico(s) {
  const partes = s.split(/(?<!\\)\*/);
  if (partes.length % 2 === 0) return { error: 'tiene un asterisco sin cerrar (los resaltes van como *palabra*; un asterisco suelto se escribe \\*)' };
  if (partes.some((p, i) => i % 2 === 1 && p.trim() === '')) return { error: 'tiene un resalte vacío (**)' };
  const limpio = (p) => esc(p.replace(/\\\*/g, '*')).replace(/\r?\n/g, '<br>');
  return { html: partes.map((p, i) => (i % 2 ? `<em>${limpio(p)}</em>` : limpio(p))).join('') };
}

function procesarFoto(v, ruta, ent, errores) {
  let archivo = v, enfoque = 'centro';
  if (v && typeof v === 'object' && !Array.isArray(v)) {
    const raros = Object.keys(v).filter((k) => !['ruta', 'enfoque'].includes(k));
    if (raros.length) errores.push(`${ruta}: campos desconocidos en la foto (${raros.join(', ')}). Usa «ruta» y «enfoque».`);
    archivo = v.ruta;
    enfoque = v.enfoque ?? 'centro';
  }
  if (typeof archivo !== 'string' || !archivo.trim()) { errores.push(`${ruta}: la foto debe ser una ruta (fotos/a.jpg) o {ruta, enfoque}.`); return undefined; }
  if (!(enfoque in ENFOQUES)) { errores.push(`${ruta}: enfoque «${enfoque}» no válido. Usa: ${Object.keys(ENFOQUES).join(', ')}.`); enfoque = 'centro'; }
  const abs = path.resolve(ent.base, archivo);
  if (!fs.existsSync(abs) || !fs.statSync(abs).isFile()) { errores.push(`${ruta}: no existe la foto ${archivo} (la busqué en ${abs}).`); return undefined; }
  const fmt = formatoImagen(fs.readFileSync(abs).subarray(0, 16));
  if (!['jpeg', 'png', 'webp'].includes(fmt)) {
    errores.push(`${ruta}: ${archivo} ${fmt === 'heic' ? 'es HEIC (de iPhone); expórtala a JPG' : 'no es JPG, PNG ni WebP'}.`);
    return undefined;
  }
  return { src: pathToFileURL(abs).href, pos: ENFOQUES[enfoque] };
}

function porDefecto(def, ent, indice) {
  const d = def.por_defecto;
  if (d === undefined) return undefined;
  if (Array.isArray(d)) return d[indice % d.length];
  if (d && typeof d === 'object' && 'contacto' in d) return ent.marca.contacto?.[d.contacto];
  return d;
}

function procesarCampos(obj, campos, ruta, ent, errores, indice = 0) {
  const ctx = {};
  if (obj === null || typeof obj !== 'object' || Array.isArray(obj)) { errores.push(`${ruta}: debe ser un bloque con campos (${Object.keys(campos).join(', ')}).`); return ctx; }
  for (const k of Object.keys(obj)) {
    if (!(k in campos)) errores.push(`${ruta}: campo desconocido «${k}». Campos válidos: ${Object.keys(campos).join(', ')}.`);
  }
  for (const [nombre, def] of Object.entries(campos)) {
    const r = `${ruta}, campo «${nombre}»`;
    let v = obj[nombre];
    if (v === undefined || v === null || v === '') {
      v = porDefecto(def, ent, indice);
      if (v === undefined || v === null || v === '') {
        if (def.requerido) errores.push(`${r}: falta (es obligatorio).`);
        continue;
      }
    }
    switch (def.tipo) {
      case 'texto': case 'rico': {
        if (typeof v !== 'string' && typeof v !== 'number') { errores.push(`${r}: debe ser texto.`); break; }
        const s = String(v).trim();
        if (!s) { if (def.requerido) errores.push(`${r}: está vacío.`); break; }
        if (def.max && [...s].length > def.max) { errores.push(`${r}: tiene ${[...s].length} caracteres y el máximo es ${def.max}.`); break; }
        if (def.tipo === 'rico') {
          const t = textoRico(s);
          if (t.error) { errores.push(`${r}: ${t.error}.`); break; }
          ctx[nombre] = t.html;
        } else ctx[nombre] = esc(s).replace(/\r?\n/g, '<br>');
        break;
      }
      case 'foto': {
        const f = procesarFoto(v, r, ent, errores);
        if (f) ctx[nombre] = f;
        break;
      }
      case 'fotos': {
        if (!Array.isArray(v)) { errores.push(`${r}: debe ser una lista de fotos.`); break; }
        if (v.length < (def.min ?? 1) || v.length > (def.max ?? 99)) { errores.push(`${r}: lleva ${v.length} foto(s) y se aceptan de ${def.min ?? 1} a ${def.max}.`); break; }
        ctx[nombre] = v.map((f, i) => procesarFoto(f, `${ruta}, ${nombre}[${i + 1}]`, ent, errores)).filter(Boolean);
        ctx[`n_${nombre}`] = ctx[nombre].length;
        break;
      }
      case 'marco': {
        const op = def.opciones || Object.keys(MARCOS);
        if (!op.includes(v)) { errores.push(`${r}: «${v}» no está en la paleta. Opciones: ${op.join(', ')}.`); break; }
        ctx[`${nombre}_var`] = MARCOS[v];
        break;
      }
      case 'lista': {
        if (!Array.isArray(v)) { errores.push(`${r}: debe ser una lista.`); break; }
        if (v.length < (def.min ?? 1) || v.length > (def.max ?? 99)) { errores.push(`${r}: lleva ${v.length} elemento(s) y se aceptan de ${def.min ?? 1} a ${def.max}.`); break; }
        ctx[nombre] = v.map((el, i) => procesarCampos(el, def.campos, `${ruta}, ${nombre}[${i + 1}]`, ent, errores, i));
        break;
      }
      default: errores.push(`Plantilla: tipo de campo desconocido «${def.tipo}» en «${nombre}».`);
    }
  }
  return ctx;
}

// ---------------------------------------------------------------- caption

const RE_EXENTOS = /https?:\/\/\S+|www\.\S+|@[\w.]+/gu;
const RE_HASHTAG = /#[\p{L}\p{N}_]+/gu;

// Reglas de references/carruseles.md. Siglas: no hay excepción. «LED», «USB» o «WhatsApp»
// se escriben en minúscula (led, usb, whatsapp), porque la regla es una sola mayúscula en todo el texto.
// Quedan exentos de la regla de mayúsculas: la @cuenta y cualquier @mención, las URL y los números.
export function validarCaption(texto, { cuenta = '@bujiaprojectmusic' } = {}) {
  const fallas = [];
  const lineas = texto.split(/\r?\n/);
  const falla = (linea, columna, motivo) => fallas.push({ linea, columna, motivo });
  if (!texto.trim()) { falla(1, 1, 'el caption está vacío'); return fallas; }
  const primera = lineas.findIndex((l) => l.trim());
  const col0 = lineas[primera].search(/\S/);
  const c0 = lineas[primera][col0];
  if (c0 === '¡' || c0 === '¿') falla(primera + 1, col0 + 1, `no abras con «${c0}»; el signo de apertura se omite (el de cierre sí puede ir)`);
  let primeraLetraVista = false;
  lineas.forEach((linea, i) => {
    for (const m of linea.matchAll(RE_HASHTAG)) {
      if (m[0] !== m[0].toLowerCase()) falla(i + 1, m.index + 1, `el hashtag ${m[0]} debe ir en minúscula (${m[0].toLowerCase()})`);
    }
    const limpio = linea.replace(RE_EXENTOS, (s) => ' '.repeat(s.length)).replace(RE_HASHTAG, (s) => ' '.repeat(s.length));
    let col = 0;
    for (const ch of limpio) {
      col++;
      if (!/\p{L}/u.test(ch)) continue;
      if (!primeraLetraVista) { primeraLetraVista = true; continue; }
      if (ch !== ch.toLowerCase()) falla(i + 1, col, `mayúscula «${ch}»: solo la primera letra del texto puede ir en mayúscula (escribe «${ch.toLowerCase()}»; las siglas también van en minúscula)`);
    }
  });
  if (!texto.includes(cuenta)) falla(1, 1, `falta la cuenta ${cuenta}`);
  if ([...texto].length > 2200) falla(1, 1, `pasa del límite de 2200 caracteres de Instagram (${[...texto].length})`);
  const nh = (texto.match(RE_HASHTAG) || []).length;
  if (nh > 30) falla(1, 1, `Instagram acepta hasta 30 hashtags y hay ${nh}`);
  return fallas;
}

export function revisarCaptionArchivo(archivo, marca = cargarMarca()) {
  if (!fs.existsSync(archivo)) return [{ linea: 0, columna: 0, motivo: `no existe el archivo ${archivo}` }];
  return validarCaption(fs.readFileSync(archivo, 'utf8'), { cuenta: marca.marca.cuenta });
}

// ---------------------------------------------------------------- pieza

export function cargarPieza(archivo) {
  const abs = path.resolve(archivo);
  if (!fs.existsSync(abs)) throw new Error(`No existe el archivo de especificación ${archivo}.`);
  try {
    return { spec: parseYaml(fs.readFileSync(abs, 'utf8')), base: path.dirname(abs), abs };
  } catch (e) {
    throw new Error(`El YAML de ${archivo} no se puede leer: ${e.message.split('\n')[0]}\n  Pista: entrecomilla los textos que empiezan con * o contienen «: » (ejemplo: texto: "Con *resalte*").`);
  }
}

// Devuelve { errores, avisos, plan }. `plan` es lo que necesita el render.
export function validarPieza(archivo, { raiz = RAIZ, marca = cargarMarca(raiz) } = {}) {
  const errores = [], avisos = [];
  let cargada;
  try { cargada = cargarPieza(archivo); } catch (e) { return { errores: [e.message], avisos, plan: null }; }
  const { spec, base } = cargada;
  if (!spec || typeof spec !== 'object' || Array.isArray(spec)) return { errores: ['La especificación debe ser un bloque YAML con «plantilla» y «slides».'], avisos, plan: null };
  if (!spec.plantilla) return { errores: [`Falta el campo «plantilla». Disponibles: ${listarPlantillas(raiz).join(', ')}.`], avisos, plan: null };
  let pl;
  try { pl = cargarPlantilla(spec.plantilla, raiz); } catch (e) { return { errores: [e.message], avisos, plan: null }; }
  const ent = { marca, base, raiz };
  const permitidos = ['plantilla', 'slides', 'caption', ...Object.keys(pl.campos || {})];
  for (const k of Object.keys(spec)) if (!permitidos.includes(k)) errores.push(`Campo desconocido «${k}» en la pieza. Válidos: ${permitidos.join(', ')}.`);

  // Los globales (p. ej. encabezado) son obligatorios solo si algún slide los usa; eso se revisa por slide.
  const defsGlobales = Object.fromEntries(Object.entries(pl.campos || {}).map(([k, d]) => [k, { ...d, requerido: false }]));
  const erroresGlobales = [];
  const globales = procesarCampos(Object.fromEntries(Object.keys(defsGlobales).map((k) => [k, spec[k]])), defsGlobales, 'Pieza', ent, erroresGlobales);
  errores.push(...erroresGlobales);

  const slides = [];
  if (!Array.isArray(spec.slides) || spec.slides.length === 0) errores.push('Falta «slides» (una lista con al menos un slide).');
  else {
    const min = pl.min_slides ?? 1, max = pl.max_slides ?? 20;
    if (spec.slides.length < min || spec.slides.length > max) errores.push(`La plantilla ${pl.nombre} acepta de ${min} a ${max} slides y la pieza tiene ${spec.slides.length}.`);
    spec.slides.forEach((s, i) => {
      const n = i + 1;
      if (!s || typeof s !== 'object' || Array.isArray(s)) { errores.push(`Slide ${n}: debe ser un bloque con «tipo» y sus campos.`); return; }
      const t = pl.tipos[s.tipo];
      if (!s.tipo) { errores.push(`Slide ${n}: falta «tipo». Tipos de ${pl.nombre}: ${Object.keys(pl.tipos).join(', ')}.`); return; }
      if (!t) { errores.push(`Slide ${n}: tipo «${s.tipo}» desconocido. Tipos de ${pl.nombre}: ${Object.keys(pl.tipos).join(', ')}.`); return; }
      const { tipo, ...resto } = s;
      const ctx = procesarCampos(resto, t.campos || {}, `Slide ${n} (${tipo})`, ent, errores);
      for (const g of t.globales || []) {
        if (spec[g] === undefined || spec[g] === null || spec[g] === '') errores.push(`Slide ${n} (${tipo}): falta el campo «${g}» de la pieza (lo usa este tipo de slide).`);
      }
      slides.push({ n, tipo, ctx });
    });
  }

  let captionRuta = null;
  if (spec.caption !== undefined) {
    if (typeof spec.caption !== 'string') errores.push('«caption» debe ser la ruta de un archivo de texto (caption.txt).');
    else {
      captionRuta = path.resolve(base, spec.caption);
      for (const f of revisarCaptionArchivo(captionRuta, marca)) errores.push(`Caption ${spec.caption}${f.linea ? `, línea ${f.linea}, columna ${f.columna}` : ''}: ${f.motivo}.`);
    }
  } else avisos.push('La pieza no tiene «caption»; no se copiará ningún pie de foto.');

  return { errores, avisos, plan: errores.length ? null : { pl, globales, slides, captionRuta, marca, raiz } };
}

// ---------------------------------------------------------------- HTML

export function htmlSlide(plan, slide) {
  const { pl, globales, marca, raiz } = plan;
  const fuentes = cssFuentes(marca, raiz);
  if (fuentes.errores.length) throw new Error(fuentes.errores.join('\n'));
  const vars = Object.entries(variablesCss(marca)).map(([k, v]) => `--${k}:${v};`).join('');
  const ambito = {
    ...globales,
    logo_html: logoHtml(marca, raiz),
    ...slide.ctx,
  };
  const cuerpo = renderizarNodos(pl.arboles[slide.tipo].hijos, [ambito]);
  if (cuerpo.includes('{{')) throw new Error(`Plantilla ${pl.nombre}: quedó un marcador sin resolver en el slide ${slide.n}.`);
  return `<!doctype html>
<html lang="es"><head><meta charset="utf-8"><title>${esc(pl.nombre)} ${slide.n}</title>
<style>
${fuentes.css}
:root{${vars}}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:${pl.ancho}px;height:${pl.alto}px;overflow:hidden;background:var(--fondo);color:var(--texto);font-family:var(--fuente-datos)}
em{font-style:normal;color:var(--acento-secundario)}
.logo{display:block;position:relative;overflow:hidden}
.logo img{position:absolute;display:block;max-width:none}
[data-ajusta]{display:flex;align-items:center;overflow:hidden}
[data-ajusta] .t{width:100%;min-width:0}
img.foto{display:block;width:100%;height:100%;object-fit:cover}
${pl.css}
</style></head><body>
${cuerpo}
</body></html>`;
}

// ---------------------------------------------------------------- render

async function cargarPlaywright() {
  try { return await import('playwright'); } catch { /* sigue */ }
  try { return createRequire(import.meta.url)('playwright'); } catch (e) {
    throw new Error(`No encontré Playwright (${e.message.split('\n')[0]}). Corre «npm install» en social/herramientas.`);
  }
}

const PRUEBA_FUENTES = 'Aáñ¿¡0';

export async function renderizar(plan, salida, { conservarHtml = false, log = () => {} } = {}) {
  const { chromium } = await cargarPlaywright();
  fs.mkdirSync(salida, { recursive: true });
  for (const f of fs.readdirSync(salida)) if (/^slide-\d+\.jpg$/.test(f)) fs.unlinkSync(path.join(salida, f));
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'bujia-social-'));
  const errores = [];
  const salidas = [];
  const browser = await chromium.launch();
  try {
    const ctx = await browser.newContext({ viewport: { width: plan.pl.ancho, height: plan.pl.alto }, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    for (const slide of plan.slides) {
      const etiqueta = `Slide ${slide.n} (${slide.tipo})`;
      const html = htmlSlide(plan, slide);
      const archivoHtml = path.join(conservarHtml ? fs.mkdirSync(path.join(salida, '_html'), { recursive: true }) && path.join(salida, '_html') : tmp, `slide-${slide.n}.html`);
      fs.writeFileSync(archivoHtml, html);
      await page.goto(pathToFileURL(archivoHtml).href);
      await page.evaluate(() => document.fonts.ready);
      const fuentes = await page.evaluate(async ({ familias, prueba }) => {
        const malas = [];
        for (const f of familias) {
          for (const peso of f.pesos) {
            const r = await document.fonts.load(`${peso} 40px "${f.familia}"`, prueba);
            if (!r.length || r.some((x) => x.status !== 'loaded')) malas.push(`${f.familia} ${peso}`);
          }
        }
        return malas;
      }, { familias: familiasMarca(plan.marca), prueba: PRUEBA_FUENTES });
      if (fuentes.length) { errores.push(`${etiqueta}: no cargaron las fuentes ${fuentes.join(', ')}.`); continue; }
      const rotas = await page.evaluate(async () => {
        const malas = [];
        for (const img of document.images) {
          try { await img.decode(); } catch { /* se revisa abajo */ }
          if (!img.naturalWidth) malas.push(img.getAttribute('src'));
        }
        return malas;
      });
      if (rotas.length) { errores.push(`${etiqueta}: no se pudo leer la imagen ${decodeURIComponent(rotas[0])}.`); continue; }
      const ajuste = await page.evaluate(() => {
        const res = [];
        const px = (v) => parseFloat(v) || 0;
        for (const caja of document.querySelectorAll('[data-ajusta]')) {
          const t = caja.querySelector('.t') || caja;
          const min = px(caja.dataset.min || '24'), paso = px(caja.dataset.paso || '2');
          const cs = getComputedStyle(caja);
          const cabe = () => {
            const ancho = caja.clientWidth - px(cs.paddingLeft) - px(cs.paddingRight);
            const alto = caja.clientHeight - px(cs.paddingTop) - px(cs.paddingBottom);
            return t.offsetHeight <= alto + 1 && t.scrollWidth <= ancho + 1;
          };
          const inicial = px(cs.fontSize);
          let tam = inicial;
          while (!cabe() && tam - paso >= min) { tam -= paso; caja.style.fontSize = `${tam}px`; }
          if (!cabe() && tam > min) { tam = min; caja.style.fontSize = `${tam}px`; }
          res.push({ campo: caja.dataset.campo || '(sin nombre)', de: inicial, a: tam, min, ok: cabe() });
        }
        return res;
      });
      let falla = false;
      for (const a of ajuste) {
        if (!a.ok) { errores.push(`${etiqueta}: el texto de «${a.campo}» no cabe ni con la letra mínima de ${a.min} px. Acórtalo.`); falla = true; }
        else if (a.a < a.de) log(`${etiqueta}: «${a.campo}» bajó de ${a.de} a ${a.a} px para caber.`);
      }
      if (falla) continue;
      const jpg = path.join(salida, `slide-${slide.n}.jpg`);
      await page.screenshot({ path: jpg, type: 'jpeg', quality: 90, scale: 'css', animations: 'disabled' });
      const d = dimensionesJpeg(fs.readFileSync(jpg));
      if (d.ancho !== plan.pl.ancho || d.alto !== plan.pl.alto) errores.push(`${etiqueta}: salió de ${d.ancho} x ${d.alto} y debía ser ${plan.pl.ancho} x ${plan.pl.alto}.`);
      salidas.push(jpg);
    }
  } finally {
    await browser.close();
    fs.rmSync(tmp, { recursive: true, force: true });
  }
  if (!errores.length && plan.captionRuta) {
    const dest = path.join(salida, 'caption.txt');
    fs.copyFileSync(plan.captionRuta, dest);
    salidas.push(dest);
  }
  return { errores, salidas };
}

// ---------------------------------------------------------------- CLI

const dentroDe = (hijo, padre) => { const r = path.relative(padre, hijo); return r === '' || (!r.startsWith('..') && !path.isAbsolute(r)); };

export function describirPlantillas(raiz = RAIZ) {
  const lineas = [];
  const tipoTxt = (d) => ({
    texto: 'texto', rico: 'texto con *resalte*', foto: 'foto', marco: `marco (${(d.opciones || Object.keys(MARCOS)).join('|')})`,
    fotos: `fotos (${d.min ?? 1} a ${d.max})`, lista: `lista (${d.min ?? 1} a ${d.max})`,
  }[d.tipo] || d.tipo);
  const campos = (cs, sangria) => {
    for (const [k, d] of Object.entries(cs)) {
      const extra = [d.requerido ? 'obligatorio' : 'opcional'];
      if (d.por_defecto !== undefined) extra.push(`por defecto: ${typeof d.por_defecto === 'object' && !Array.isArray(d.por_defecto) ? `contacto.${d.por_defecto.contacto}` : JSON.stringify(d.por_defecto)}`);
      if (d.max && !d.tipo.startsWith('foto') && d.tipo !== 'lista') extra.push(`máx. ${d.max} caracteres`);
      lineas.push(`${sangria}${k.padEnd(12)} ${tipoTxt(d)}; ${extra.join('; ')}${d.descripcion ? `. ${d.descripcion}` : ''}`);
      if (d.tipo === 'lista') campos(d.campos, sangria + '    ');
    }
  };
  for (const n of listarPlantillas(raiz)) {
    const p = cargarPlantilla(n, raiz);
    lineas.push(`${p.nombre}  (${p.ancho} x ${p.alto}, ${p.min_slides ?? 1} a ${p.max_slides ?? 20} slides)`, `  ${p.descripcion}`);
    if (p.campos) { lineas.push('  Campos de la pieza:'); campos(p.campos, '    '); }
    for (const [tipo, t] of Object.entries(p.tipos)) {
      lineas.push(`  Slide «${tipo}»: ${t.descripcion}`);
      if (t.globales?.length) lineas.push(`    usa de la pieza: ${t.globales.join(', ')}`);
      campos(t.campos || {}, '    ');
    }
    lineas.push('');
  }
  return lineas.join('\n');
}

const AYUDA = `Uso:
  node bujia_social.mjs armar pieza.yaml -o carpeta_salida [--conservar-html]
  node bujia_social.mjs validar pieza.yaml
  node bujia_social.mjs caption archivo.txt
  node bujia_social.mjs plantillas`;

export async function main(argv, { out = (s) => console.log(s), err = (s) => console.error(s) } = {}) {
  const [cmd, ...resto] = argv;
  if (!cmd || cmd === '-h' || cmd === '--help') { out(AYUDA); return cmd ? 0 : 2; }
  const marca = cargarMarca();
  const imprimirErrores = (lista) => { for (const e of lista) err(`Error: ${e}`); err(`${lista.length} error(es).`); };
  if (cmd === 'plantillas') { out(describirPlantillas()); return 0; }
  if (cmd === 'caption') {
    if (!resto[0]) { err('Falta el archivo. Uso: caption archivo.txt'); return 2; }
    const fallas = revisarCaptionArchivo(resto[0], marca);
    if (fallas.length) {
      for (const f of fallas) err(`${resto[0]}${f.linea ? `:${f.linea}:${f.columna}` : ''}: ${f.motivo}`);
      err(`${fallas.length} problema(s) en el caption.`);
      return 1;
    }
    out('Caption correcto.');
    return 0;
  }
  if (cmd === 'validar' || cmd === 'armar') {
    let archivo, salida, conservarHtml = false;
    for (let i = 0; i < resto.length; i++) {
      if (resto[i] === '-o' || resto[i] === '--salida') salida = resto[++i];
      else if (resto[i] === '--conservar-html') conservarHtml = true;
      else if (!archivo) archivo = resto[i];
      else { err(`Argumento inesperado «${resto[i]}».\n${AYUDA}`); return 2; }
    }
    if (!archivo) { err(`Falta el archivo de la pieza.\n${AYUDA}`); return 2; }
    if (cmd === 'armar' && !salida) { err(`Falta -o carpeta_salida.\n${AYUDA}`); return 2; }
    const { errores, avisos, plan } = validarPieza(archivo, { marca });
    for (const a of avisos) err(`Aviso: ${a}`);
    if (errores.length) { imprimirErrores(errores); return 1; }
    if (cmd === 'validar') { out(`Pieza correcta: ${plan.slides.length} slide(s) con la plantilla ${plan.pl.nombre}.`); return 0; }
    const abs = path.resolve(salida);
    if (dentroDe(abs, RAIZ) && !dentroDe(abs, path.join(RAIZ, 'social'))) err(`Aviso: la carpeta de salida ${abs} queda dentro del repo fuera de social/. Las piezas van en social/ o fuera del repo.`);
    let r;
    try { r = await renderizar(plan, abs, { conservarHtml, log: (s) => err(`Ajuste: ${s}`) }); } catch (e) { imprimirErrores([e.message]); return 1; }
    if (r.errores.length) { imprimirErrores(r.errores); return 1; }
    for (const s of r.salidas) out(s);
    out(`Listo: ${plan.slides.length} slide(s) de ${plan.pl.ancho} x ${plan.pl.alto} en ${abs}.`);
    return 0;
  }
  err(`Subcomando desconocido «${cmd}».\n${AYUDA}`);
  return 2;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main(process.argv.slice(2)).then((c) => { process.exitCode = c; }, (e) => { console.error(`Error: ${e.message}`); process.exitCode = 1; });
}
