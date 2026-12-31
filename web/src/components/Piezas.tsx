// Piezas de la interfaz: ícono, tarjeta (KPI), panel de gráfico y cabecera de página.
import Link from "next/link";
import type { ReactNode } from "react";
import { DE_CULTIVO, GLIFOS } from "@/lib/glifos";
import { slug } from "@/lib/formato";

/** Ícono propio (retícula 24, línea 1,5): mismo trazo que el Power BI y los artículos de rcruzh.com. */
export function Icono({ nombre, tam = 24, className }: { nombre: string; tam?: number; className?: string }) {
  return (
    <svg className={className} width={tam} height={tam} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.5}
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" dangerouslySetInnerHTML={{ __html: GLIFOS[nombre] ?? GLIFOS.hoja }} />
  );
}
export const iconoCultivo = (c: string) => DE_CULTIVO[c] ?? "hoja";

type Tono = "verde" | "tierra" | "oro" | "mar" | "uva";

/** Tarjeta de indicador. «medida» enlaza a su ficha (tipo, fórmula y por qué). */
export function Tarjeta({ titulo, valor, detalle, icono, tono = "verde", medida, tipo, signo }: {
  titulo: string; valor: ReactNode; detalle?: ReactNode; icono: string; tono?: Tono; medida?: string; tipo?: string;
  signo?: "sube" | "baja" | null;
}) {
  return (
    <article className={`tarjeta t-${tono}`}>
      <div className="t-cab">
        <h3>{titulo}</h3>
        <span className="t-icono"><Icono nombre={icono} tam={22} /></span>
      </div>
      <p className={`t-valor${signo ? ` ${signo}` : ""}`}>{valor}</p>
      {detalle && <p className="t-detalle">{detalle}</p>}
      {medida && (
        <Link prefetch={false} className="t-ficha" href={`/indicadores/#${slug(medida)}`}>
          {tipo && <span className="tipo">{tipo}</span>} ¿Cómo se calcula?
        </Link>
      )}
    </article>
  );
}

export function Panel({ titulo, nota, children, className = "", medida }: {
  titulo: string; nota?: ReactNode; children: ReactNode; className?: string; medida?: string;
}) {
  return (
    <section className={`panel ${className}`}>
      <header className="p-cab">
        <h2>{titulo}</h2>
        {medida && <Link prefetch={false} className="p-ficha" href={`/indicadores/#${slug(medida)}`}>Ficha</Link>}
      </header>
      {nota && <p className="p-nota">{nota}</p>}
      {children}
    </section>
  );
}

export function CabeceraPagina({ titulo, subtitulo, icono, children }: { titulo: string; subtitulo: ReactNode; icono: string; children?: ReactNode }) {
  return (
    <div className="cab-pagina">
      <span className="cp-icono"><Icono nombre={icono} tam={30} /></span>
      <div className="cp-texto">
        <h1>{titulo}</h1>
        <p>{subtitulo}</p>
      </div>
      {children}
    </div>
  );
}

export function Cargando({ error }: { error: string | null }) {
  return <p className="cargando" role="status">{error ? `No se pudieron cargar los datos: ${error}` : "Cargando datos…"}</p>;
}
