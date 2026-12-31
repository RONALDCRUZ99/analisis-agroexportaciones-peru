import type { Metadata } from "next";
import { CabeceraPagina } from "@/components/Piezas";
import Ranking from "@/components/paginas/Ranking";

export const metadata: Metadata = { title: "Ranking de empresas por cultivo" };

export default function Pagina() {
  return (
    <>
      <CabeceraPagina titulo="Ranking de empresas por cultivo" icono="medalla"
        subtitulo="Fuente secundaria: Redagrícola con datos de Fresh Fruit Perú (2023 vs 2022) y CIEN-ADEX con SUNAT y ADEX Data Trade (2024 y 2025) · SUNAT no lo publica en datos abiertos" />
      <Ranking />
    </>
  );
}
