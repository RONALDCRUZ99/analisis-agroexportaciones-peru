// Color por cultivo (identidad). Validado con el script del skill dataviz (CVD ΔE ≥ 8 en todos los pares, claro y
// oscuro). Solo los 4 principales tienen color propio: un 5.º tono ya no se distingue. Los demás cultivos elegidos se
// agrupan en una serie gris «Otros elegidos»; las tablas los muestran uno por uno.
import type { Cultivo } from "./tipos";

export const PRINCIPALES = ["Uva", "Arándano", "Palta", "Mango"] as const;
export const VAR_COLOR: Record<string, string> = { Uva: "--c-uva", Arándano: "--c-arandano", Palta: "--c-palta", Mango: "--c-mango" };

export type Serie = { clave: string; nombre: string; color: string; indices: Set<number> };

/** Series de un gráfico: un principal = una serie con su color; el resto, una serie gris. */
export function series(cultivos: Cultivo[], sel: ReadonlySet<number>): Serie[] {
  const salida: Serie[] = [];
  const otros = new Set<number>();
  cultivos.forEach((c, i) => {
    if (!sel.has(i)) return;
    if (VAR_COLOR[c.c]) salida.push({ clave: c.c, nombre: c.c, color: `var(${VAR_COLOR[c.c]})`, indices: new Set([i]) });
    else otros.add(i);
  });
  if (otros.size) {
    const unico = otros.size === 1 ? cultivos[[...otros][0]].c : `Otros elegidos (${otros.size})`;
    salida.push({ clave: "otros", nombre: unico, color: "var(--c-otros)", indices: otros });
  }
  return salida;
}

export const colorCultivo = (c: string) => (VAR_COLOR[c] ? `var(${VAR_COLOR[c]})` : "var(--c-otros)");
