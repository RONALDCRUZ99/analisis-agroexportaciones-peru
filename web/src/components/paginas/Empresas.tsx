"use client";
// Página «Empresas» (P3): ranking agropecuario no tradicional del anuario SUNAT (10 primeras + resto).
import { useMemo, useState } from "react";
import { Barras, Columnas, Lineas } from "@/components/Graficos";
import { FilaFiltros, FiltroAnio } from "@/components/Filtros";
import { Cargando, Panel, Tarjeta } from "@/components/Piezas";
import { useDatos } from "@/lib/datos";
import { num, pct } from "@/lib/formato";
import * as M from "@/lib/motor";
import type { Base, DatosEmpresas } from "@/lib/tipos";

const f1 = (x: number) => num(x, 1);

export default function Empresas({ base }: { base: Base }) {
  const { datos, error } = useDatos<DatosEmpresas>("empresas");
  const anios = useMemo(() => (datos ? M.aniosEmpresas(datos) : [base.cerrado]), [datos, base.cerrado]);
  const [anio, setAnio] = useState(base.cerrado);
  const filtros = <FilaFiltros><FiltroAnio anios={anios} valor={anio} cambiar={setAnio} /></FilaFiltros>;
  if (!datos) return <>{filtros}<Cargando error={error} /></>;

  const e = M.empresasDelAnio(datos, anio);
  const porAnio = anios.map((a) => M.empresasDelAnio(datos, a));
  return (
    <>
      {filtros}
      <div className="tarjetas c3">
        <Tarjeta titulo="Líder del año" valor={e.lider ?? "—"} detalle={e.top[0] ? `${num(e.top[0].musd)} M US$ · ${pct(e.top[0].part)} del agro` : undefined} icono="medalla" tono="oro" medida="Líder del año" tipo="Formato" />
        <Tarjeta titulo="Peso de las 10 mayores" valor={pct(e.top10)} detalle="concentración del sector" icono="objetivo" medida="Top 10 % del agro" tipo="KRI" />
        <Tarjeta titulo="Agro no tradicional (millones US$)" valor={num(e.totalMusd)} detalle={`año ${anio} · incluye el resto de empresas`} icono="monedas" medida="Total agro empresas millones US$" tipo="KRI" />
      </div>
      <div className="rejilla-2">
        <Panel titulo={`Las 10 mayores · ${anio} (millones US$)`} medida="Top 10 millones US$">
          <Barras categorias={e.top.map((x) => x.empresa)} series={[{ nombre: "Millones US$", color: "var(--acento)", valores: e.top.map((x) => x.musd) }]} fmt={f1} nombreCategoria="Empresa" etiquetaAncho={260} />
        </Panel>
        <Panel titulo="Peso de las 10 mayores en el agro (concentración)" nota="Todos los años." medida="Top 10 % del agro">
          <Lineas categorias={anios.map(String)} series={[{ nombre: "Top 10 %", color: "var(--acento)", valores: porAnio.map((x) => (x.top10 == null ? null : x.top10 * 100)) }]}
            fmt={(x) => `${num(x, 1)} %`} fmtEje={(x) => `${num(x, 0)} %`} resaltar={String(anio)} />
        </Panel>
        <Panel titulo={`Detalle del ranking · ${anio}`} medida="Participación empresa %">
          <div className="tabla-desliza">
            <table>
              <thead><tr><th scope="col" className="n">Puesto</th><th scope="col">Empresa</th><th scope="col" className="n">Millones US$</th><th scope="col" className="n">% del agro</th></tr></thead>
              <tbody>
                {e.filas.map((f) => (
                  <tr key={f.id} className={f.id === "RESTO" ? "resto" : undefined}>
                    <td className="n">{f.puesto ?? "—"}</td><th scope="row">{f.empresa}</th><td className="n">{num(f.musd)}</td><td className="n">{pct(f.part)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
        <Panel titulo="Agro no tradicional por año (millones US$)" medida="Total agro empresas millones US$">
          <Columnas categorias={anios.map(String)} series={[{ nombre: "Millones US$", color: "var(--acento-2)", valores: porAnio.map((x) => x.totalMusd) }]} fmt={f1} nombreCategoria="Año" />
        </Panel>
      </div>
    </>
  );
}
