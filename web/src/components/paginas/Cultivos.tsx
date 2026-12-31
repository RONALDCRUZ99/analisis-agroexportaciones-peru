"use client";
// Página «Cultivos» (P1): mismas tarjetas y gráficos que la página Cultivos del Power BI.
import { useMemo, useState } from "react";
import { Barras, Columnas, Lineas } from "@/components/Graficos";
import { FilaFiltros, FiltroAnio, FiltroCultivos, useFiltros } from "@/components/Filtros";
import { Cargando, Icono, Panel, Tarjeta, iconoCultivo } from "@/components/Piezas";
import { colorCultivo, series } from "@/lib/colores";
import { useDatos } from "@/lib/datos";
import { MESES, num, periodo, pct, varTexto } from "@/lib/formato";
import * as M from "@/lib/motor";
import type { Base, DatosCultivos } from "@/lib/tipos";

const f1 = (x: number) => num(x, 1);
const f2 = (x: number) => num(x, 2);

export default function Cultivos({ base }: { base: Base }) {
  const { datos, error } = useDatos<DatosCultivos>("cultivos");
  const { cultivos, sel } = useFiltros();
  const [anio, setAnio] = useState(base.ultimo.anio);
  const anios = useMemo(() => Array.from({ length: base.ultimo.anio - 2004 }, (_, i) => 2005 + i), [base.ultimo.anio]);
  const ss = useMemo(() => series(cultivos, sel), [cultivos, sel]);

  const filtros = (
    <FilaFiltros>
      <FiltroAnio anios={anios} valor={anio} cambiar={setAnio} />
      <FiltroCultivos />
    </FilaFiltros>
  );
  if (!datos) return <>{filtros}<Cargando error={error} /></>;

  const r = M.resumenCultivos(datos, sel, anio);
  const cerrado = r.precio != null;
  const porCultivo = cultivos.map((c, i) => ({ c, i })).filter(({ i }) => sel.has(i)).map(({ c, i }) => {
    const uno = new Set([i]);
    const x = M.resumenCultivos(datos, uno, anio);
    return { cultivo: c.c, ...x };
  }).filter((x) => x.musd != null).sort((a, b) => (b.musd ?? 0) - (a.musd ?? 0));

  const aniosSerie = anios.map(String);
  const lineas = ss.map((s) => {
    const m = new Map(M.serieAnual(datos, s.indices));
    return { nombre: s.nombre, color: s.color, valores: anios.map((a) => m.get(a) ?? null) };
  });
  const campana = ss.map((s) => ({ nombre: s.nombre, color: s.color, valores: M.campana(datos, s.indices, anio) }));
  // El precio sale del G9 (años cerrados): si el año elegido no lo tiene, se muestra el último año cerrado.
  const anioPrecio = cerrado ? anio : base.cerrado;
  const precios = cultivos.map((c, i) => ({ cultivo: c.c, i })).filter(({ i }) => sel.has(i))
    .map(({ cultivo, i }) => ({ cultivo, precio: M.pesoPrecio(datos, new Set([i]), anioPrecio).precio }))
    .filter((x) => x.precio != null).sort((a, b) => (b.precio ?? 0) - (a.precio ?? 0));
  const parcial = base.ultimo.mes < 12 ? `${base.ultimo.anio} llega hasta ${MESES[base.ultimo.mes - 1]}: el último tramo de la línea es un año parcial.` : "";

  return (
    <>
      {filtros}
      <div className="tarjetas c5">
        <Tarjeta titulo="Periodo" valor={periodo(anio, r.mes)} detalle={r.mes != null && r.mes < 12 ? "año en curso: se compara el mismo tramo" : "año completo"} icono="campana" tono="tierra" medida="Periodo" tipo="Formato" />
        <Tarjeta titulo="Exportación (millones US$)" valor={num(r.musd)} detalle={`${pct(r.participacion)} del agro`} icono="barco" medida="Exportación millones US$" tipo="KRI" />
        <Tarjeta titulo="Variación (mismo periodo)" valor={varTexto(r.variacion)} signo={r.variacion == null ? null : r.variacion >= 0 ? "sube" : "baja"}
          detalle={r.anteriorMusd != null ? `frente a ${num(r.anteriorMusd)} M en ${anio - 1}` : undefined} icono="tendencia" medida="Variación %" tipo="KRI" />
        <Tarjeta titulo="Volumen" valor={r.toneladas == null ? "al cierre del año" : `${num(r.toneladas / 1000, 0)} mil t`} detalle="peso neto · SUNAT G9" icono="balanza" tono="tierra" medida="Peso toneladas" tipo="RI" />
        <Tarjeta titulo="Precio promedio" valor={r.precio == null ? "al cierre del año" : `${num(r.precio, 2)} US$/kg`} detalle="Σ US$ ÷ Σ kg" icono="etiqueta" tono="oro" medida="Precio US$/kg" tipo="RI" />
      </div>

      <div className="rejilla-2">
        <Panel titulo="Evolución anual por cultivo (millones US$)" nota={`Todos los años; no lo cambia el filtro de año. ${parcial}`} medida="Exportación millones US$">
          {lineas.length ? <Lineas categorias={aniosSerie} series={lineas} fmt={f1} resaltar={String(anio)} /> : <p className="vacio">Elige al menos un cultivo.</p>}
        </Panel>
        <Panel titulo={`Campaña mes a mes · ${anio} (millones US$)`} nota="Cada cultivo tiene su ventana de cosecha." medida="Exportación mensual millones US$">
          {campana.length ? <Columnas categorias={MESES} series={campana} fmt={f1} /> : <p className="vacio">Elige al menos un cultivo.</p>}
        </Panel>
        <Panel titulo="Fichas del periodo elegido" medida="SVG Cultivo">
          <ul className="fichas">
            {porCultivo.map((x) => (
              <li key={x.cultivo} style={{ "--color": colorCultivo(x.cultivo) } as React.CSSProperties}>
                <span className="f-icono"><Icono nombre={iconoCultivo(x.cultivo)} tam={26} /></span>
                <span className="f-texto">
                  <b>{x.cultivo}</b>
                  <small>{x.precio == null ? "precio al cierre del año" : `${num(x.precio, 2)} US$/kg`} · {pct(x.participacion)} del agro</small>
                </span>
                <span className="f-cifra">
                  <b>{num(x.musd)} M</b>
                  <small className={x.variacion == null ? "" : x.variacion >= 0 ? "sube" : "baja"}>{x.variacion == null ? "" : varTexto(x.variacion)}</small>
                </span>
              </li>
            ))}
            {!porCultivo.length && <li className="vacio">Sin exportaciones de los cultivos elegidos en {anio}.</li>}
          </ul>
        </Panel>
        <Panel titulo="Precio por kilo (US$/kg) · años cerrados" nota={cerrado ? `Año ${anio}.` : `El peso de ${anio} se publica al cerrar el año (cuadro G9): se muestra ${base.cerrado}.`} medida="Precio US$/kg">
          {precios.length ? <Barras categorias={precios.map((x) => x.cultivo)} series={[{ nombre: "US$/kg", color: "var(--c-precio)", valores: precios.map((x) => x.precio) }]} fmt={f2} nombreCategoria="Cultivo" etiquetaAncho={170} />
            : <p className="vacio">Sin precio para los cultivos elegidos en {anioPrecio}.</p>}
        </Panel>
      </div>
    </>
  );
}
