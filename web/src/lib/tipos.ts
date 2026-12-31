// Contrato de public/datos/*.json (lo escribe scripts/preparar-datos.mjs). Valores FOB en US$ salvo «musd».

export type Cultivo = { c: string; g: "Principal" | "Secundario" | "Otros agro" | string; o: number };
export type Base = { cultivos: Cultivo[]; ultimo: { anio: number; mes: number }; cerrado: number; generado: string };

/** m: [cultivo, año, mes, US$] (G7) · p: [cultivo, año, US$, kg] (G9) */
export type DatosCultivos = { m: [number, number, number, number][]; p: [number, number, number, number][] };
/** f: [cultivo, año, país, US$] */
export type DatosMercados = { paises: string[]; f: [number, number, number, number][] };
/** f: [año, empresa, rango, US$] */
export type DatosEmpresas = { ids: string[]; nombres: string[]; f: [number, number, number | null, number][] };
export type Region = { fuente: string; anio: number; puesto: number; region: string; musd: number | null; kt: number | null; precision: string };
/** paita: [año, trimestre (0 = año), US$] · peru: [año, US$] · agro: [cultivo, año, US$] */
export type DatosPiura = { paita: [number, number, number][]; peru: [number, number][]; agro: [number, number, number][]; region: Region[] };

export type FilaRanking = {
  fuente: string; anio: number; cultivo: string; puesto: number; antes: number | null; empresa: string;
  v: number | null; va: number | null; kg: number | null; part: number | null; total: number | null;
};
export type FilaTop = { fuente: string; anio: number; puesto: number; empresa: string; musd: number | null; producto: string | null; part: number | null };
export type Fuente = Record<string, string>;
export type DatosRanking = { filas: FilaRanking[]; top: FilaTop[]; fuentes: Fuente[] };

export type Ficha = {
  nombre: string; carpeta: string; formato: string | null; dax: string; es_imagen: boolean;
  tipo: "KRI" | "RI" | "Cálculo" | "Formato"; forma: string; pregunta: string; como: string; porque: string;
  trampa?: string; contrapeso?: string;
};
export type Indicadores = { tipos: Record<string, string>; medidas: Ficha[] };
export type Iconos = { glifos: Record<string, string>; de_cultivo: Record<string, string> };
