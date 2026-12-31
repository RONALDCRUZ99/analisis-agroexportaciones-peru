// Motor de medidas: repite en TypeScript las medidas DAX de powerbi/generar_medidas.py, con la misma lógica de
// filtros. Cada función lleva el nombre de la medida que reproduce. Sin dependencias (lo usa también
// scripts/paridad.ts, que lo ejecuta con Node y compara contra un cálculo independiente sobre los CSV).
import type { DatosCultivos, DatosEmpresas, DatosMercados, DatosPiura, DatosRanking, FilaRanking } from "./tipos";

type Sel = ReadonlySet<number>;
const suma = (xs: Iterable<number>) => { let s = 0; for (const x of xs) s += x; return s; };
/** DIVIDE de DAX: vacío (null) si el denominador es 0 o vacío. */
export const dividir = (a: number | null, b: number | null) => (a == null || b == null || b === 0 ? null : a / b);
const millones = (x: number | null) => (x == null ? null : x / 1e6);

// ---------------------------------------------------------------- 1 Valor y 2 Peso y precio (página Cultivos)
/** «Último mes del año»: mayor mes con datos en el año, con ALL (sin filtro de cultivo). */
export function ultimoMes(d: DatosCultivos, anio: number): number | null {
  let m = 0;
  for (const r of d.m) if (r[1] === anio && r[2] > m) m = r[2];
  return m || null;
}

/** «Exportación US$» de los cultivos elegidos; opcionalmente hasta un mes (inclusive). */
export function exportacion(d: DatosCultivos, sel: Sel, anio: number, hastaMes = 12): number {
  return suma(d.m.filter((r) => sel.has(r[0]) && r[1] === anio && r[2] <= hastaMes).map((r) => r[3]));
}

/** «Exportación año anterior»: año − 1, solo hasta el último mes con datos del año elegido. */
export function exportacionAnterior(d: DatosCultivos, sel: Sel, anio: number): number | null {
  const mes = ultimoMes(d, anio);
  if (mes == null) return null;
  const v = exportacion(d, sel, anio - 1, mes);
  return v || null;
}

export function variacion(d: DatosCultivos, sel: Sel, anio: number): number | null {
  const ant = exportacionAnterior(d, sel, anio);
  return dividir(ant == null ? null : exportacion(d, sel, anio) - ant, ant);
}

/** «Participación %»: sobre todo el agro del año (ALL d_cultivo). */
export function participacion(d: DatosCultivos, sel: Sel, anio: number): number | null {
  const todo = suma(d.m.filter((r) => r[1] === anio).map((r) => r[3]));
  return dividir(exportacion(d, sel, anio), todo);
}

/** «Peso toneladas» y «Precio US$/kg» (G9, años cerrados): cociente de sumas, nunca promedio de precios. */
export function pesoPrecio(d: DatosCultivos, sel: Sel, anio: number): { toneladas: number | null; precio: number | null } {
  const filas = d.p.filter((r) => sel.has(r[0]) && r[1] === anio);
  const kg = suma(filas.map((r) => r[3]));
  return { toneladas: filas.length ? kg / 1000 : null, precio: dividir(suma(filas.map((r) => r[2])), kg) };
}

export type ResumenCultivos = {
  anio: number; mes: number | null; musd: number | null; anteriorMusd: number | null; variacion: number | null;
  participacion: number | null; toneladas: number | null; precio: number | null;
};
export function resumenCultivos(d: DatosCultivos, sel: Sel, anio: number): ResumenCultivos {
  const usd = exportacion(d, sel, anio);
  const pp = pesoPrecio(d, sel, anio);
  return {
    anio, mes: ultimoMes(d, anio), musd: usd ? usd / 1e6 : null, anteriorMusd: millones(exportacionAnterior(d, sel, anio)),
    variacion: variacion(d, sel, anio), participacion: participacion(d, sel, anio), ...pp,
  };
}

/** Serie anual (todos los años, sin filtro de año): millones por año. */
export function serieAnual(d: DatosCultivos, sel: Sel): [number, number][] {
  const acc = new Map<number, number>();
  for (const r of d.m) if (sel.has(r[0])) acc.set(r[1], (acc.get(r[1]) ?? 0) + r[3]);
  return [...acc].sort((a, b) => a[0] - b[0]).map(([a, v]) => [a, v / 1e6]);
}

/** Campaña: millones por mes del año elegido. */
export function campana(d: DatosCultivos, sel: Sel, anio: number): (number | null)[] {
  const meses: (number | null)[] = Array(12).fill(null);
  for (const r of d.m) if (sel.has(r[0]) && r[1] === anio) meses[r[2] - 1] = (meses[r[2] - 1] ?? 0) + r[3] / 1e6;
  return meses;
}

// ---------------------------------------------------------------- 5 Mercados
export function destinos(d: DatosMercados, sel: Sel, anio: number) {
  const porPais = new Map<number, number>();
  for (const r of d.f) if (sel.has(r[0]) && r[1] === anio) porPais.set(r[2], (porPais.get(r[2]) ?? 0) + r[3]);
  const total = suma(porPais.values());
  const filas = [...porPais].filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1])
    .map(([p, v]) => ({ pais: d.paises[p], musd: v / 1e6, part: dividir(v, total) }));
  return { musd: total ? total / 1e6 : null, paises: filas.length || null, filas, principal: filas[0] ?? null };
}

/** Matriz destino × cultivo: millones de cada cultivo en cada país del año. */
export function destinoPorCultivo(d: DatosMercados, cultivo: number, anio: number): Map<string, number> {
  const m = new Map<string, number>();
  for (const r of d.f) if (r[0] === cultivo && r[1] === anio) m.set(d.paises[r[2]], (m.get(d.paises[r[2]]) ?? 0) + r[3] / 1e6);
  return m;
}

