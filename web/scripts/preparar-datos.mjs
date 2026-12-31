// Prepara public/datos/*.json desde la capa oro (../data/public/oro), la misma que lee Power BI.
// Agrega por cultivo (no por subpartida) para que cada página descargue poco: el tablero web no necesita el
// detalle de 10 dígitos. Un archivo por página + base.json (catálogos y fecha de corte).
import { mkdirSync, readFileSync, writeFileSync, copyFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const AQUI = dirname(fileURLToPath(import.meta.url));
const PUBLIC = join(AQUI, "..", "..", "data", "public");
const ORO = join(PUBLIC, "oro");
const SALIDA = join(AQUI, "..", "public", "datos");

/** CSV RFC 4180 (comillas dobles, comas dentro de comillas). Devuelve objetos por encabezado. */
export function leerCsv(ruta) {
  const texto = readFileSync(ruta, "utf8").replace(/^﻿/, "");
  const filas = [];
  let campo = "", fila = [], comillas = false;
  for (let i = 0; i < texto.length; i++) {
    const c = texto[i];
    if (comillas) {
      if (c === '"' && texto[i + 1] === '"') { campo += '"'; i++; }
      else if (c === '"') comillas = false;
      else campo += c;
    } else if (c === '"') comillas = true;
    else if (c === ",") { fila.push(campo); campo = ""; }
    else if (c === "\n" || c === "\r") {
      if (c === "\r" && texto[i + 1] === "\n") i++;
      fila.push(campo); filas.push(fila); fila = []; campo = "";
    } else campo += c;
  }
  if (campo !== "" || fila.length) { fila.push(campo); filas.push(fila); }
  const [cab, ...resto] = filas.filter((f) => f.length > 1 || f[0] !== "");
  return resto.map((f) => Object.fromEntries(cab.map((k, j) => [k, f[j] ?? ""])));
}

const oro = (t) => leerCsv(join(ORO, `${t}.csv`));
const n = (x) => (x === "" || x == null ? null : Number(x));

export function preparar() {
  const cultivos = oro("d_cultivo").map((c) => ({ c: c.cultivo, g: c.grupo, o: Number(c.orden) })).sort((a, b) => a.o - b.o);
  const iCult = new Map(cultivos.map((c, i) => [c.c, i]));
  const deCodigo = new Map(oro("d_producto").map((p) => [p.codigo, iCult.get(p.cultivo)]));

  // Suma por clave (la clave es un arreglo serializado) → filas [...clave, valor(es)]
  const sumar = (filas, clave, valores) => {
    const acc = new Map();
    for (const f of filas) {
      const k = clave(f);
      if (k == null || k.some((x) => x === undefined)) continue;
      const s = JSON.stringify(k);
      const prev = acc.get(s) ?? valores.map(() => 0);
      valores.forEach((v, j) => (prev[j] += v(f)));
      acc.set(s, prev);
    }
    return [...acc].map(([k, v]) => [...JSON.parse(k), ...v.map((x) => Math.round(x))]);
  };
  const cult = (f) => deCodigo.get(f.codigo);

  const mensual = oro("h_producto_mensual");
  const m = sumar(mensual, (f) => [cult(f), +f.anio, +f.mes], [(f) => +f.valor_fob]);
  const p = sumar(oro("h_producto_peso"), (f) => [cult(f), +f.anio], [(f) => +f.valor_fob, (f) => +f.peso_kg]);
  const ultimo = mensual.reduce((a, f) => (+f.anio * 100 + +f.mes > a.anio * 100 + a.mes ? { anio: +f.anio, mes: +f.mes } : a), { anio: 0, mes: 0 });
  const cerrado = Math.max(...p.map((r) => r[1]));

  const paisesFilas = oro("h_producto_pais");
  const paises = [...new Set(paisesFilas.map((f) => f.pais))].sort();
  const iPais = new Map(paises.map((x, i) => [x, i]));
  const mercados = sumar(paisesFilas, (f) => [cult(f), +f.anio, iPais.get(f.pais)], [(f) => +f.valor_fob]);

  const dEmp = new Map(oro("d_empresa").map((e) => [e.id_empresa, e.empresa]));
  const agro = oro("h_empresa_agro");
  const ids = [...new Set(agro.map((f) => f.id_empresa))];
  const iEmp = new Map(ids.map((x, i) => [x, i]));
  const empresas = {
    ids,
    nombres: ids.map((id) => (id === "RESTO" ? "Resto de empresas" : dEmp.get(id) ?? id)),
    f: agro.map((f) => [+f.anio, iEmp.get(f.id_empresa), n(f.rango), Math.round(+f.valor_fob)]),
  };

  const aduana = oro("h_aduana");
  const piura = {
    paita: aduana.filter((f) => f.aduana === "PAITA").map((f) => [+f.anio, +f.trimestre, Math.round(+f.valor_fob)]),
    peru: sumar(aduana.filter((f) => f.trimestre === "0"), (f) => [+f.anio], [(f) => +f.valor_fob]),
    agro: sumar(oro("h_producto_aduana").filter((f) => f.aduana === "PAITA"), (f) => [cult(f), +f.anio], [(f) => +f.valor_fob]),
    region: oro("h_region_fruta").map((f) => ({ fuente: f.fuente_id, anio: +f.anio, puesto: +f.puesto, region: f.region,
      musd: n(f.valor_musd), kt: n(f.volumen_mil_t), precision: f.precision })),
  };

  const ranking = {
    filas: oro("h_ranking_cultivo").map((f) => ({ fuente: f.fuente_id, anio: +f.anio, cultivo: f.cultivo, puesto: +f.puesto,
      antes: n(f.puesto_anterior), empresa: f.empresa, v: n(f.valor_fob), va: n(f.valor_fob_anterior), kg: n(f.volumen_kg),
      part: n(f.part_cultivo), total: n(f.total_cultivo_fob) })),
    top: oro("h_top_fruta_fresca").map((f) => ({ fuente: f.fuente_id, anio: +f.anio, puesto: +f.puesto, empresa: f.empresa,
      musd: n(f.valor_musd), producto: f.producto_principal || null, part: n(f.part_producto_principal) })),
    fuentes: oro("d_fuente_secundaria"),
  };

  return {
    base: { cultivos, ultimo, cerrado, generado: new Date().toISOString().slice(0, 10) },
    cultivos: { m, p },
    mercados: { paises, f: mercados },
    empresas,
    piura,
    ranking,
  };
}

// Solo cuando se ejecuta como script (paridad.ts importa leerCsv/preparar sin escribir nada)
if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  mkdirSync(SALIDA, { recursive: true });
  const datos = preparar();
  for (const [nombre, contenido] of Object.entries(datos)) {
    writeFileSync(join(SALIDA, `${nombre}.json`), JSON.stringify(contenido));
  }
  copyFileSync(join(PUBLIC, "indicadores.json"), join(SALIDA, "indicadores.json"));
  copyFileSync(join(PUBLIC, "iconos.json"), join(SALIDA, "iconos.json"));
  const kb = Object.entries(datos).map(([k, v]) => `${k} ${(JSON.stringify(v).length / 1024).toFixed(0)} KB`);
  console.log(`✓ public/datos: ${kb.join(" · ")} · corte SUNAT ${datos.base.ultimo.mes}/${datos.base.ultimo.anio}`);

  // Íconos (mismos trazos de powerbi/iconos.py) como módulo TS: sin pedirlos por red.
  const ic = JSON.parse(readFileSync(join(PUBLIC, "iconos.json"), "utf8"));
  writeFileSync(join(AQUI, "..", "src", "lib", "glifos.ts"),
    "// GENERADO por scripts/preparar-datos.mjs desde data/public/iconos.json (powerbi/iconos.py). No editar.\n" +
    `export const GLIFOS: Record<string, string> = ${JSON.stringify(ic.glifos, null, 1)};\n` +
    `export const DE_CULTIVO: Record<string, string> = ${JSON.stringify(ic.de_cultivo)};\n`);
}
