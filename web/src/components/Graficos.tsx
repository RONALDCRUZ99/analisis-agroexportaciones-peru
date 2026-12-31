"use client";
// Gráficos en SVG propio (sin librerías): líneas con cursor vertical, columnas agrupadas y barras horizontales.
// Reglas (skill dataviz): un solo eje Y; marcas finas (líneas de 2 px, barras con punta redondeada de 4 px y 2 px de
// separación); leyenda siempre que hay 2 series o más y etiqueta directa al final de cada línea; el texto usa las
// tintas de texto, nunca el color de la serie; toda cifra del tooltip también está en «Ver tabla».
import { useId, useState, type ReactNode } from "react";
import { useAncho } from "@/lib/useAncho";

export type SerieGrafico = { nombre: string; color: string; valores: (number | null)[] };
type Fmt = (x: number) => string;

/** Marcas «redondas» del eje Y: 0 y 4–5 pasos de 1, 2 o 5 × 10^n. */
function escala(max: number, pasos = 4) {
  if (!(max > 0)) return { tope: 1, marcas: [0, 1] };
  const bruto = max / pasos;
  const pot = 10 ** Math.floor(Math.log10(bruto));
  const paso = [1, 2, 2.5, 5, 10].map((m) => m * pot).find((p) => p >= bruto) ?? 10 * pot;
  const tope = Math.ceil(max / paso) * paso;
  return { tope, marcas: Array.from({ length: Math.round(tope / paso) + 1 }, (_, i) => i * paso) };
}

const abreviar: Fmt = (x) => (Math.abs(x) >= 1000 ? `${(x / 1000).toLocaleString("en-US", { maximumFractionDigits: 1 })} mil` : x.toLocaleString("en-US", { maximumFractionDigits: 2 }));

function Leyenda({ series, forma }: { series: { nombre: string; color: string }[]; forma: "linea" | "barra" }) {
  if (series.length < 2) return null;
  return (
    <ul className="leyenda">
      {series.map((s) => (
        <li key={s.nombre}>
          <span className={`clave ${forma}`} style={{ background: s.color }} aria-hidden="true" />
          {s.nombre}
        </li>
      ))}
    </ul>
  );
}

function VerTabla({ categorias, series, fmt, nombreCategoria }: { categorias: string[]; series: SerieGrafico[]; fmt: Fmt; nombreCategoria: string }) {
  return (
    <details className="ver-tabla">
      <summary>Ver tabla</summary>
      <div className="tabla-desliza">
        <table>
          <thead>
            <tr><th scope="col">{nombreCategoria}</th>{series.map((s) => <th key={s.nombre} scope="col" className="n">{s.nombre}</th>)}</tr>
          </thead>
          <tbody>
            {categorias.map((c, i) => (
              <tr key={c}><th scope="row">{c}</th>{series.map((s) => <td key={s.nombre} className="n">{s.valores[i] == null ? "—" : fmt(s.valores[i]!)}</td>)}</tr>
            ))}
          </tbody>
        </table>
      </div>
    </details>
  );
}

type Tip = { x: number; y: number; titulo: string; filas: { nombre: string; color: string; valor: string }[] } | null;
function Tooltip({ tip, ancho }: { tip: Tip; ancho: number }) {
  if (!tip) return null;
  const izq = tip.x > ancho - 190;
  return (
    <div className="tooltip" role="status" style={{ left: izq ? undefined : tip.x + 12, right: izq ? ancho - tip.x + 12 : undefined, top: tip.y }}>
      <div className="tt-titulo">{tip.titulo}</div>
      {tip.filas.map((f) => (
        <div key={f.nombre} className="tt-fila">
          <span className="tt-clave" style={{ background: f.color }} aria-hidden="true" />
          <b>{f.valor}</b>
          <span>{f.nombre}</span>
        </div>
      ))}
    </div>
  );
}

const M = { arriba: 12, abajo: 26, izq: 48 };

