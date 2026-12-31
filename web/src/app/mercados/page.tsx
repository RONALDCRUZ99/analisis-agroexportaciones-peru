import type { Metadata } from "next";
import { CabeceraPagina } from "@/components/Piezas";
import Mercados from "@/components/paginas/Mercados";
import { leerBase } from "@/lib/servidor";

export const metadata: Metadata = { title: "Mercados de destino" };

export default async function Pagina() {
  const base = await leerBase();
  return (
    <>
      <CabeceraPagina titulo="Mercados de destino" icono="globo"
        subtitulo="SUNAT, principales subpartidas por país: cubren el 98 % de uva, arándano y palta y el 60 % del mango · anual" />
      <Mercados base={base} />
    </>
  );
}
