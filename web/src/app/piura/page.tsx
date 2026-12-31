import type { Metadata } from "next";
import { CabeceraPagina } from "@/components/Piezas";
import Piura from "@/components/paginas/Piura";
import { leerBase } from "@/lib/servidor";

export const metadata: Metadata = { title: "Piura · aduana de Paita" };

export default async function Pagina() {
  const base = await leerBase();
  return (
    <>
      <CabeceraPagina titulo="Piura · aduana de Paita" icono="puerto"
        subtitulo="Lo que sale por Paita · ojo: por Paita también sale café de Cajamarca y Amazonas, y fruta de Piura puede salir por el Callao (Paita no es igual a Piura)" />
      <Piura base={base} />
    </>
  );
}