// ------------------------------------------------------------------------------------------------ Líneas
export function Lineas({ categorias, series, fmt, alto = 280, nombreCategoria = "Año", fmtEje = abreviar, resaltar }: {
  categorias: string[]; series: SerieGrafico[]; fmt: Fmt; alto?: number; nombreCategoria?: string; fmtEje?: Fmt; resaltar?: string;
}) {
  const [ref, ancho] = useAncho<HTMLDivElement>();
  const [tip, setTip] = useState<Tip>(null);
  const [cursor, setCursor] = useState<number | null>(null);
  const der = series.length > 1 ? 104 : 16;
  const w = ancho - M.izq - der;
  const h = alto - M.arriba - M.abajo;
  const max = Math.max(0, ...series.flatMap((s) => s.valores.filter((v): v is number => v != null)));
  const { tope, marcas } = escala(max);
  const n = categorias.length;
  const xp = (i: number) => M.izq + (n <= 1 ? w / 2 : (i / (n - 1)) * w);
  const yp = (v: number) => M.arriba + h - (v / tope) * h;
  const cadaX = Math.max(1, Math.ceil(n / Math.max(2, Math.floor(w / 56))));

  // etiquetas directas al final, separadas al menos 14 px
  const finales = series.map((s) => {
    let i = s.valores.length - 1;
    while (i >= 0 && s.valores[i] == null) i--;
    return { s, i, y: i >= 0 ? yp(s.valores[i]!) : 0 };
  }).filter((f) => f.i >= 0).sort((a, b) => a.y - b.y);
  for (let k = 1; k < finales.length; k++) finales[k].y = Math.max(finales[k].y, finales[k - 1].y + 14);

  const mover = (e: React.PointerEvent<SVGRectElement>) => {
    const caja = e.currentTarget.getBoundingClientRect();
    const px = e.clientX - caja.left;
    const i = Math.max(0, Math.min(n - 1, Math.round(((px) / w) * (n - 1))));
    setCursor(i);
    setTip({ x: xp(i), y: M.arriba, titulo: categorias[i],
      filas: series.map((s) => ({ nombre: s.nombre, color: s.color, valor: s.valores[i] == null ? "—" : fmt(s.valores[i]!) })) });
  };
  const salir = () => { setTip(null); setCursor(null); };

  return (
    <div className="grafico">
      <Leyenda series={series} forma="linea" />
      <div ref={ref} className="lienzo">
        <svg width={ancho} height={alto} role="img" aria-label={`Gráfico de líneas: ${series.map((s) => s.nombre).join(", ")}`}>
          {marcas.map((m) => (
            <g key={m}>
              <line className="rejilla" x1={M.izq} x2={M.izq + w} y1={yp(m)} y2={yp(m)} />
              <text className="eje" x={M.izq - 8} y={yp(m) + 4} textAnchor="end">{fmtEje(m)}</text>
            </g>
          ))}
          {categorias.map((c, i) => (i % cadaX === 0 || i === n - 1) && (
            <text key={c} className={`eje${c === resaltar ? " fuerte" : ""}`} x={xp(i)} y={alto - 8} textAnchor="middle">{c}</text>
          ))}
          {cursor != null && <line className="cursor" x1={xp(cursor)} x2={xp(cursor)} y1={M.arriba} y2={M.arriba + h} />}
          {series.map((s) => {
            let d = "";
            s.valores.forEach((v, i) => { if (v == null) return; d += `${d && s.valores[i - 1] != null ? "L" : "M"}${xp(i).toFixed(1)},${yp(v).toFixed(1)}`; });
            // un punto sin vecinos no forma línea: se marca con un punto para que no desaparezca
            const sueltos = s.valores.map((v, i) => (v != null && s.valores[i - 1] == null && s.valores[i + 1] == null ? i : -1)).filter((i) => i >= 0);
            return (
              <g key={s.nombre}>
                <path d={d} fill="none" stroke={s.color} strokeWidth={2} strokeLinejoin="round" strokeLinecap="round" />
                {sueltos.map((i) => <circle key={i} cx={xp(i)} cy={yp(s.valores[i]!)} r={4} fill={s.color} />)}
              </g>
            );
          })}
          {cursor != null && series.map((s) => s.valores[cursor] != null && (
            <circle key={s.nombre} cx={xp(cursor)} cy={yp(s.valores[cursor]!)} r={4.5} fill={s.color} stroke="var(--surface)" strokeWidth={2} />
          ))}
          {series.length > 1 && series.length <= 4 && finales.map(({ s, i, y }) => (
            <text key={s.nombre} className="etiqueta" x={xp(i) + 8} y={y + 4}>{s.nombre}</text>
          ))}
          <rect x={M.izq} y={M.arriba} width={w} height={h} fill="transparent" onPointerMove={mover} onPointerLeave={salir} />
        </svg>
        <Tooltip tip={tip} ancho={ancho} />
      </div>
      <VerTabla categorias={categorias} series={series} fmt={fmt} nombreCategoria={nombreCategoria} />
    </div>
  );
}

