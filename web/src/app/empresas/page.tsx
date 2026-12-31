import type { Metadata } from "next";
import { CabeceraPagina } from "@/components/Piezas";
import Empresas from "@/components/paginas/Empresas";
import { leerBase } from "@/lib/servidor";

export const metadata: Metadata = { title: "Empresas agroexportadoras" };

export default async function Pagina() {
  const base = await leerBase();
  return (
    <>
      <CabeceraPagina titulo="Empresas agroexportadoras" icono="empresa"
        subtitulo="Ranking agropecuario no tradicional · SUNAT, anuario · SUNAT no publica qué cultivo exporta cada empresa (ver Ranking por cultivo)" />
      <Empresas base={base} />
    </>
  );
}
