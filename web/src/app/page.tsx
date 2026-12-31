import { CabeceraPagina } from "@/components/Piezas";
import Cultivos from "@/components/paginas/Cultivos";
import { leerBase } from "@/lib/servidor";

export default async function Inicio() {
  const base = await leerBase();
  return (
    <>
      <CabeceraPagina titulo="Cultivos" icono="hoja"
        subtitulo="Qué cultivos crecen, cuánto pesan en el agro y en qué meses se juega cada campaña · SUNAT G7 (mensual, incluye el año en curso) y G9 (peso y precio, años cerrados)" />
      <Cultivos base={base} />
    </>
  );
}