// ------------------------------------------------------------------------------------------------ Columnas
export function Columnas({ categorias, series, fmt, alto = 280, nombreCategoria = "Mes", etiquetas = false, fmtEje = abreviar }: {
  categorias: string[]; series: SerieGrafico[]; fmt: Fmt; alto?: number; nombreCategoria?: string; etiquetas?: boolean; fmtEje?: Fmt;
}) {
  const [ref, ancho] = useAncho<HTMLDivElement>();
  const [tip, setTip] = useState<Tip>(null);
  const [activa, setActiva] = useState<string | null>(null);
  const w = ancho - M.izq - 12;
  const h = alto - M.arriba - M.abajo - (etiquetas ? 10 : 0);
  const top = M.arriba + (etiquetas ? 14 : 0);
  const max = Math.max(0, ...series.flatMap((s) => s.valores.filter((v): v is number => v != null)));
  const { tope, marcas } = escala(max);
  const n = categorias.length;
  const banda = w / Math.max(1, n);
  const ns = Math.max(1, series.length);
  const bw = Math.max(2, Math.min(28, (banda * 0.78 - (ns - 1) * 2) / ns));
  const grupo = bw * ns + (ns - 1) * 2;
  const yp = (v: number) => top + h - (v / tope) * h;
  const cadaX = Math.max(1, Math.ceil(n / Math.max(2, Math.floor(w / 44))));

  return (
    <div className="grafico">
      <Leyenda series={series} forma="barra" />
      <div ref={ref} className="lienzo">
        <svg width={ancho} height={alto} role="img" aria-label={`Gráfico de columnas: ${series.map((s) => s.nombre).join(", ")}`}>
          {marcas.map((m) => (
            <g key={m}>
              <line className="rejilla" x1={M.izq} x2={M.izq + w} y1={yp(m)} y2={yp(m)} />
              <text className="eje" x={M.izq - 8} y={yp(m) + 4} textAnchor="end">{fmtEje(m)}</text>
            </g>
          ))}
          {categorias.map((c, i) => {
            const x0 = M.izq + i * banda + (banda - grupo) / 2;
            return (
              <g key={c}>
                {series.map((s, j) => {
                  const v = s.valores[i];
                  if (v == null || v <= 0) return null;
                  const x = x0 + j * (bw + 2);
                  const y = yp(v);
                  const alt = top + h - y;
                  const r = Math.min(4, bw / 2, alt);
                  const clave = `${c}|${s.nombre}`;
                  return (
                    <g key={s.nombre}>
                      <path d={`M${x},${top + h}V${y + r}Q${x},${y} ${x + r},${y}H${x + bw - r}Q${x + bw},${y} ${x + bw},${y + r}V${top + h}Z`}
                        fill={s.color} opacity={activa && activa !== clave ? 0.55 : 1} />
                      {etiquetas && ns === 1 && <text className="valor" x={x + bw / 2} y={y - 5} textAnchor="middle">{fmt(v)}</text>}
                      <rect x={x - 1} y={top} width={bw + 2} height={h} fill="transparent" tabIndex={0} aria-label={`${c} · ${s.nombre}: ${fmt(v)}`}
                        onPointerEnter={() => { setActiva(clave); setTip({ x: x + bw / 2, y: Math.max(0, y - 40), titulo: c, filas: [{ nombre: s.nombre, color: s.color, valor: fmt(v) }] }); }}
                        onFocus={() => { setActiva(clave); setTip({ x: x + bw / 2, y: Math.max(0, y - 40), titulo: c, filas: [{ nombre: s.nombre, color: s.color, valor: fmt(v) }] }); }}
                        onPointerLeave={() => { setActiva(null); setTip(null); }} onBlur={() => { setActiva(null); setTip(null); }} />
                    </g>
                  );
                })}
                {(i % cadaX === 0) && <text className="eje" x={M.izq + i * banda + banda / 2} y={alto - 8} textAnchor="middle">{c}</text>}
              </g>
            );
          })}
          <line className="base" x1={M.izq} x2={M.izq + w} y1={top + h} y2={top + h} />
        </svg>
        <Tooltip tip={tip} ancho={ancho} />
      </div>
      <VerTabla categorias={categorias} series={series} fmt={fmt} nombreCategoria={nombreCategoria} />
    </div>
  );
}

