// Prueba de paridad: el tablero web debe dar las MISMAS cifras que Power BI.
// 1) Cálculo independiente: recalcula cada medida directamente sobre los CSV de la capa oro (fila por subpartida,
//    con su cultivo desde d_producto) y lo compara con el motor (src/lib/motor.ts) sobre los JSON agregados.
//    Así se prueban a la vez la agregación de preparar-datos.mjs y la lógica del motor.
// 2) Cifras de control fijas (años cerrados y fuentes secundarias), las mismas revisadas en Power BI.
// Corre antes de cada compilación (npm run build): si falla, no se publica.
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { leerCsv, preparar } from "./preparar-datos.mjs";
import * as M from "../src/lib/motor.ts";
import type { Base, DatosCultivos, DatosEmpresas, DatosMercados, DatosPiura, DatosRanking } from "../src/lib/tipos.ts";

const ORO = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "data", "public", "oro");
const csv = (t: string) => leerCsv(join(ORO, `${t}.csv`)) as Record<string, string>[];
// preparar-datos.mjs es JS: se le da el contrato de tipos que cumple (src/lib/tipos.ts)
const datos = preparar() as unknown as { base: Base; cultivos: DatosCultivos; mercados: DatosMercados; empresas: DatosEmpresas; piura: DatosPiura; ranking: DatosRanking };
const { base } = datos;

let fallos = 0, pruebas = 0;
function igual(nombre: string, web: number | null, esperado: number | null, tol = 1e-6) {
  pruebas++;
  const ok = web == null || esperado == null ? web == esperado : Math.abs(web - esperado) <= tol * Math.max(1, Math.abs(esperado));
  if (!ok) { fallos++; console.error(`✗ ${nombre}: web ${web} · esperado ${esperado}`); }
}
function texto(nombre: string, web: string | null, esperado: string) {
  pruebas++;
  if (web !== esperado) { fallos++; console.error(`✗ ${nombre}: web «${web}» · esperado «${esperado}»`); }
}

// ---------- 1) cálculo independiente sobre los CSV
const cultivoDe = new Map(csv("d_producto").map((p) => [p.codigo, p.cultivo]));
const indice = new Map(base.cultivos.map((c: { c: string }, i: number) => [c.c, i]));
const mensual = csv("h_producto_mensual").map((r) => ({ c: cultivoDe.get(r.codigo), a: +r.anio, m: +r.mes, v: +r.valor_fob }));
const peso = csv("h_producto_peso").map((r) => ({ c: cultivoDe.get(r.codigo), a: +r.anio, v: +r.valor_fob, kg: +r.peso_kg }));
const pais = csv("h_producto_pais").map((r) => ({ c: cultivoDe.get(r.codigo), a: +r.anio, p: r.pais, v: +r.valor_fob }));
const sum = (xs: number[]) => xs.reduce((s, x) => s + x, 0);

const SELECCIONES: Record<string, string[]> = {
  "4 principales": ["Uva", "Arándano", "Palta", "Mango"],
  "solo uva": ["Uva"],
  "cacao y café": ["Cacao", "Café"],
  "todos": base.cultivos.map((c: { c: string }) => c.c),
};
const ANIOS = [base.ultimo.anio, base.cerrado, 2015];

for (const [nombreSel, lista] of Object.entries(SELECCIONES)) {
  const nombres = new Set(lista);
  const sel = new Set(lista.map((c) => indice.get(c) as number));
  for (const anio of ANIOS) {
    const et = `${nombreSel} ${anio}`;
    const mes = Math.max(...mensual.filter((r) => r.a === anio).map((r) => r.m));
    const usd = sum(mensual.filter((r) => nombres.has(r.c!) && r.a === anio).map((r) => r.v));
    const ant = sum(mensual.filter((r) => nombres.has(r.c!) && r.a === anio - 1 && r.m <= mes).map((r) => r.v));
    const todo = sum(mensual.filter((r) => r.a === anio).map((r) => r.v));
    const pf = peso.filter((r) => nombres.has(r.c!) && r.a === anio);
    const res = M.resumenCultivos(datos.cultivos, sel, anio);
    igual(`Exportación millones · ${et}`, res.musd, usd / 1e6);
    igual(`Variación % · ${et}`, res.variacion, ant ? (usd - ant) / ant : null);
    igual(`Participación % · ${et}`, res.participacion, usd / todo);
    igual(`Precio US$/kg · ${et}`, res.precio, pf.length ? sum(pf.map((r) => r.v)) / sum(pf.map((r) => r.kg)) : null);
    igual(`Peso toneladas · ${et}`, res.toneladas, pf.length ? sum(pf.map((r) => r.kg)) / 1000 : null);

    const pa = pais.filter((r) => nombres.has(r.c!) && r.a === anio);
    const porPais = new Map<string, number>();
    for (const r of pa) porPais.set(r.p, (porPais.get(r.p) ?? 0) + r.v);
    const dest = M.destinos(datos.mercados, sel, anio);
    igual(`Exportación a destino · ${et}`, dest.musd, pa.length ? sum(pa.map((r) => r.v)) / 1e6 : null);
    igual(`Países de destino · ${et}`, dest.paises, new Set(pa.filter((r) => r.v > 0).map((r) => r.p)).size || null);
    const top = [...porPais].sort((a, b) => b[1] - a[1])[0];
    texto(`Principal destino · ${et}`, dest.principal?.pais ?? null, top?.[0] ?? null as unknown as string);
  }
}

