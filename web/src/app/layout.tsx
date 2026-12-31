import type { Metadata, Viewport } from "next";
import Link from "next/link";
import { ProveedorFiltros } from "@/components/Filtros";
import Navegacion from "@/components/Navegacion";
import { Icono } from "@/components/Piezas";
import Tema from "@/components/Tema";
import { mesLargo } from "@/lib/formato";
import { leerBase } from "@/lib/servidor";
import "./globals.css";

export const metadata: Metadata = {
  title: { default: "Agroexportaciones del Perú · tablero", template: "%s · Agroexportaciones del Perú" },
  description: "Cultivos, campañas, mercados, empresas y Piura (aduana de Paita) con datos públicos de SUNAT, BCRP y fuentes secundarias citadas. Se actualiza cada mes.",
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#f7f5ef" },
    { media: "(prefers-color-scheme: dark)", color: "#12150f" },
  ],
};

const TEMA =
  "try{var t=localStorage.getItem('agro:tema');if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';document.documentElement.dataset.theme=t}catch(e){document.documentElement.dataset.theme='light'}";

const REPO = "https://github.com/RONALDCRUZ99/analisis-agroexportaciones-peru";

export default async function RootLayout({ children }: LayoutProps<"/">) {
  const base = await leerBase();
  return (
    <html lang="es" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: TEMA }} />
      </head>
      <body>
        <a className="saltar" href="#contenido">Saltar al contenido</a>
        <header className="cabecera">
          <div className="contenedor cab-1">
            <Link prefetch={false} className="marca" href="/">
              <span className="logo"><Icono nombre="hoja" tam={22} /></span>
              <span>
                <b>Agroexportaciones del Perú</b>
                <small>Foco Piura · fuentes públicas: SUNAT, BCRP y fuentes secundarias citadas</small>
              </span>
            </Link>
            <span className="chip" title="Último mes publicado por SUNAT (cuadro G7)">
              SUNAT hasta {mesLargo(base.ultimo.mes)} {base.ultimo.anio}
            </span>
            <Tema />
          </div>
          <div className="contenedor cab-2"><Navegacion /></div>
        </header>
        <ProveedorFiltros cultivos={base.cultivos}>
          <main id="contenido" className="contenedor">{children}</main>
        </ProveedorFiltros>
        <footer className="pie">
          <div className="contenedor">
            <p>Fuentes: SUNAT (anuario de comercio exterior y cuadros G7 y G9) · BCRP · Redagrícola con datos de Fresh Fruit Perú · CIEN-ADEX. Valores FOB en dólares corrientes.</p>
            <p>Las mismas cifras que el tablero en Power BI del proyecto, calculadas con las mismas fórmulas (prueba de paridad en cada compilación). Se actualiza el día 20 de cada mes.</p>
            <p>Proyecto independiente · código abierto (MIT) · <a href={REPO} rel="noopener">GitHub</a> · <Link prefetch={false} href="/metodologia/">metodología y límites</Link> · por <a href="https://rcruzh.com" rel="noopener">Ronaldo Cruz</a></p>
          </div>
        </footer>
      </body>
    </html>
  );
}
