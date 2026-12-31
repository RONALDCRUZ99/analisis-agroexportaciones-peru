"use client";
// Página «Ranking por cultivo» (P4): fuente secundaria (D-010). Un cultivo a la vez: sumar puestos de varios
// cultivos no significa nada. No usa el filtro de cultivos compartido (sus totales no son los de SUNAT).
import { useMemo, useState } from "react";
import { Barras } from "@/components/Graficos";
import { FilaFiltros } from "@/components/Filtros";
import { Cargando, Panel, Tarjeta } from "@/components/Piezas";
import { useDatos } from "@/lib/datos";
import { num, pct, varTexto } from "@/lib/formato";
import * as M from "@/lib/motor";
import type { DatosRanking } from "@/lib/tipos";

const f1 = (x: number) => num(x, 1);

export default function Ranking() {
  const { datos, error } = useDatos<DatosRanking>("ranking");
  const [cultivo, setCultivo] = useState("Arándano");
  const opciones = useMemo(() => (datos ? M.cultivosRanking(datos) : []), [datos]);
  const filtros = (
    <FilaFiltros>
      <div className="filtro segmentos" role="radiogroup" aria-label="Cultivo">
        <span>Cultivo</span>
        {(opciones.length ? opciones : ["Arándano"]).map((c) => (
          <button key={c} type="button" role="radio" aria-checked={c === cultivo} className="pill chica" onClick={() => setCultivo(c)}>{c}</button>
        ))}
      </div>
    </FilaFiltros>
  );
  if (!datos) return <>{filtros}<Cargando error={error} /></>;

  const r = M.ranking(datos, cultivo);
  const fuente = datos.fuentes.find((f) => f.fuente_id === r.filas[0]?.fuente);
  const aniosTop = [...new Set(datos.top.map((t) => t.anio))].sort();
  const empresasTop = [...new Set(datos.top.map((t) => t.empresa))]
    .sort((a, b) => Math.max(...datos.top.filter((t) => t.empresa === b).map((t) => t.musd ?? 0)) - Math.max(...datos.top.filter((t) => t.empresa === a).map((t) => t.musd ?? 0)));
  const TONOS = ["var(--acento-claro)", "var(--acento-2)"];

  return (
    <>
      {filtros}
      <div className="tarjetas c4">
        <Tarjeta titulo="Líder del cultivo y su parte" valor={r.lider ? `${r.lider.empresa} · ${pct(r.lider.part, 0)}` : "—"} detalle={r.anio ? `${r.anio} vs ${r.anio - 1}` : undefined} icono="medalla" tono="oro" medida="Líder del cultivo" tipo="Formato" />
        <Tarjeta titulo="Peso del top 10 en el cultivo" valor={pct(r.top10)} detalle="sobre el total de la misma fuente" icono="objetivo" medida="Ranking % del cultivo" tipo="RI" />
        <Tarjeta titulo="Total del cultivo (millones US$)" valor={num(r.totalMusd)} detalle="según Redagrícola / Fresh Fruit Perú" icono="monedas" medida="Total del cultivo millones US$" tipo="KRI" />
        <Tarjeta titulo="Variación del top 10" valor={varTexto(r.variacion)} signo={r.variacion == null ? null : r.variacion >= 0 ? "sube" : "baja"} detalle="Σ valor ÷ Σ valor del año anterior − 1" icono="tendencia" tono="mar" medida="Ranking variación %" tipo="RI" />
      </div>
      <div className="rejilla-2">
        <Panel titulo={`Top 10 · ${cultivo} ${r.anio ?? ""} (millones US$)`} medida="Ranking millones US$">
          <Barras categorias={r.filas.map((f) => f.empresa)} series={[{ nombre: "Millones US$", color: "var(--acento)", valores: r.filas.map((f) => f.musd) }]} fmt={f1} nombreCategoria="Empresa" etiquetaAncho={250} />
        </Panel>
        <Panel titulo="Detalle del top 10" nota={fuente ? <>Fuente: <a href={fuente.url} rel="noopener">{fuente.titulo}</a>, {fuente.editor}, {fuente.fecha_publicacion}, p. {fuente.paginas}.</> : undefined} medida="Cambio de puesto">
          <div className="tabla-desliza">
            <table>
              <thead><tr><th scope="col" className="n">Puesto</th><th scope="col">vs año anterior</th><th scope="col">Empresa</th><th scope="col" className="n">Millones US$</th><th scope="col" className="n">Variación</th><th scope="col" className="n">Toneladas</th><th scope="col" className="n">US$/kg</th><th scope="col" className="n">% del cultivo</th></tr></thead>
              <tbody>
                {r.filas.map((f) => (
                  <tr key={f.empresa}>
                    <td className="n">{f.puesto}</td>
                    <td className={f.cambio.startsWith("▲") ? "sube" : f.cambio.startsWith("▼") ? "baja" : ""}>{f.cambio}</td>
                    <th scope="row">{f.empresa}</th>
                    <td className="n">{num(f.musd)}</td><td className="n">{varTexto(f.variacion)}</td><td className="n">{num(f.toneladas, 0)}</td>
                    <td className="n">{num(f.precio, 2)}</td><td className="n">{pct(f.part)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
        <Panel titulo="Mayores exportadoras de fruta fresca, todos los cultivos (millones US$)" nota="CIEN-ADEX con SUNAT y ADEX Data Trade. No abre el valor por cultivo." medida="Top fruta fresca millones US$">
          <Barras categorias={empresasTop} series={aniosTop.map((a, j) => ({ nombre: String(a), color: TONOS[j % 2], valores: empresasTop.map((e) => datos.top.find((t) => t.empresa === e && t.anio === a)?.musd ?? null) }))}
            fmt={f1} nombreCategoria="Empresa" etiquetaAncho={250} />
        </Panel>
        <Panel titulo="Su producto principal (CIEN-ADEX)" medida="Producto principal">
          <div className="tabla-desliza">
            <table>
              <thead><tr><th scope="col" className="n">Año</th><th scope="col" className="n">Puesto</th><th scope="col">Empresa</th><th scope="col" className="n">Millones US$</th><th scope="col">Producto principal</th></tr></thead>
              <tbody>
                {[...datos.top].sort((a, b) => b.anio - a.anio || a.puesto - b.puesto).map((t) => (
                  <tr key={`${t.anio}-${t.empresa}`}>
                    <td className="n">{t.anio}</td><td className="n">{t.puesto}</td><th scope="row">{t.empresa}</th><td className="n">{num(t.musd)}</td>
                    <td>{t.producto ? `${t.producto} · ${pct(t.part, 0)} de sus ventas` : "sin detalle en la fuente"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
      </div>
    </>
  );
}
