"use client";
// Filtros, en una fila sobre los gráficos. El de cultivos se comparte entre páginas (como el filtro sincronizado del
// Power BI) y arranca con los 4 principales (D-008); el de año es propio de cada página.
import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { PRINCIPALES } from "@/lib/colores";
import type { Cultivo } from "@/lib/tipos";

type Ctx = { cultivos: Cultivo[]; sel: ReadonlySet<number>; fijar: (s: Set<number>) => void };
const Contexto = createContext<Ctx | null>(null);
const CLAVE = "agro:cultivos";

export function ProveedorFiltros({ cultivos, children }: { cultivos: Cultivo[]; children: ReactNode }) {
  const porDefecto = useMemo(() => new Set(cultivos.flatMap((c, i) => ((PRINCIPALES as readonly string[]).includes(c.c) ? [i] : []))), [cultivos]);
  const [sel, setSel] = useState<Set<number>>(porDefecto);
  useEffect(() => {
    try {
      const guardado = JSON.parse(sessionStorage.getItem(CLAVE) ?? "null") as string[] | null;
      if (guardado?.length) {
        const s = new Set(guardado.map((n) => cultivos.findIndex((c) => c.c === n)).filter((i) => i >= 0));
        // eslint-disable-next-line react-hooks/set-state-in-effect -- restaura la elección de la visita tras hidratar
        if (s.size) setSel(s);
      }
    } catch { /* sin almacenamiento: vale el filtro por defecto */ }
  }, [cultivos]);
  const fijar = (s: Set<number>) => {
    setSel(s);
    try { sessionStorage.setItem(CLAVE, JSON.stringify([...s].map((i) => cultivos[i].c))); } catch { /* idem */ }
  };
  return <Contexto.Provider value={{ cultivos, sel, fijar }}>{children}</Contexto.Provider>;
}

export function useFiltros() {
  const c = useContext(Contexto);
  if (!c) throw new Error("useFiltros fuera de ProveedorFiltros");
  return c;
}

export function FiltroAnio({ anios, valor, cambiar }: { anios: number[]; valor: number; cambiar: (a: number) => void }) {
  return (
    <label className="filtro">
      <span>Año</span>
      <select value={valor} onChange={(e) => cambiar(Number(e.target.value))}>
        {[...anios].reverse().map((a) => <option key={a} value={a}>{a}</option>)}
      </select>
    </label>
  );
}

export function FiltroCultivos() {
  const { cultivos, sel, fijar } = useFiltros();
  const nombres = cultivos.filter((_, i) => sel.has(i)).map((c) => c.c);
  const resumen = nombres.length === 0 ? "Ninguno" : nombres.length <= 4 ? nombres.join(", ") : `${nombres.length} cultivos`;
  const grupos = ["Principal", "Secundario", "Otros agro"];
  const alternar = (i: number) => {
    const s = new Set(sel);
    if (s.has(i)) s.delete(i); else s.add(i);
    fijar(s);
  };
  const principales = () => fijar(new Set(cultivos.flatMap((c, i) => (c.g === "Principal" ? [i] : []))));
  return (
    <details className="filtro desplegable">
      <summary><span>Cultivos</span><b>{resumen}</b></summary>
      <div className="d-panel">
        <div className="d-acciones">
          <button type="button" className="pill chica" onClick={principales}>4 principales</button>
          <button type="button" className="pill chica" onClick={() => fijar(new Set(cultivos.map((_, i) => i)))}>Todos</button>
          <button type="button" className="pill chica" onClick={() => fijar(new Set())}>Ninguno</button>
        </div>
        {grupos.map((g) => (
          <fieldset key={g}>
            <legend>{g === "Principal" ? "Principales" : g === "Secundario" ? "Secundarios" : "Otros agro"}</legend>
            {cultivos.map((c, i) => c.g === g && (
              <label key={c.c} className="d-opcion">
                <input type="checkbox" checked={sel.has(i)} onChange={() => alternar(i)} /> {c.c}
              </label>
            ))}
          </fieldset>
        ))}
        <p className="d-nota">Uva, arándano, palta y mango tienen color propio; los demás cultivos elegidos se suman en una serie gris.</p>
      </div>
    </details>
  );
}

export function FilaFiltros({ children }: { children: ReactNode }) {
  return <div className="fila-filtros" role="group" aria-label="Filtros">{children}</div>;
}
