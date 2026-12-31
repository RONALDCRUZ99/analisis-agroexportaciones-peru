"use client";
// Página «Piura (Paita)» (P5): lo que sale por la aduana de Paita y la fruta fresca de la región (CIEN-ADEX).
import { useMemo, useState } from "react";
import { Barras, Columnas, Lineas } from "@/components/Graficos";
import { FilaFiltros, FiltroAnio, FiltroCultivos, useFiltros } from "@/components/Filtros";
import { Cargando, Panel, Tarjeta } from "@/components/Piezas";
import { series } from "@/lib/colores";
import { useDatos } from "@/lib/datos";
import { num, pct } from "@/lib/formato";
import * as M from "@/lib/motor";
import type { Base, DatosPiura } from "@/lib/tipos";

const f1 = (x: number) => num(x, 1);

export default function Piura({ base }: { base: Base }) {
  const { datos, error } = useDatos<DatosPiura>("piura");
  const { cultivos, sel } = useFiltros();
  const anios = useMemo(() => (datos ? [...new Set(datos.paita.map((r) => r[0]))].sort((a, b) => a - b) : [base.cerrado]), [datos, base.cerrado]);
  const [anio, setAnio] = useState(base.cerrado);
  const ss = useMemo(() => series(cultivos, sel), [cultivos, sel]);
  const filtros = (
    <FilaFiltros>
      <FiltroAnio anios={anios} valor={anio} cambiar={setAnio} />
      <FiltroCultivos />
    </FilaFiltros>
  );
  if (!datos) return <>{filtros}<Cargando error={error} /></>;

  const p = M.paita(datos, sel, anio);
  const reg = M.regionPiura(datos, anio);
  const lineas = ss.map((s) => {
    const m = new Map(M.paitaAgroPorAnio(datos, s.indices));
    return { nombre: s.nombre, color: s.color, valores: anios.map((a) => m.get(a) ?? null) };
  });
  const porCultivo = cultivos.map((c, i) => ({ c: c.c, v: M.paita(datos, new Set([i]), anio).agroMusd }))
    .filter((x) => sel.has(cultivos.findIndex((c) => c.c === x.c)) && x.v != null).sort((a, b) => (b.v ?? 0) - (a.v ?? 0));
  const peso = new Map(M.pesoPaitaPorAnio(datos));

  return (
    <>
      {filtros}
      <div className="tarjetas c4">
        <Tarjeta titulo="Exportado por Paita (millones US$, todo)" valor={num(p.totalMusd)} detalle="todos los sectores, incluida la pesca" icono="barco" medida="Paita total millones US$" tipo="KRI" />
        <Tarjeta titulo="Peso de Paita en el Perú" valor={pct(p.peso)} detalle="de todas las aduanas" icono="puerto" tono="mar" medida="Peso de Paita en el Perú %" tipo="KRI" />
        <Tarjeta titulo="Cultivos elegidos por Paita (millones US$)" valor={num(p.agroMusd)} detalle="principales productos de la aduana" icono="uva" tono="uva" medida="Paita agro millones US$" tipo="RI" />
        <Tarjeta titulo="Fruta fresca de la región Piura" valor={reg?.musd != null ? `${num(reg.musd, 0)} M US$ · ${reg.puesto}.ª región` : "sin dato público ese año"}
          detalle={reg ? `CIEN-ADEX${reg.kt ? ` · ${num(reg.kt, 1)} mil t` : ""}` : "CIEN-ADEX publica 2024 y 2025"} icono="hoja" tono="tierra" medida="Piura región fruta fresca" tipo="KRI" />
      </div>
      <div className="rejilla-2">
        <Panel titulo="Cultivos exportados por Paita (millones US$)" nota="Todos los años." medida="Paita agro millones US$">
          {lineas.length ? <Lineas categorias={anios.map(String)} series={lineas} fmt={f1} resaltar={String(anio)} /> : <p className="vacio">Elige al menos un cultivo.</p>}
        </Panel>
        <Panel titulo={`Paita por trimestre · ${anio} (millones US$, todo)`} medida="Paita trimestral millones US$">
          <Columnas categorias={["T1", "T2", "T3", "T4"]} series={[{ nombre: "Millones US$", color: "var(--c-mango)", valores: p.trimestres }]} fmt={f1} nombreCategoria="Trimestre" etiquetas />
        </Panel>
        <Panel titulo={`Cultivos por Paita · ${anio} (millones US$)`} medida="Paita agro millones US$">
          {porCultivo.length ? <Barras categorias={porCultivo.map((x) => x.c)} series={[{ nombre: "Millones US$", color: "var(--acento)", valores: porCultivo.map((x) => x.v) }]} fmt={f1} nombreCategoria="Cultivo" etiquetaAncho={170} />
            : <p className="vacio">Ningún cultivo elegido sale por Paita entre los principales productos de {anio}.</p>}
        </Panel>
        <Panel titulo="Peso de Paita en las exportaciones del Perú" medida="Peso de Paita en el Perú %">
          <Lineas categorias={anios.map(String)} series={[{ nombre: "Peso de Paita", color: "var(--c-mar)", valores: anios.map((a) => (peso.has(a) ? peso.get(a)! * 100 : null)) }]}
            fmt={(x) => `${num(x, 2)} %`} fmtEje={(x) => `${num(x, 1)} %`} resaltar={String(anio)} />
        </Panel>
      </div>
    </>
  );
}