// ------------------------------------------------------------------------------------------------ Barras horizontales
export function Barras({ categorias, series, fmt, nombreCategoria = "Nombre", color = "var(--acento)", etiquetaAncho = 200 }: {
  categorias: string[]; series: SerieGrafico[]; fmt: Fmt; nombreCategoria?: string; color?: string; etiquetaAncho?: number;
}) {
  const [ref, ancho] = useAncho<HTMLDivElement>();
  const [tip, setTip] = useState<Tip>(null);
  const id = useId();
  const izq = Math.min(etiquetaAncho, Math.floor(ancho * 0.42));
  const der = 72;
  const w = ancho - izq - der;
  const ns = Math.max(1, series.length);
  const bh = ns === 1 ? 18 : 12;
  const fila = ns * bh + (ns - 1) * 2 + 12;
  const alto = categorias.length * fila + 6;
  const max = Math.max(0, ...series.flatMap((s) => s.valores.filter((v): v is number => v != null)));
  const xp = (v: number) => (max > 0 ? (v / max) * w : 0);
  const corto = (s: string) => {
    const cabe = Math.floor((izq - 10) / 6.6);
    return s.length > cabe ? `${s.slice(0, cabe - 1)}…` : s;
  };

  return (
    <div className="grafico">
      <Leyenda series={series} forma="barra" />
      <div ref={ref} className="lienzo">
        <svg width={ancho} height={alto} role="img" aria-labelledby={id}>
          <title id={id}>{`Barras: ${categorias.length} ${nombreCategoria.toLowerCase()}`}</title>
          {categorias.map((c, i) => (
            <g key={c} transform={`translate(0 ${i * fila + 6})`}>
              <text className="eje izq" x={izq - 10} y={(ns * bh + (ns - 1) * 2) / 2 + 4} textAnchor="end">
                <title>{c}</title>{corto(c)}
              </text>
              {series.map((s, j) => {
                const v = s.valores[i];
                if (v == null) return null;
                const y = j * (bh + 2);
                const largo = Math.max(1, xp(Math.max(0, v)));
                const r = Math.min(4, bh / 2, largo);
                const fill = ns === 1 ? s.color || color : s.color;
                return (
                  <g key={s.nombre}>
                    <path d={`M${izq},${y}H${izq + largo - r}Q${izq + largo},${y} ${izq + largo},${y + r}V${y + bh - r}Q${izq + largo},${y + bh} ${izq + largo - r},${y + bh}H${izq}Z`} fill={fill} />
                    <text className="valor" x={izq + largo + 6} y={y + bh / 2 + 4}>{fmt(v)}</text>
                    <rect x={0} y={y - 1} width={ancho} height={bh + 2} fill="transparent" tabIndex={-1}
                      onPointerEnter={() => setTip({ x: izq + largo, y: i * fila, titulo: c, filas: [{ nombre: s.nombre, color: fill, valor: fmt(v) }] })}
                      onPointerLeave={() => setTip(null)} />
                  </g>
                );
              })}
            </g>
          ))}
        </svg>
        <Tooltip tip={tip} ancho={ancho} />
      </div>
      <VerTabla categorias={categorias} series={series} fmt={fmt} nombreCategoria={nombreCategoria} />
    </div>
  );
}

export function Vacio({ children }: { children: ReactNode }) {
  return <p className="vacio">{children}</p>;
}
