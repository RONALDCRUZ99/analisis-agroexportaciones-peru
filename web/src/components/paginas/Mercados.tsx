"use client";
// Página «Mercados» (P2): destinos de los cultivos elegidos (SUNAT, principales subpartidas por país).
import { useMemo, useState } from "react";
import { Barras, Columnas } from "@/components/Graficos";
import { FilaFiltros, FiltroAnio, FiltroCultivos, useFiltros } from "@/components/Filtros";
import { Cargando, Panel, Tarjeta } from "@/components/Piezas";
import { series } from "@/lib/colores";
import { useDatos } from "@/lib/datos";
import { num, pais, pct } from "@/lib/formato";
import * as M from "@/lib/motor";
import type { Base, DatosMercados } from "@/lib/tipos";

const f1 = (x: number) => num(x, 1);
const TOP = 15;

export default function Mercados({ base }: { base: Base }) {
  const { datos, error } = useDatos<DatosMercados>("mercados");
  const { cultivos, sel } = useFiltros();
  const anios = useMemo(() => (datos ? [...new Set(datos.f.map((r) => r[1]))].sort((a, b) => a - b) : []), [datos]);
  const [anio, setAnio] = useState(base.cerrado);
  const ss = useMemo(() => series(cultivos, sel), [cultivos, sel]);

  const filtros = (
    <FilaFiltros>
      <FiltroAnio anios={anios.length ? anios : [base.cerrado]} valor={anio} cambiar={setAnio} />
      <FiltroCultivos />
    </FilaFiltros>
  );
  if (!datos) return <>{filtros}<Cargando error={error} /></>;

  const d = M.destinos(datos, sel, anio);
  const top = d.filas.slice(0, TOP);
  const elegidos = cultivos.map((c, i) => ({ c: c.c, i })).filter(({ i }) => sel.has(i));
  const matriz = elegidos.map(({ c, i }) => ({ c, m: M.destinoPorCultivo(datos, i, anio) }));
  const evol = ss.map((s) => {
    const m = new Map(M.destinosPorAnio(datos, s.indices));
    return { nombre: s.nombre, color: s.color, valores: anios.map((a) => m.get(a) ?? null) };
  });

  return (
    <>
      {filtros}
      <div className="tarjetas c3">
        <Tarjeta titulo="Exportado a los destinos (millones US$)" valor={num(d.musd)} detalle={`año ${anio}`} icono="barco" medida="Exportación a destino millones US$" tipo="RI" />
        <Tarjeta titulo="Países de destino" valor={num(d.paises, 0)} detalle="con ventas mayores que cero" icono="globo" tono="mar" medida="Países de destino" tipo="RI" />
        <Tarjeta titulo="Principal destino" valor={d.principal ? pais(d.principal.pais) : "—"} detalle={d.principal ? `${pct(d.principal.part, 0)} de lo exportado a los destinos` : undefined} icono="destino" tono="oro" medida="Principal destino" tipo="Formato" />
      </div>
      <div className="rejilla-2">
        <Panel titulo={`Destinos · ${anio} (millones US$)`} nota={`Los ${Math.min(TOP, d.filas.length)} primeros de ${d.filas.length}; la tabla trae todos.`} medida="Exportación a destino millones US$">
          {top.length ? <Barras categorias={top.map((x) => pais(x.pais))} series={[{ nombre: "Millones US$", color: "var(--c-mar)", valores: top.map((x) => x.musd) }]} fmt={f1} nombreCategoria="País" />
            : <p className="vacio">Sin datos para la selección.</p>}
        </Panel>
        <Panel titulo={`Destino × cultivo · ${anio} (millones US$)`} medida="Participación destino %">
          <div className="tabla-desliza alta">
            <table>
              <thead>
                <tr><th scope="col">País</th>{matriz.map((x) => <th key={x.c} scope="col" className="n">{x.c}</th>)}<th scope="col" className="n">Total</th><th scope="col" className="n">%</th></tr>
              </thead>
              <tbody>
                {d.filas.map((f) => (
                  <tr key={f.pais}>
                    <th scope="row">{pais(f.pais)}</th>
                    {matriz.map((x) => <td key={x.c} className="n">{x.m.has(f.pais) ? num(x.m.get(f.pais)!) : "—"}</td>)}
                    <td className="n"><b>{num(f.musd)}</b></td>
                    <td className="n">{pct(f.part)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
        <Panel titulo="Exportado a los destinos por año (millones US$)" nota="Todos los años; no lo cambia el filtro de año." className="ancho" medida="Exportación a destino millones US$">
          {evol.length ? <Columnas categorias={anios.map(String)} series={evol} fmt={f1} nombreCategoria="Año" /> : <p className="vacio">Elige al menos un cultivo.</p>}
        </Panel>
      </div>
    </>
  );
}