export function destinosPorAnio(d: DatosMercados, sel: Sel): [number, number][] {
  const acc = new Map<number, number>();
  for (const r of d.f) if (sel.has(r[0])) acc.set(r[1], (acc.get(r[1]) ?? 0) + r[3]);
  return [...acc].sort((a, b) => a[0] - b[0]).map(([a, v]) => [a, v / 1e6]);
}

// ---------------------------------------------------------------- 4 Empresas
export function empresasDelAnio(d: DatosEmpresas, anio: number) {
  const acc = new Map<number, { v: number; rango: number | null }>();
  for (const [a, e, rango, v] of d.f) {
    if (a !== anio) continue;
    const prev = acc.get(e) ?? { v: 0, rango: null };
    acc.set(e, { v: prev.v + v, rango: rango == null ? prev.rango : Math.min(prev.rango ?? rango, rango) });
  }
  const total = suma([...acc.values()].map((x) => x.v));
  const filas = [...acc].map(([e, x]) => ({
    id: d.ids[e], empresa: d.nombres[e], puesto: d.ids[e] === "RESTO" ? null : x.rango, musd: x.v / 1e6, part: dividir(x.v, total),
  })).sort((a, b) => (a.puesto ?? 999) - (b.puesto ?? 999));
  const top = filas.filter((f) => f.id !== "RESTO");
  return {
    filas, top,
    lider: filas.find((f) => f.puesto === 1)?.empresa ?? null,
    top10: dividir(suma(top.map((f) => f.musd)), total / 1e6),
    totalMusd: total ? total / 1e6 : null,
  };
}

export function aniosEmpresas(d: DatosEmpresas): number[] {
  return [...new Set(d.f.map((r) => r[0]))].sort((a, b) => a - b);
}

// ---------------------------------------------------------------- 6 Piura (Paita)
export function paita(d: DatosPiura, sel: Sel, anio: number) {
  const anual = d.paita.find((r) => r[0] === anio && r[1] === 0)?.[2] ?? null;
  const peru = d.peru.find((r) => r[0] === anio)?.[1] ?? null;
  const agro = suma(d.agro.filter((r) => sel.has(r[0]) && r[1] === anio).map((r) => r[2]));
  return {
    totalMusd: millones(anual), peso: dividir(anual, peru), agroMusd: agro ? agro / 1e6 : null,
    trimestres: [1, 2, 3, 4].map((t) => millones(d.paita.find((r) => r[0] === anio && r[1] === t)?.[2] ?? null)),
  };
}

/** «Piura región fruta fresca»: texto tal cual lo publica CIEN-ADEX, o el aviso si no hay dato ese año. */
export function regionPiura(d: DatosPiura, anio: number) {
  const r = d.region.find((x) => x.anio === anio && x.region === "Piura");
  return r ? { musd: r.musd, puesto: r.puesto, kt: r.kt, fuente: r.fuente } : null;
}

export function pesoPaitaPorAnio(d: DatosPiura): [number, number][] {
  return d.paita.filter((r) => r[1] === 0).map((r) => [r[0], dividir(r[2], d.peru.find((p) => p[0] === r[0])?.[1] ?? null)] as [number, number | null])
    .filter((x): x is [number, number] => x[1] != null).sort((a, b) => a[0] - b[0]);
}

export function paitaAgroPorAnio(d: DatosPiura, sel: Sel): [number, number][] {
  const acc = new Map<number, number>();
  for (const r of d.agro) if (sel.has(r[0])) acc.set(r[1], (acc.get(r[1]) ?? 0) + r[2]);
  return [...acc].sort((a, b) => a[0] - b[0]).map(([a, v]) => [a, v / 1e6]);
}

// ---------------------------------------------------------------- 7 Ranking por cultivo (D-010)
const sumaN = (xs: (number | null)[]) => (xs.some((x) => x != null) ? suma(xs.filter((x): x is number => x != null)) : null);

export function cambioPuesto(f: Pick<FilaRanking, "puesto" | "antes">): string {
  if (f.antes == null) return "nuevo";
  if (f.antes > f.puesto) return `▲ ${f.antes - f.puesto}`;
  if (f.antes < f.puesto) return `▼ ${f.puesto - f.antes}`;
  return "=";
}

export function ranking(d: DatosRanking, cultivo: string) {
  const filas = d.filas.filter((f) => f.cultivo === cultivo).sort((a, b) => a.puesto - b.puesto);
  const v = sumaN(filas.map((f) => f.v));
  const va = sumaN(filas.map((f) => f.va));
  const lider = filas.find((f) => f.puesto === 1);
  const anio = filas.length ? Math.max(...filas.map((f) => f.anio)) : null;
  return {
    anio,
    lider: lider ? { empresa: lider.empresa, part: lider.part } : null,
    top10: sumaN(filas.map((f) => f.part)),
    totalMusd: millones(filas.length ? Math.max(...filas.map((f) => f.total ?? 0)) : null),
    variacion: dividir(v == null || va == null ? null : v - va, va),
    filas: filas.map((f) => ({
      ...f, musd: millones(f.v), anteriorMusd: millones(f.va), variacion: dividir(f.v == null || f.va == null ? null : f.v - f.va, f.va),
      toneladas: f.kg == null ? null : f.kg / 1000, precio: dividir(f.v, f.kg), cambio: cambioPuesto(f),
    })),
  };
}

export function cultivosRanking(d: DatosRanking): string[] {
  return [...new Set(d.filas.map((f) => f.cultivo))];
}