// ---------- 2) cifras de control (revisadas en Power BI)
const P4 = new Set(["Uva", "Arándano", "Palta", "Mango"].map((c) => indice.get(c) as number));
const r25 = M.resumenCultivos(datos.cultivos, P4, 2025);
igual("Control · 4 principales 2025 (M US$)", Number(r25.musd!.toFixed(1)), 6283.0);
igual("Control · 4 principales 2025 vs 2024", Number(r25.variacion!.toFixed(3)), Number(((6283.0 - 5577.6) / 5577.6).toFixed(3)));
igual("Control · precio 4 principales 2025", Number(r25.precio!.toFixed(2)), 2.83);
igual("Control · participación 4 principales 2025", Number(r25.participacion!.toFixed(4)), 0.4217);
if (base.ultimo.anio === 2026 && base.ultimo.mes === 9) {
  const r26 = M.resumenCultivos(datos.cultivos, P4, 2026);
  igual("Control · 4 principales ene–set 2026", Number(r26.musd!.toFixed(1)), 4247.0);
  igual("Control · variación ene–set 2026", Number(r26.variacion!.toFixed(3)), 0.154);
}
const e25 = M.empresasDelAnio(datos.empresas, 2025);
texto("Control · líder agro 2025", e25.lider, "MACHU PICCHU FOODS S.A.C.");
igual("Control · top 10 % del agro 2025", Number(e25.top10!.toFixed(4)), 0.2259);
igual("Control · total agro empresas 2025", Number(e25.totalMusd!.toFixed(1)), 12607.3);
const d25 = M.destinos(datos.mercados, P4, 2025);
texto("Control · principal destino 2025", d25.principal!.pais, "ESTADOS UNIDOS");
igual("Control · países de destino 2025", d25.paises, 68);
const pt = M.paita(datos.piura, P4, 2025);
igual("Control · Paita 2025 (M US$)", Number(pt.totalMusd!.toFixed(1)), 5282.5);
igual("Control · peso de Paita 2025", Number(pt.peso!.toFixed(4)), 0.0292);
igual("Control · 4 principales por Paita 2025", Number(pt.agroMusd!.toFixed(1)), 1097.9);
const reg = M.regionPiura(datos.piura, 2025);
igual("Control · Piura región 2025 (M US$)", reg?.musd ?? null, 1200);
igual("Control · Piura región 2025 (puesto)", reg?.puesto ?? null, 3);

const CONTROL_RANKING: Record<string, [string, number, number, number, number]> = {
  // cultivo: líder, parte del líder (0 decimales), peso del top 10, total (M US$), variación del top 10
  "Arándano": ["CAMPOSOL", 0.14, 0.646, 1744.0, 0.203],
  "Uva": ["SOCIEDAD AGRICOLA RAPEL", 0.09, 0.551, 1793.3, 0.321],
  "Palta": ["AVOCADO PACKING COMPANY", 0.11, 0.481, 1093.2, -0.0],
  "Mango": ["CAMPOSOL", 0.07, 0.407, 408.4, -0.08],
};
for (const [cultivo, [lider, parte, top10, total, varia]] of Object.entries(CONTROL_RANKING)) {
  const r = M.ranking(datos.ranking, cultivo);
  texto(`Ranking ${cultivo} · líder`, r.lider?.empresa.split(" ").slice(0, lider.split(" ").length).join(" ") ?? null, lider);
  igual(`Ranking ${cultivo} · parte del líder`, Number(r.lider!.part!.toFixed(2)), parte);
  igual(`Ranking ${cultivo} · peso del top 10`, Number(r.top10!.toFixed(3)), top10);
  igual(`Ranking ${cultivo} · total`, Number(r.totalMusd!.toFixed(1)), total);
  igual(`Ranking ${cultivo} · variación`, Number(r.variacion!.toFixed(3)), varia);
}

if (fallos) {
  console.error(`✗ paridad: ${fallos} de ${pruebas} comprobaciones fallaron`);
  process.exit(1);
}
console.log(`✓ paridad con Power BI: ${pruebas} comprobaciones`);
